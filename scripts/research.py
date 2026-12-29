"""One source for the downloadable ledger, interactive study and print report."""

from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal as D
from statistics import median
import gzip, json
from scripts import (
    expanded,
    route_audit as audit,
    redemption_logger as logger,
    verify_redemption_study as s,
    corroborate,
    comparators,
)
from scripts.kill_test import require
from scripts.monitor import compare

E = audit.ROOT / "evidence"


def vault(b):
    v = json.loads((E / "vault-seven-day.json").read_text())
    start = s.MIDAS_BLOCK + 1
    stop = v["boundary"]["number"]
    h = v["cutoff"]["header"]
    cutoff = b["search"]["nav"][str(s.MIDAS_BLOCK)]["header"]["timestamp"] + 7 * 86400
    require(
        v["cutoff"]["previous"] == v["boundary"]
        and h["parent_hash"] == v["boundary"]["hash"]
        and h["number"] == stop + 1
        and v["boundary"]["timestamp"] < cutoff <= h["timestamp"],
        "vault boundary",
    )
    price = s.gross(s.context(b["burns"])[3], b["search"]["nav"])
    require(price == v["gross_numerator"], "vault price")
    hits = s.scan_hits(v["chunks"], list(s.chunked([(start, stop)], 25)), [(start, stop, price)])
    full = [c for c in b["vault"]["chunks"] if c["last"] - c["first"] == 24]
    require(full == v["chunks"][: len(full)], "vault overlap")
    for hit in hits:
        audit.verify_hit(hit, v)
    return dict(transfers=sum(c["transfers"] for c in v["chunks"]), hits=len(hits), shared=len(full))


def metric(rows, seconds=300):
    matched = [x for x in rows if x["state"] == "Inferred"]
    late = [x for x in matched if x["seconds"] > seconds]
    gross = lambda xs: sum((D(x["usd"]) for x in xs), D(0))
    total = gross(matched)
    return dict(
        n=len(rows),
        matched=len(matched),
        missing=len(rows) - len(matched),
        late=len(late),
        weight=round(float(100 * gross(late) / total), 2) if total else None,
        value=str(gross(late)),
        total=str(total),
        missing_value=str(gross(rows) - total),
        median=median(x["seconds"] for x in matched) if matched else None,
        longest=max((x["seconds"] for x in matched), default=None),
    )


