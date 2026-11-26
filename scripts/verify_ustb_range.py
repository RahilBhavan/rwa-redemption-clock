"""Re-read the selected USTB burn denominator without running the logger."""

from collections import Counter
import json

from scripts.kill_test import EVIDENCE, DRPC, PUBLICNODE, TRANSFER, USTB, ZERO, indexed, project_receipt, require, rpc
from scripts.redemption_logger import BLOCKPI, classify_burns, supply_event


PIN = EVIDENCE.with_name("ustb-selected-burns.json")
FIRST, LAST = 26499600, 26501449


def burn_logs(url):
    require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum mainnet")
    logs = []
    for first in range(FIRST, LAST + 1, 100):
        logs.extend(rpc(url, "eth_getLogs", {
            "address": USTB, "topics": [TRANSFER, None, indexed(ZERO)],
            "fromBlock": hex(first), "toBlock": hex(min(LAST, first + 99)),
        }))
    return sorted(logs, key=lambda log: (int(log["blockNumber"], 16), int(log["logIndex"], 16)))


def read_receipts(logs):
    require(rpc(PUBLICNODE, "eth_chainId") == "0x1", "expected Ethereum mainnet")
    receipts = {}
    for log in logs:
        txid = log["transactionHash"]
        if txid not in receipts:
            receipts[txid] = project_receipt(
                rpc(PUBLICNODE, "eth_getTransactionReceipt", txid),
                rpc(PUBLICNODE, "eth_getTransactionByHash", txid),
                rpc(PUBLICNODE, "eth_getBlockByNumber", log["blockNumber"], False),
            )
    return receipts


def summarize(logs, receipts):
    indexed_burns = {}
    for raw in logs:
        receipt = receipts[raw["transactionHash"]]
        index = int(raw["logIndex"], 16)
        key = (receipt["hash"], index)
        require(key not in indexed_burns and raw["removed"] is False and receipt["status"] == 1
                and FIRST <= int(raw["blockNumber"], 16) == receipt["block"] <= LAST
                and raw["blockHash"] == receipt["block_hash"]
                and int(raw["transactionIndex"], 16) == receipt["transaction_index"], "invalid burn provenance")
        indexed_burns[key] = {field: raw[field] for field in ("address", "topics", "data")}

    rows = []
    for txid, receipt in receipts.items():
        events = []
        for log in receipt["logs"]:
            if log["address"] == USTB and log["topics"][:1] == [TRANSFER] and log["topics"][2:] == [indexed(ZERO)]:
                raw = indexed_burns.pop((txid, log["index"]), None)
                require(raw == {field: log[field] for field in ("address", "topics", "data")},
                        "receipt and range burn logs differ")
                event = supply_event(log)
                if event["kind"] == "burn":
                    events.append(event)
        classify_burns(receipt, events)
        rows.extend({"block": receipt["block"], "block_hash": receipt["block_hash"], "hash": txid, **event}
                    for event in events)
    require(not indexed_burns, "range log missing from receipts")
    rows.sort(key=lambda row: (row["block"], row["log_index"]))
    return {"from_block": FIRST, "through_block": LAST, "burn_logs": len(rows),
            "zero_to_zero_excluded": len(logs) - len(rows),
            "burn_buckets": dict(Counter(row["burn_bucket"] for row in rows)), "burns": rows}


def main():
    logs = burn_logs(DRPC)
    require(logs == burn_logs(BLOCKPI), "USTB range log providers disagree")
    result = summarize(logs, read_receipts(logs))
    require(result == json.loads(PIN.read_text()), "USTB range audit differs from pin")
    print(json.dumps({key: value for key, value in result.items() if key != "burns"}, indent=2))


if __name__ == "__main__":
    main()
