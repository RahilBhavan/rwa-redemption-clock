"""Reconcile the full USTB sample and rerun the match on nested windows."""

from collections import defaultdict
from contextlib import redirect_stdout
import csv
import gzip
import hashlib
from decimal import Decimal
import io
import json
from pathlib import Path
from statistics import median

from scripts import amount_collisions as collisions, verify_redemption_study as s

ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / "evidence" / "extension.json"


def extension_plan(targets, nav):
    prices = [(x["block"] + 301, x["block"] + 600, s.gross(x, nav)) for x in targets]
    spans = list(s.chunked(s.merged([(lo, hi) for lo, hi, _ in prices]), 50))
    return spans, prices


def expand(bundle, targets, extra):
    search = bundle["search"]
    s.require(search["window"] == {"before": 50, "after": 300}, "wrong base window")
    spans, prices = extension_plan(targets, search["nav"])
    added = s.scan_hits(extra, spans, prices)
    logs = {}
    for log in [l for chunk in search["regular_scan"] for l in chunk["hits"]] + added:
        key = log["tx"], log["log_index"]
        s.require(logs.setdefault(key, log) == log, "conflicting overlapping transfer")
    for chunk in extra:
        s.require(
            set(chunk["decoy_hits"]) == set(map(str, s.DECOY_PERCENT))
            and all(type(v) is int and v >= 0 for v in chunk["decoy_hits"].values()),
            "bad placebo",
        )
    return sorted(logs.values(), key=lambda x: (x["block"], x["log_index"]))


def sensitivity(bundle, targets, extra, base):
    search = bundle["search"]
    hits = expand(bundle, targets, extra)
    later = json.loads(gzip.decompress((ROOT / "evidence/later.json.gz").read_bytes()))
    for chunk in extra:
        for hit in chunk["hits"]:
            verify_hit(hit, later)
    headers = later["headers"] | search["headers"]
    rows = []
    for horizon in (15, 25, 50, 100, 214, 300, 600):
        pairs = s.pair_rows(targets, search["nav"], hits, headers, ahead=horizon)
        _, counts = collisions.classify_candidates(pairs)
        matched = [x for x in pairs if x["credit"]]
        changes = sum(bool(p["credit"] and p["credit"] != b["credit"]) for p, b in zip(pairs, base))
        if horizon == 300:
            s.require(pairs == base, "baseline drift")
        row = dict(
            blocks=horizon,
            paired=len(matched),
            changed=changes,
            missing=len(pairs) - len(matched),
            single=sum(p["amount_only_unique"] for p in pairs),
            in_band=sum(len(p["after_candidates"]) for p in pairs),
            competing_burns=sum(bool(c["unrelated"]) and c["route_credit"] for c in counts),
            competing_hits=sum(c["unrelated"] for c in counts if c["route_credit"]),
            median_seconds=median(p["seconds"] for p in matched) if matched else None,
        )
        if horizon in (300, 600):
            chunks = search["regular_scan"] + (extra if horizon == 600 else [])
            row["control"] = s.decoy_summary(chunks, len(targets))
        rows.append(row)
    return rows