def stamp(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def details(z, price, headers, label):
    return dict(
        tx=z["tx"],
        index=z["log_index"],
        utc=stamp(headers[str(z["block"])]["timestamp"]),
        delta=str((D(z["usdc_raw"]) * 10**6 - price) / 10**12),
        role=label,
    )


def analyze():
    rows, summary = audit.audit()
    b = s.read_pin()
    summary["vault"] = vault(b)
    summary["comparators"] = comparators.verify(json.loads(comparators.PIN.read_bytes()))
    checks = json.loads((E / "kill-test.json").read_bytes())
    decimals = {
        name: checks[name.lower()]["contract_checks"]["decimals"][token]
        for name, token in (("USTB", s.USTB), ("OUSG", s.OUSG))
    }
    require(decimals == {"USTB": 6, "OUSG": 18}, "unexpected share units")
    later = json.loads(gzip.decompress((E / "later.json.gz").read_bytes()))
    index = {
        tx: digest for tx, digest in (line.split() for line in (E / "issuers.txt").read_text().splitlines())
    }
    require(
        index
        == {tx: s.digest(s.canonical(corroborate.project(rec))) for tx, rec in corroborate.cases().items()},
        "issuer receipt fingerprint",
    )
    week, regular, t, _ = s.context(b["burns"])
    search = b["search"]
    (sender,) = search["sender_census"]
    (dest,) = set(search["recipient_audits"]) - {s.MIDAS}
    import contextlib, io

    with contextlib.redirect_stdout(io.StringIO()):
        pairs = s.report(b)["pairs"]
    historical = {p["burn_block"]: p for p in pairs}
    forward, _ = audit.collisions.classify_candidates(pairs)
    events = []
    seen = set()
    used = set()
    coverage = []
    reports = []

    def add(e, h, period):
        if e["kind"] != "burn":
            return
        key = (h["hash"], e["log_index"])
        require(key not in seen, "duplicate burn")
        seen.add(key)
        n = h["block"]
        state = "Unclassified"
        bucket = e["burn_bucket"]
        row = dict(
            period=period,
            fund=e["fund"],
            block=n,
            tx=h["hash"],
            index=e["log_index"],
            utc=stamp(h["timestamp"]),
            shares=format(D(e["shares_raw"]).scaleb(-decimals[e["fund"]]), "f"),
            route=bucket,
            usd=None,
            seconds=None,
            legs=[],
        )
        events.append(row)
        payout = e.get("payout")
        if not payout and bucket == "unclassified_burn":
            payout = next((m for m in expanded.candidates(h) if m["burn_log"] == e["log_index"]), None)
        if payout:
            require(
                payout["shares_raw"] == e["shares_raw"] and payout["fund"] == e["fund"], "payout mismatch"
            )
            state = "Manager" if e.get("payout") else "Additional candidate"
            row.update(
                usdc=str(D(payout["usdc_raw"]) / 10**6),
                legs=[
                    dict(
                        tx=h["hash"],
                        index=idx,
                        role=label,
                        utc=row["utc"],
                    )
                    for idx, label in [
                        (payout["ingress_log"], "Shares received by manager"),
                        (payout["payout_log"], "Same transaction · USDC payment"),
                        (payout["event_log"], "Manager event"),
                    ]
                ],
            )
        elif bucket == "book_entry":
            state = "Book entry"
        elif bucket == "offchain_redeem_or_book_entry":
            state = "Ambiguous event"
        elif bucket == "standalone_offchain_redeem":
            require(e["from"] == t[0]["from"], "new address needs independent cohort")
            if period == "Original":
                p = historical[n]
                price = p["gross_numerator"]
                credit = p["credit"]
                for z in p["after_candidates"]:
                    role = (
                        "Inferred credit"
                        if z == credit
                        else "Possible onward transfer"
                        if z["sender"] == dest
                        and z["recipient"] == forward
                        and audit.collisions.later(z, credit)
                        else "Competing amount"
                    )
                    row["legs"].append(details(z, price, search["headers"], role))
                row["seconds"] = p["seconds"]
            else:
                f = later["follow"][str(n)]
                require(
                    f["burn_tx"] == h["hash"]
                    and f["shares_raw"] == e["shares_raw"]
                    and f["nav"]["header"]["timestamp"] == h["timestamp"],
                    "burn identity",
                )
                price = s.gross(dict(**e, block=n, block_hash=h["block_hash"]), {str(n): f["nav"]})
                matches = []
                for z in f["logs"]:
                    require(
                        (z["sender"], z["recipient"]) == (sender, dest) and n < z["block"] <= n + 300,
                        "fixed corridor",
                    )
                    audit.verify_hit(z, later)
                    if s.in_band(z["usdc_raw"], price):
                        matches.append(z)
                credit = matches[0] if len(matches) == 1 else None
                for z in f["logs"]:
                    leg = details(
                        z,
                        price,
                        later["headers"],
                        "Inferred credit"
                        if z == credit
                        else "Multiple candidates"
                        if z in matches
                        else "Outside tolerance",
                    )
                    if not matches and str(z["block"]) in later["prices"]:
                        alt = s.gross(
                            dict(block=z["block"], block_hash=z["block_hash"], shares_raw=e["shares_raw"]),
                            later["prices"],
                        )
                        leg["alt"] = str(D(z["usdc_raw"] * 10**6 - alt) / 10**12)
                    row["legs"].append(leg)
                if credit:
                    row["seconds"] = later["headers"][str(credit["block"])]["timestamp"] - h["timestamp"]
            if credit:
                ident = (credit["tx"], credit["log_index"])
                require(ident not in used and row["seconds"] > 0, "credit reuse or time")
                used.add(ident)
            state = "Inferred" if credit else "Unresolved"
            row["usd"] = str(D(price) / 10**12)
        row["state"] = state

    for fund in week.values():
        for e in fund["burns"]:
            add(e, b["burns"]["receipts"][e["hash"]], "Original")
    for period, sample in zip(["Nov 30", "December"], later["samples"], strict=True):
        r = logger.summarize_chunks(sample["scope"], iter(sample["chunks"]), sample["stop"], False)
        reports.append(r)
        coverage.append(r["coverage"])
        for c in r["chunks"]:
            for x in c["transactions"]:
                for e in x["events"]:
                    add(e, x["receipt"], period)
    regular = [x for x in events if x["usd"] is not None]
    require(
        {str(x["block"]) for x in regular if x["period"] != "Original"} == set(later["follow"]),
        "missing follow-up",
    )
    cohorts = {p: [x for x in regular if x["period"] == p] for p in ["Original", "Nov 30", "December"]}
    cohorts["Later"] = cohorts["Nov 30"] + cohorts["December"]
    summary["timing"] = {k: metric(v) for k, v in cohorts.items()}
    summary["coverage"] = coverage
    summary["periods"] = compare(reports)
    # Same weekday within the first two complete periods of this dated edition.
    if all(p["counts"] is not None for p in summary["periods"][:2]):
        summary["mondays"] = {
            day: metric([x for x in cohorts["Later"] if x["utc"][:10] == day])
            for day in ("2026-11-30", "2026-12-07", "2026-12-14", "2026-12-21")
        }
    else:
        raise ValueError("Monday comparison lacks complete periods")
    summary["issuer"] = {
        f: dict(Counter(x["state"] for x in events if x["fund"] == f)) for f in ["USTB", "OUSG"]
    }
    summary["size"] = {
        label: metric([x for x in cohorts["Later"] if (D(x["usd"]) >= 100000) == large])
        for label, large in [("Under $100k", False), ("$100k and above", True)]
    }
    return events, summary


if __name__ == "__main__":
    events, res = analyze()
    print(len(events), res["issuer"], res["timing"])
