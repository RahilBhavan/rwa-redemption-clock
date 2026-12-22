"""Verify the complete Ethereum USTB burn filters in two pinned windows."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import json

from scripts.kill_test import DRPC, EVIDENCE, TRANSFER, USTB, ZERO, indexed, project_receipt, require, verify_runtime
from scripts.redemption_logger import PROVIDERS, agreed_header, finalized_header, rpc, classify_burns, supply_event


LOG_FIELDS = ("address", "blockHash", "blockNumber", "data", "logIndex",
              "removed", "topics", "transactionHash", "transactionIndex")
WINDOWS = {"selected": (26499600, 26501449), "neutral": (26485000, 26492199)}


def pin(window):
    return json.loads(EVIDENCE.with_name(f"ustb-{window}-burns.json").read_text())


def inputs(window):
    return json.loads(EVIDENCE.with_name(f"ustb-{window}-inputs.json").read_text())


def burn_logs(url, first, last, tokens=(USTB,), size=100):
    require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum mainnet")
    size = min(size, 100) if url == PROVIDERS[0] else size

    def query(start):
        stop = min(last, start + size - 1)
        chunk = rpc(url, "eth_getLogs", {
            "address": tokens[0] if len(tokens) == 1 else list(tokens),
            "topics": [TRANSFER, None, indexed(ZERO)],
            "fromBlock": hex(start), "toBlock": hex(stop),
        })
        require(isinstance(chunk, list), "invalid eth_getLogs response")
        require(all(start <= int(raw["blockNumber"], 16) <= stop and raw["address"] in tokens
                    and raw["topics"][:1] == [TRANSFER] and raw["topics"][2:] == [indexed(ZERO)]
                    for raw in chunk), "burn log outside query filter")
        return [{field: raw[field] for field in LOG_FIELDS} for raw in chunk]

    with ThreadPoolExecutor(max_workers=1 if url == PROVIDERS[0] else 3) as pool:
        logs = [log for chunk in pool.map(query, range(first, last + 1, size)) for log in chunk]
    return sorted(logs, key=lambda log: (int(log["blockNumber"], 16), int(log["logIndex"], 16)))


def agreed_burn_logs(first, last, tokens=(USTB,), size=100, providers=PROVIDERS):
    with ThreadPoolExecutor(max_workers=2) as pool:
        left, right = pool.map(lambda url: burn_logs(url, first, last, tokens, size), providers)
    require(left == right, "USTB range log providers disagree")
    return left


def read_receipts(logs):
    # dRPC: PublicNode drops receipts after about a week.
    require(rpc(DRPC, "eth_chainId") == "0x1", "expected Ethereum mainnet")
    blocks = {log["transactionHash"]: log["blockNumber"] for log in logs}

    def read(txid):
        return txid, project_receipt(
            rpc(DRPC, "eth_getTransactionReceipt", txid),
            rpc(DRPC, "eth_getTransactionByHash", txid),
            rpc(DRPC, "eth_getBlockByNumber", blocks[txid], False),
        )

    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(pool.map(read, blocks))


def summarize(logs, receipts, first, last, token=USTB):
    indexed_burns = {}
    positions = set()
    for raw in logs:
        txid = raw["transactionHash"]
        receipt = receipts[txid]
        index = int(raw["logIndex"], 16)
        block = int(raw["blockNumber"], 16)
        key = (txid, index)
        require((block, index) not in positions and index >= 0 and raw["removed"] is False
                and receipt["hash"] == txid and receipt["status"] == 1
                and first <= block == receipt["block"] <= last and raw["blockHash"] == receipt["block_hash"]
                and int(raw["transactionIndex"], 16) == receipt["transaction_index"], "invalid burn provenance")
        positions.add((block, index))
        indexed_burns[key] = {field: raw[field] for field in ("address", "topics", "data")}

    rows = []
    zero_to_zero = 0
    for txid, receipt in receipts.items():
        require(receipt["hash"] == txid, "receipt key and hash differ")
        events = []
        for log in receipt["logs"]:
            if log["address"] == token and log["topics"][:1] == [TRANSFER] and log["topics"][2:] == [indexed(ZERO)]:
                raw = indexed_burns.pop((txid, log["index"]), None)
                require(raw == {field: log[field] for field in ("address", "topics", "data")},
                        "receipt and range burn logs differ")
                event = supply_event(log)
                if event["kind"] == "burn":
                    events.append(event)
                else:
                    zero_to_zero += 1
        classify_burns(receipt, events)
        rows.extend({"block": receipt["block"], "block_hash": receipt["block_hash"], "hash": txid, **event}
                    for event in events)
    require(not indexed_burns, "range log missing from receipts")
    rows.sort(key=lambda row: (row["block"], row["log_index"]))
    return {"from_block": first, "through_block": last, "burn_logs": len(rows),
            "zero_to_zero_excluded": zero_to_zero,
            "burn_buckets": dict(Counter(row["burn_bucket"] for row in rows)), "burns": rows}


def totals(result):
    shares = Counter()
    for row in result["burns"]:
        shares[row["burn_bucket"]] += row["shares_raw"]
    total = sum(shares.values())
    matched = shares["matched_direct"] + shares["matched_routed"]

    def percentage(amount):
        return str(round(Decimal(100) * amount / total, 3)) if total else None

    return {
        "total_shares_raw": total,
        "matched_burn_logs": sum(result["burn_buckets"].get(key, 0)
                                 for key in ("matched_direct", "matched_routed")),
        "matched_shares_raw": matched,
        "matched_percent_of_shares": percentage(matched),
        "buckets": {bucket: {
            "burn_logs": result["burn_buckets"][bucket], "shares_raw": amount,
            "percent_of_shares": percentage(amount),
        } for bucket, amount in shares.items()},
    }


def verify(window, offline):
    first, last = WINDOWS[window]
    fixture = inputs(window)
    if offline:
        logs, receipts, boundaries = (fixture[key] for key in ("logs", "receipts", "boundaries"))
    else:
        require(finalized_header()["number"] >= last, "USTB range extends past finality")
        boundaries = [agreed_header(block) for block in (first, last)]
        deployments = json.loads(EVIDENCE.read_text())["ustb-routed"]["contract_checks"]["code"]
        for bound in (first, last):
            for contract in deployments:
                verify_runtime(contract, hex(bound))
        logs = agreed_burn_logs(first, last)
        receipts = read_receipts(logs)
        require(dict(logs=logs, receipts=receipts, boundaries=boundaries) == fixture, "USTB inputs differ from pin")
    result = summarize(logs, receipts, first, last)
    require(result == pin(window), "USTB range audit differs from pin")
    return {
        "window": window, "from_block": first, "through_block": last,
        "endpoint_block_times_utc": [datetime.fromtimestamp(b["timestamp"], timezone.utc).isoformat()
                                     for b in boundaries],
        "burn_logs": result["burn_logs"], "zero_to_zero_excluded": result["zero_to_zero_excluded"], **totals(result),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", choices=[*WINDOWS, "all"], default="selected")
    parser.add_argument("--offline", action="store_true", help="reclassify the pinned public logs and receipts")
    args = parser.parse_args()
    try:
        windows = WINDOWS if args.window == "all" else (args.window,)
        results = [verify(window, args.offline) for window in windows]
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Verification failed: {error}\n")
    print(json.dumps(results if args.window == "all" else results[0], indent=2))


if __name__ == "__main__":
    main()
