"""Freeze local read-only logger exports and filtered search pins for review."""

import gzip, json, sqlite3, sys
from pathlib import Path
from scripts import redemption_logger as logger, verify_redemption_study as study
from scripts.check_extension import price_at


def capture(root, holds, cutoff):
    sample = []
    for dbfile in ("prewindow-2026-v2.sqlite3", "year-end-2026-v2.sqlite3"):
        with sqlite3.connect((root / dbfile).resolve().as_uri() + "?mode=ro", uri=True) as db:
            report = logger.report(db)
        chunks = [c for c in report["chunks"] if c["last"]["number"] <= cutoff]
        sample.append(
            dict(
                scope=report["window"],
                chunks=chunks,
                stop=report["coverage"]["date_stop"] if len(chunks) == len(report["chunks"]) else None,
            )
        )
    return dict(
        samples=sample, follow={p.stem: json.loads(p.read_text()) for p in sorted(holds.glob("*.json"))}
    )


def enrich(data):
    extra = json.loads(Path("evidence/extension.json").read_text())
    hits = [z for c in extra["chunks"] for z in c["hits"]]
    exceptions = []
    row_shares = {}
    for row in data["follow"].values():
        hits.extend(row["logs"])
        if not row["seconds"] and row["logs"]:
            gross = study.gross(
                dict(
                    block=row["block"], block_hash=row["nav"]["header"]["hash"], shares_raw=row["shares_raw"]
                ),
                {str(row["block"]): row["nav"]},
            )
            exceptions.append(min(row["logs"], key=lambda z: abs(z["usdc_raw"] * 10**6 - gross)))
            row_shares[exceptions[-1]["block"]] = row["shares_raw"]
    data["prices"] = {
        str(z["block"]): price_at(dict(z, shares_raw=row_shares[z["block"]])) for z in exceptions
    }
    data["headers"] = {str(n): logger.agreed_header(n) for n in sorted({z["block"] for z in hits})}
    study.RECEIPT_PROVIDERS = study.ARCHIVE_PROVIDERS
    data["receipts"] = study.credit_receipts(hits)
    return data


if __name__ == "__main__":
    data = enrich(capture(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])))
    with Path(sys.argv[4]).open("xb") as f:
        f.write(gzip.compress(study.canonical(data), mtime=0))
