"""Compare issuer logs on exceptional receipts to a fresh second-provider projection."""

from scripts import kill_test as k, verify_redemption_study as s
import gzip, json
from pathlib import Path


def cases():
    b = s.read_pin()
    _, r, _, _ = s.context(b["burns"])
    found = {
        e["hash"]: b["burns"]["receipts"][e["hash"]]
        for e in r["burns"]
        if e["burn_bucket"] == "unclassified_burn"
    }
    for sample in json.loads(gzip.decompress(Path("evidence/later.json.gz").read_bytes()))["samples"]:
        for c in sample["chunks"]:
            for x in c["transactions"]:
                if any(
                    e.get("burn_bucket") == "unclassified_burn"
                    or (e["fund"] == "OUSG" and e["kind"] == "burn")
                    for e in x["events"]
                ):
                    found[x["receipt"]["hash"]] = x["receipt"]
    return found


def project(r):
    return [
        r["block_hash"],
        r["status"],
        r["to"],
        [z for z in r["logs"] if z["address"] in (k.OUSG, k.USTB, k.ONDO_MANAGER, k.REDEMPTION_IDLE, k.USDC)],
    ]


if __name__ == "__main__":
    for tx, r in cases().items():
        for url in (s.DRPC, s.BLOCKPI):
            live = k.rpc(url, "eth_getTransactionReceipt", tx)
            view = [
                live["blockHash"],
                int(live["status"], 16),
                live["to"],
                [
                    dict(
                        index=int(z["logIndex"], 16), address=z["address"], topics=z["topics"], data=z["data"]
                    )
                    for z in live["logs"]
                    if z["address"] in (k.OUSG, k.USTB, k.ONDO_MANAGER, k.REDEMPTION_IDLE, k.USDC)
                ],
            ]
            k.require(live["transactionHash"] == tx and project(r) == view, "receipt drift")
        print(tx, k.digest(s.canonical(view)), flush=True)