def census(bundle, burns, vault, pairs, prices):
    receipts = bundle["burns"]["receipts"]
    _, counts = collisions.classify_candidates(pairs)
    by_id = {(p["burn_tx"], p["burn_log"]): (p, c) for p, c in zip(pairs, counts)}
    rows = []
    for x in burns:
        key = x["hash"], x["log_index"]
        route = s.bucket_sources([x], receipts)[0]["bucket"]
        pair, count = by_id.get(key, ({}, {}))
        payout = x.get("payout")
        block = str(x["block"])
        s.require(prices[block]["header"]["timestamp"] == receipts[x["hash"]]["timestamp"], "timestamp")
        updated, _ = s.parse_nav(prices[block]["price"], prices[block]["header"]["timestamp"])
        rows.append(
            dict(
                block=x["block"],
                tx=x["hash"],
                log=x["log_index"],
                route=route,
                status="same_tx" if payout else "inferred" if pair else "unresolved",
                shares=str(Decimal(x["shares_raw"]).scaleb(-6)),
                oracle_usd=str(Decimal(s.gross(x, prices)).scaleb(-12)),
                oracle_age_s=prices[block]["header"]["timestamp"] - updated,
                manager_usdc=str(Decimal(payout["usdc_raw"]).scaleb(-6)) if payout else "",
                candidate_tx=pair["credit"]["tx"] if pair else "",
                candidate_log=pair["credit"]["log_index"] if pair else "",
                lag_s=pair.get("seconds", ""),
                competing=count.get("unrelated", ""),
                in_band=count.get("in_band_after_burn", ""),
                exclude_large=key == (vault["hash"], vault["log_index"]),
            )
        )
    s.require(len(rows) == len({(x["tx"], x["log"]) for x in rows}) == 210, "burn census")
    s.require(sum(x["exclude_large"] for x in rows) == 1, "withdrawal")
    return rows


def summarize(rows):
    total = sum(Decimal(x["oracle_usd"]) for x in rows)
    groups = defaultdict(list)
    for x in rows:
        for key in [x["route"], x["status"]]:
            groups[key].append(Decimal(x["oracle_usd"]))
    return {
        "n": len(rows),
        "usd": str(total),
        "groups": {
            name: dict(n=len(values), usd=str(sum(values)), pct=str(round(100 * sum(values) / total, 4)))
            for name, values in sorted(groups.items())
        },
    }


PINS = [
    "evidence/study-burns.json.gz",
    "evidence/ustb-cross-wallet.json",
    "evidence/ustb-delayed-usdc.json",
    "evidence/extension.json",
    "evidence/ustb-neutral-inputs.json",
    "evidence/ustb-selected-inputs.json",
    "evidence/ustb-neutral-burns.json",
    "evidence/ustb-selected-burns.json",
    "evidence/later.json.gz",
    "evidence/vault-seven-day.json",
    "evidence/issuers.txt",
    "evidence/controls.json",
    "evidence/inventory.json",
    "evidence/standalone-stock.json",
    "evidence/kill-test.json",
    "evidence/comparators.json",
]


def verify_hit(hit, data):
    header = data["headers"][str(hit["block"])]
    s.require(header["hash"] == hit["block_hash"] and header["number"] == hit["block"], "candidate header")
    s.validate_candidate(
        {"burner": hit["recipient"]}, {**hit, "timestamp": header["timestamp"]}, data["receipts"][hit["tx"]]
    )


def check_pins(manifest):
    lines = manifest.splitlines()
    s.require(
        [line.split()[-1] for line in lines if line.strip()] == PINS,
        "incomplete or unexpected input manifest",
    )
    for entry in lines:
        expected, name = entry.split()
        s.require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, "pin drift " + name)


def audit():
    check_pins((ROOT / "evidence/audit.sha256").read_text())
    b = s.read_pin()
    with redirect_stdout(io.StringIO()):
        base = s.report(b)["pairs"]
    _, regular, targets, vault = s.context(b["burns"])
    ext = json.loads(PIN.read_text())
    nav = b["search"]["nav"]
    s.require(not nav.keys() & ext["nav"].keys(), "overwritten NAV")
    rows = census(b, regular["burns"], vault, base, nav | ext["nav"])
    return rows, dict(
        windows=sensitivity(b, targets, ext["chunks"], base),
        burners=len({x["from"] for x in targets}),
        full=summarize(rows),
        excluding_large=summarize([x for x in rows if not x["exclude_large"]]),
    )


if __name__ == "__main__":
    rows, summary = audit()
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    s.require(output.getvalue() == (ROOT / "evidence/census.csv").read_text(), "census drift")
    s.require(summary == json.loads((ROOT / "evidence/audit.json").read_text()), "summary drift")
    print(json.dumps(summary, indent=2))
