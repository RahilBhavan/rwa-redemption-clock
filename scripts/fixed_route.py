"""Collect a separate later cohort without retraining or overwriting original evidence."""

from pathlib import Path
import sys, time
from scripts import verify_redemption_study as s, redemption_logger as logger
from scripts.check_extension import price_at
from scripts.snapshot import capture


def collect(root, folder, cutoff):
    folder.mkdir(parents=True, exist_ok=True)
    data = capture(root, folder, cutoff)
    original = s.read_pin()
    (sender,) = original["search"]["sender_census"]
    (recipient,) = set(original["search"]["recipient_audits"]) - {s.MIDAS}
    (burner,) = {x["from"] for x in s.context(original["burns"])[2]}
    pending = []
    for sample in data["samples"]:
        for chunk in sample["chunks"]:
            for x in chunk["transactions"]:
                for e in x["events"]:
                    if e.get("burn_bucket") != "standalone_offchain_redeem":
                        continue
                    h = x["receipt"]
                    if e["from"] != burner:
                        print("Separate address requires independent search at", h["block"])
                        continue
                    n = h["block"]
                    if n + 300 > cutoff:
                        print("Incomplete horizon at", n)
                        continue
                    if str(n) in data["follow"]:
                        s.require(data["follow"][str(n)]["burn_tx"] == h["hash"], "cached burn conflict")
                        continue
                    pending.append((n, h, e))
    s.require(
        len(set(n for n, _, _ in pending)) == len(pending), "multiple burns require log-level pricing keys"
    )
    if not pending:
        return
    s.require(logger.finalized_header(s.LOG_PROVIDERS)["number"] >= cutoff, "cutoff not final")
    ranges = s.merged([(n + 1, n + 300) for n, _, _ in pending])
    logs = [z for lo, hi in s.chunked(ranges, 100) for z in s.agreed_transfers(lo, hi, recipient, sender)]
    for n, h, e in pending:
        burn = dict(**e, block=n, block_hash=h["block_hash"])
        time.sleep(2.2)
        nav = price_at(burn)
        price = s.gross(burn, {str(n): nav})
        hits = [z for z in logs if n < z["block"] <= n + 300]
        matches = [z for z in hits if s.in_band(z["usdc_raw"], price)]
        headers = [logger.agreed_header(z["block"]) for z in matches]
        s.require(all(a["hash"] == z["block_hash"] for a, z in zip(headers, matches)), "header disagreement")
        result = dict(
            burn_tx=h["hash"],
            block=n,
            shares_raw=e["shares_raw"],
            nav=nav,
            logs=hits,
            headers=headers,
            seconds=[a["timestamp"] - h["timestamp"] for a in headers],
        )
        with (folder / f"{n}.json").open("xb") as f:
            f.write(s.canonical(result))


if __name__ == "__main__":
    collect(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
