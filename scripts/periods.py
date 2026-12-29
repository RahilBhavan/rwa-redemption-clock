"""Use supplied fixed-route records for closed periods. Keep unobserved cases explicit."""

from scripts import monitor, redemption_logger as logger, verify_redemption_study as s
from scripts.snapshot import capture
from scripts.research import metric
from pathlib import Path
from decimal import Decimal
import sys, json


def compare(data, cutoff):
    original = s.read_pin()
    (sender,) = original["search"]["sender_census"]
    (recipient,) = set(original["search"]["recipient_audits"]) - {s.MIDAS}
    (burner,) = {row["from"] for row in s.context(original["burns"])[2]}
    samples = [
        logger.summarize_chunks(x["scope"], iter(x["chunks"]), x["stop"], False) for x in data["samples"]
    ]
    periods = monitor.compare(samples)
    seen = set()
    for p in periods:
        if p["counts"] is None:
            continue
        start, end = map(logger.utc_midnight, [p["start"], p["exclusive_end"]])
        p.update(other_address=0, incomplete=0, unread=0)
        rows = []
        for sample in samples:
            for c in sample["chunks"]:
                for tx in c["transactions"]:
                    h = tx["receipt"]
                    n = h["block"]
                    if not start <= h["timestamp"] < end:
                        continue
                    for e in tx["events"]:
                        if e.get("burn_bucket") != "standalone_offchain_redeem":
                            continue
                        if e["from"] != burner:
                            p["other_address"] += 1
                            continue
                        if n + 300 > cutoff:
                            p["incomplete"] += 1
                            continue
                        f = data["follow"].get(str(n))
                        if not f:
                            p["unread"] += 1
                            continue
                        s.require(
                            f["burn_tx"] == h["hash"] and f["shares_raw"] == e["shares_raw"], "wrong pin"
                        )
                        gross = s.gross(dict(**e, block=n, block_hash=h["block_hash"]), {str(n): f["nav"]})
                        matches = [
                            z
                            for z in f["logs"]
                            if (z["sender"], z["recipient"]) == (sender, recipient)
                            and n < z["block"] <= n + 300
                            and s.in_band(z["usdc_raw"], gross)
                        ]
                        row = dict(state="Unresolved", usd=str(Decimal(gross).scaleb(-12)))
                        if len(matches) == 1:
                            z = matches[0]
                            (hdr,) = f["headers"]
                            key = z["tx"], z["log_index"]
                            s.require(
                                hdr["number"] == z["block"]
                                and hdr["hash"] == z["block_hash"]
                                and key not in seen
                                and hdr["timestamp"] > h["timestamp"],
                                "candidate provenance",
                            )
                            seen.add(key)
                            row.update(state="Inferred", seconds=hdr["timestamp"] - h["timestamp"])
                        rows.append(row)
        p["timing"] = metric(rows)
    return periods


if __name__ == "__main__":
    cutoff = int(sys.argv[3])
    print(json.dumps(compare(capture(Path(sys.argv[1]), Path(sys.argv[2]), cutoff), cutoff), indent=2))
