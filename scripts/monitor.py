"""Read-only operator report. No timers, RPC writes, messaging or automatic classification changes."""

from datetime import datetime, timezone
from pathlib import Path
import argparse, sqlite3, json
from collections import Counter
from scripts import redemption_logger as l, expanded
from scripts.kill_test import require


def compare(samples):
    intervals = [
        ("Reference", "2026-11-30", "2026-12-01"),
        ("December before turn", "2026-12-01", "2026-12-28"),
        ("Quarter-end", "2026-12-28", "2027-01-01"),
        ("January", "2027-01-01", "2027-01-08"),
    ]
    results = []
    for label, lo, hi in intervals:
        sample = samples[0 if label == "Reference" else 1]
        a, b = map(l.utc_midnight, (lo, hi))
        w = sample["window"]
        require(w["from_timestamp"] <= a < b <= w["before_timestamp"], "window does not cover comparison")
        coverage = sample["coverage"]
        end = coverage["last"]
        complete = coverage["complete"] or bool(end and end["timestamp"] >= b)
        counts = {f: Counter() for f in l.FUNDS.values()}
        if complete:
            for c in sample["chunks"]:
                if c["last"]["timestamp"] < a or c["first"]["timestamp"] >= b:
                    continue
                for x in c["transactions"]:
                    receipt = x["receipt"]
                    if not a <= receipt["timestamp"] < b:
                        continue
                    for e in x["events"]:
                        if e["kind"] != "burn":
                            continue
                        group = counts[e["fund"]]
                        group["burns"] += 1
                        if e.get("payout"):
                            group["strict"] += 1
                        elif e["burn_bucket"] == "standalone_offchain_redeem":
                            group["standalone"] += 1
                        elif e["burn_bucket"] == "unclassified_burn":
                            try:
                                matches = expanded.candidates(receipt)
                            except ValueError:
                                matches = []
                            if any(m["burn_log"] == e["log_index"] for m in matches):
                                group["candidate"] += 1
        results.append(
            dict(
                label=label,
                start=lo,
                exclusive_end=hi,
                days=(b - a) // 86400,
                state="complete" if complete else "awaiting coverage",
                counts=counts if complete else None,
            )
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--live-tip", action="store_true", help="read finalized header from both date providers"
    )
    args = parser.parse_args()
    samples = []
    for name in ["prewindow", "year-end"]:
        path = args.directory / f"{name}-2026-v2.sqlite3"
        with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
            samples.append(l.report(db))
    status = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "last": samples[1]["coverage"]["last"],
        "periods": compare(samples),
        "integrity": "replayed",
        "tip": "not requested",
    }
    if args.live_tip:
        try:
            tip = l.finalized_header(l.DATE_PROVIDERS)
            status.update(tip=tip, lag_blocks=tip["number"] - status["last"]["number"])
        except (ValueError, OSError) as e:
            status.update(tip="unavailable", error=str(e))
    print(json.dumps(status, indent=2))


if __name__ == "__main__":
    main()
