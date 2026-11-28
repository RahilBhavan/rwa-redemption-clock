"""Replay the historical same-wallet credit screen as a negative control."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
from functools import lru_cache
import json

from scripts.kill_test import (
    DRPC, EVIDENCE, PUBLICNODE, REDEMPTION_IDLE, TRANSFER, USDC, address, indexed, project_receipt, require, words,
)
from scripts.redemption_logger import (
    BLOCKPI, agreed_header, checked_hex, finalized_header, first_at_or_after, rpc,
)
from scripts.verify_ustb_range import inputs, pin

PIN = EVIDENCE.with_name("ustb-delayed-usdc.json")
CUTOFF = int(datetime(2026, 11, 27, 3, 30, tzinfo=timezone.utc).timestamp())
HORIZON_BLOCKS = 7200
NAV_SCALE = 10**6  # RedemptionIdle CHAINLINK_FEED_PRECISION


def targets():
    for window in ("neutral", "selected"):
        receipts = inputs(window)["receipts"]
        for row in pin(window)["burns"]:
            if row["burn_bucket"] == "standalone_offchain_redeem":
                receipt = receipts[row["hash"]]
                yield {
                    "window": window, "tx": row["hash"], "block": row["block"],
                    "log_index": row["log_index"], "timestamp": receipt["timestamp"],
                    "tx_index": receipt["transaction_index"], "burner": row["from"],
                    "shares_raw": row["shares_raw"],
                }


def transfer_chunk(url, first, last, recipient=None, sender=None):
    topics = [TRANSFER]
    if sender is not None or recipient is not None:
        topics += [None if sender is None else indexed(sender)]
    if recipient is not None:
        topics.append(indexed(recipient))
    chunk = rpc(url, "eth_getLogs", {
        "address": USDC, "topics": topics, "fromBlock": hex(first), "toBlock": hex(last),
    })
    require(isinstance(chunk, list), "invalid USDC log response")
    logs = {}
    for raw in chunk:
        block, index = int(raw["blockNumber"], 16), int(raw["logIndex"], 16)
        tx_index = int(raw["transactionIndex"], 16)
        require(first <= block <= last and index >= 0 and tx_index >= 0 and (block, index) not in logs
                and raw["removed"] is False and raw["address"] == USDC and len(raw["topics"]) == 3
                and raw["topics"][0] == TRANSFER, "USDC transfer outside filter or duplicated")
        origin, payee = (address(checked_hex(topic, 32)[2:]) for topic in raw["topics"][1:])
        require(recipient is None or payee == recipient, "USDC transfer outside recipient filter")
        require(sender is None or origin == sender, "USDC transfer outside sender filter")
        logs[block, index] = {
            "block": block, "log_index": index, "tx_index": tx_index,
            "block_hash": checked_hex(raw["blockHash"], 32),
            "tx": checked_hex(raw["transactionHash"], 32), "sender": origin, "recipient": payee,
            "usdc_raw": int(checked_hex(raw["data"], 32), 16),
        }
    return [logs[key] for key in sorted(logs)]


def credits(url, burner, first, last):
    size = 100 if url == DRPC else 1000

    def query(start):
        return transfer_chunk(url, start, min(last, start + size - 1), burner)

    with ThreadPoolExecutor(max_workers=3) as pool:
        return [{key: value for key, value in log.items() if key != "recipient"}
                for chunk in pool.map(query, range(first, last + 1, size)) for log in chunk]


def parse_nav(response, timestamp):
    bad_data, updated, nav = (int(word, 16) for word in words(checked_hex(response, 96)[2:], 3))
    require(bad_data == 0 and 0 < updated <= timestamp and nav > 0, "unusable NAV proxy")
    return updated, nav


def merged(spans):
    combined = []
    for start, stop in sorted(spans):
        if combined and start <= combined[-1][1] + 1:
            combined[-1] = (combined[-1][0], max(combined[-1][1], stop))
        else:
            combined.append((start, stop))
    return combined


def collect():
    tip = finalized_header()
    require(tip["timestamp"] >= CUTOFF, "delayed search cutoff has not finalized")
    burns = list(targets())
    cutoff = first_at_or_after(CUTOFF, min(burn["block"] for burn in burns), tip["number"])
    for burn in burns:
        burn["through_block"] = min(burn["block"] + HORIZON_BLOCKS, cutoff["previous"]["number"])

    spans = defaultdict(list)
    for burn in burns:
        spans[burn["burner"]].append((burn["block"], burn["through_block"]))

    @lru_cache(maxsize=None)
    def block(number):
        return agreed_header(number)

    credits_by_recipient = defaultdict(list)
    for burner, ranges in spans.items():
        for first, last in merged(ranges):
            left, right = (credits(url, burner, first, last) for url in (DRPC, BLOCKPI))
            require(left == right, "USDC credit providers disagree")
            for log in left:
                header = block(log["block"])
                require(header["hash"] == log["block_hash"] and header["timestamp"] < CUTOFF,
                        "USDC log differs from the agreed header or time bounds")
                credits_by_recipient[burner].append({**log, "timestamp": header["timestamp"]})

    rows = []
    scale = rpc(DRPC, "eth_call", {"to": REDEMPTION_IDLE, "data": "0x8e7dc4c0"}, hex(burns[0]["block"]))
    require(int(checked_hex(scale, 32), 16) == NAV_SCALE, "NAV precision differs from pin")
    for burn in burns:
        later = [log for log in credits_by_recipient[burn["burner"]]
                 if (log["block"] > burn["block"] or
                     (log["block"] == burn["block"] and log["tx_index"] > burn["tx_index"]
                      and log["log_index"] > burn["log_index"]))
                 and log["block"] <= burn["through_block"]]
        # Historical manager read. BlockPI did not serve historical execution for this call.
        response = rpc(DRPC, "eth_call", {"to": REDEMPTION_IDLE, "data": "0x3aeef3d3"}, hex(burn["block"]))
        updated, nav = parse_nav(response, burn["timestamp"])
        rows.append({
            **burn, "last_header": block(burn["through_block"]),
            "nav_proxy_raw": nav, "nav_updated": updated, "credits": later,
        })
    return {
        "cutoff_timestamp": CUTOFF, "cutoff_boundary": cutoff, "burns": rows,
        "candidate_receipts": candidate_receipts(rows),
    }


def report(rows):
    for row in rows:
        gross = Decimal(row["shares_raw"]) * row["nav_proxy_raw"] / NAV_SCALE
        groups = defaultdict(list)
        for credit in row["credits"]:
            diff = Decimal(100) * (credit["usdc_raw"] - gross) / gross
            groups[credit["sender"]].append({
                **credit, "seconds_after_burn": credit["timestamp"] - row["timestamp"],
                "percent_difference_from_gross_proxy": str(round(diff, 6)),
                "within_one_percent": abs(diff) <= 1,
                "dust_below_one_usdc": credit["usdc_raw"] < NAV_SCALE,
                "from_documented_instant_manager": credit["sender"] == REDEMPTION_IDLE,
            })
        yield {
            **{key: value for key, value in row.items() if key != "credits"},
            "gross_usdc_proxy_raw": str(gross), "credits_by_sender": dict(groups),
        }


def amount_candidates(results):
    for result in results:
        for group in result["credits_by_sender"].values():
            for credit in group:
                if credit["within_one_percent"] and not credit["dust_below_one_usdc"]:
                    yield result, credit


def candidate_receipts(rows):
    receipts = {}
    for result, credit in amount_candidates(report(rows)):
        txid = credit["tx"]
        if txid not in receipts:
            receipts[txid] = project_receipt(
                rpc(PUBLICNODE, "eth_getTransactionReceipt", txid),
                rpc(PUBLICNODE, "eth_getTransactionByHash", txid),
                rpc(PUBLICNODE, "eth_getBlockByNumber", hex(credit["block"]), False),
            )
        validate_candidate(result, credit, receipts[txid])
    return receipts


def validate_candidate(burn, credit, receipt):
    require(receipt["hash"] == credit["tx"] and receipt["status"] == 1
            and receipt["block_hash"] == credit["block_hash"] and receipt["block"] == credit["block"]
            and receipt["timestamp"] == credit["timestamp"] and receipt["transaction_index"] == credit["tx_index"],
            "candidate receipt provenance mismatch")
    require({
        "index": credit["log_index"], "address": USDC,
        "topics": [TRANSFER, indexed(credit["sender"]), indexed(burn["burner"])],
        "data": f"0x{credit['usdc_raw']:064x}",
    } in receipt["logs"], "candidate transfer missing from receipt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="re-read and compare public evidence")
    args = parser.parse_args()
    try:
        rows = json.loads(PIN.read_text())
        if args.live:
            require(collect() == rows, "delayed USDC search differs from pin")
        results = list(report(rows["burns"]))
        for result, credit in amount_candidates(results):
            validate_candidate(result, credit, rows["candidate_receipts"][credit["tx"]])
        print(json.dumps(results, indent=2))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Verification failed: {error}\n")


if __name__ == "__main__":
    main()
