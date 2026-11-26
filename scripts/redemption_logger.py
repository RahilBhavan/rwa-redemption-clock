"""Scan a bounded Ethereum window for OUSG/USTB share supply events."""

import argparse
from contextlib import closing
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from scripts.kill_test import (
    DRPC, OUSG, TRANSFER, USTB, ZERO, address, classify, indexed,
    project_receipt, require, rpc as ethereum_rpc, words,
)


BLOCKPI = "https://ethereum.public.blockpi.network/v1/rpc/public"
PROVIDERS = (DRPC, BLOCKPI)
FUNDS = {OUSG: "OUSG", USTB: "USTB"}
ZERO_TOPIC = indexed(ZERO)
FILTERS = {"mint": [TRANSFER, ZERO_TOPIC], "burn": [TRANSFER, None, ZERO_TOPIC]}
SCHEMA_VERSION = 1


def rpc(url, method, *params):
    try:
        return ethereum_rpc(url, method, *params)
    except subprocess.CalledProcessError as error:
        raise ValueError(f"{url} {method}: {error.stderr.strip()}") from error
    except ValueError as error:
        raise ValueError(f"{url} {method}: {error}") from error


def checked_hex(value, size):
    require(re.fullmatch(r"0x[0-9a-f]{" + str(size * 2) + "}", value), "invalid RPC hex data")
    return value


def header(url, tag):
    block = rpc(url, "eth_getBlockByNumber", hex(tag) if isinstance(tag, int) else tag, False)
    number = int(block["number"], 16)
    require(number >= 0 and (not isinstance(tag, int) or number == tag), "wrong block number")
    return {
        "number": number, "hash": checked_hex(block["hash"], 32),
        "parent_hash": checked_hex(block["parentHash"], 32),
        "timestamp": int(block["timestamp"], 16),
    }


def agreed_header(number):
    left, right = (header(url, number) for url in PROVIDERS)
    require(left == right, f"providers disagree on header {number}")
    return left


def finalized_header():
    for url in PROVIDERS:
        require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum mainnet")
    tips = [header(url, "finalized") for url in PROVIDERS]
    common = min(tip["number"] for tip in tips)
    block = agreed_header(common)
    require(all(tip["number"] != common or tip == block for tip in tips), "finalized header changed")
    return block


def first_at_or_after(timestamp, low, high):
    """Find the first block at a UTC boundary, with a finalized upper bracket."""
    while low < high:
        middle = (low + high) // 2
        if header(PROVIDERS[0], middle)["timestamp"] < timestamp:
            low = middle + 1
        else:
            high = middle
    block = agreed_header(low)
    require(block["timestamp"] >= timestamp, "invalid date boundary")
    if low:
        parent = agreed_header(low - 1)
        require(block["parent_hash"] == parent["hash"] and parent["timestamp"] < timestamp,
                "invalid parent at date boundary")
    return block


def supply_event(log):
    if log["address"] not in FUNDS or log["topics"][:1] != [TRANSFER]:
        return None
    topics = log["topics"]
    if ZERO_TOPIC not in topics[1:3]:
        return None
    require(len(topics) == 3, "invalid share Transfer topics")
    sender, recipient = (address(topic[2:]) for topic in topics[1:])
    amount, = words(log["data"][2:], 1)
    kind = "zero_to_zero" if sender == recipient else ("mint" if sender == ZERO else "burn")
    return {
        "fund": FUNDS[log["address"]], "kind": kind, "log_index": log["index"],
        "from": sender, "to": recipient, "shares_raw": int(amount, 16),
    }


def scan_logs(url, first, last):
    found = {}
    for direction, topics in FILTERS.items():
        logs = rpc(url, "eth_getLogs", {
            "address": list(FUNDS), "fromBlock": hex(first), "toBlock": hex(last), "topics": topics,
        })
        require(isinstance(logs, list), "invalid eth_getLogs response")
        seen = set()
        for raw in logs:
            block = int(raw["blockNumber"], 16)
            index = int(raw["logIndex"], 16)
            key = (block, index)
            require(raw["removed"] is False and first <= block <= last and index >= 0 and key not in seen,
                    "invalid or duplicate range log")
            seen.add(key)
            log = {
                "index": index, "address": checked_hex(raw["address"], 20),
                "topics": [checked_hex(topic, 32) for topic in raw["topics"]],
                "data": checked_hex(raw["data"], 32),
            }
            event = supply_event(log)
            require(event and event["kind"] in (direction, "zero_to_zero"), "log outside query filter")
            entry = {
                **log, "block": block, "block_hash": checked_hex(raw["blockHash"], 32),
                "hash": checked_hex(raw["transactionHash"], 32),
                "transaction_index": int(raw["transactionIndex"], 16),
            }
            require(key not in found or found[key] == entry, "conflicting range logs")
            found[key] = entry
    return found


def read_receipt(tx_hash, block):
    url = PROVIDERS[0]
    raw = rpc(url, "eth_getTransactionReceipt", tx_hash)
    tx = rpc(url, "eth_getTransactionByHash", tx_hash)
    require(raw["transactionHash"] == tx_hash, "wrong transaction receipt")
    receipt = project_receipt(raw, tx, {
        "number": hex(block["number"]), "hash": block["hash"], "timestamp": hex(block["timestamp"]),
    })
    require(receipt["status"] == 1 and receipt["transaction_index"] >= 0, "invalid supply event transaction")
    checked_hex(receipt["from"], 20)
    if receipt["to"] is not None:
        checked_hex(receipt["to"], 20)
    require(re.fullmatch(r"0x(?:[0-9a-f]{2})*", receipt["input"]), "invalid calldata")
    indices = [log["index"] for log in receipt["logs"]]
    require(indices and indices == sorted(set(indices)) and indices[0] >= 0, "invalid receipt log order")
    for log in receipt["logs"]:
        checked_hex(log["address"], 20)
        for topic in log["topics"]:
            checked_hex(topic, 32)
        require(re.fullmatch(r"0x(?:[0-9a-f]{2})*", log["data"]), "invalid receipt log data")
    return receipt


def collect(first, last, anchor):
    start = agreed_header(first)
    end = agreed_header(last) if last != first else start
    if anchor is not None:
        require(start["parent_hash"] == anchor["hash"], "chunk does not extend checkpoint")
    left, right = (scan_logs(url, first, last) for url in PROVIDERS)
    require(left == right, f"providers disagree on supply logs in {first}–{last}")

    by_transaction = {}
    for key in sorted(left):
        log = left[key]
        by_transaction.setdefault((log["block"], log["hash"]), []).append(log)
    headers = {first: start, last: end}
    transactions = []
    for (number, tx_hash), discovered in by_transaction.items():
        if number not in headers:
            headers[number] = agreed_header(number)
        receipt = read_receipt(tx_hash, headers[number])
        receipt_logs = [
            {**log, "block": number, "block_hash": receipt["block_hash"],
             "hash": tx_hash, "transaction_index": receipt["transaction_index"]}
            for log in receipt["logs"] if supply_event(log) is not None
        ]
        require(receipt_logs == discovered, "range logs and receipt supply logs differ")
        events = [supply_event(log) for log in discovered]
        match, reason = None, None
        if any(event["kind"] == "burn" for event in events):
            try:
                match = classify(receipt)
            except ValueError as error:
                reason = str(error)
        for event in events:
            if event["kind"] == "burn":
                if match and (match["fund"], match["burn_log"]) == (event["fund"], event["log_index"]):
                    event["payout"] = match
                else:
                    event["unmatched"] = reason or "burn is outside the receipt's matched redemption"
        transactions.append({"receipt": receipt, "events": events})

    return {"previous": anchor, "first": start, "last": end, "transactions": transactions}


def bind_window(db, window):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS scope (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS chunks (first INTEGER PRIMARY KEY, last INTEGER UNIQUE NOT NULL, "
                   "evidence TEXT NOT NULL)")
        db.execute("INSERT OR IGNORE INTO scope VALUES (1, ?)", (json.dumps(window, sort_keys=True),))
        require(read_window(db) == window, "database belongs to a different scan window or version")


def read_window(db):
    row = db.execute("SELECT config FROM scope WHERE id = 1").fetchone()
    require(row is not None, "missing scan window")
    return json.loads(row[0])


def checkpoint(db):
    row = db.execute("SELECT evidence FROM chunks ORDER BY last DESC LIMIT 1").fetchone()
    return json.loads(row[0])["last"] if row else None


def commit_chunk(db, chunk, expected):
    with db:
        db.execute("BEGIN IMMEDIATE")
        require(checkpoint(db) == expected, "checkpoint advanced in another run; rerun to resume")
        db.execute("INSERT INTO chunks VALUES (?, ?, ?)", (
            chunk["first"]["number"], chunk["last"]["number"], json.dumps(chunk),
        ))


def scan(db, window, chunk_size, max_chunks):
    anchor = checkpoint(db)
    tip = finalized_header()
    if anchor is not None:
        require(anchor["number"] <= tip["number"] and agreed_header(anchor["number"]) == anchor,
                "checkpoint is ahead of or differs from the agreed finalized chain")
    if "from_block" in window:
        start, stop = window["from_block"], window["through_block"] + 1
    else:
        after, before = window["from_timestamp"], window["before_timestamp"]
        if tip["timestamp"] < after:
            return {"state": "waiting_for_start", "finalized": tip, "committed_chunks": 0}
        start = (anchor["number"] + 1 if anchor else
                 first_at_or_after(after, 0, tip["number"])["number"])
        stop = first_at_or_after(before, start, tip["number"])["number"] if tip["timestamp"] >= before else None

    next_block = anchor["number"] + 1 if anchor else start
    eligible_last = min(tip["number"], stop - 1) if stop is not None else tip["number"]
    count = 0
    while next_block <= eligible_last and count < max_chunks:
        previous = anchor
        if previous is None and next_block > 0:
            previous = agreed_header(next_block - 1)
        last = min(eligible_last, next_block + chunk_size - 1)
        chunk = collect(next_block, last, previous)
        commit_chunk(db, chunk, anchor)
        anchor = chunk["last"]
        next_block = last + 1
        count += 1

    if next_block <= eligible_last:
        state = "batch_limit"
    elif stop == next_block:
        state = "complete"
    elif anchor is None:
        state = "waiting_for_start"
    else:
        state = "waiting_for_finality"
    return {
        "state": state, "finalized": tip, "committed_chunks": count,
        "scanned_through": anchor, "next_block": next_block,
        "stop_block_exclusive": stop,
    }


def report(db):
    window = read_window(db)
    chunks = [json.loads(row[0]) for row in db.execute("SELECT evidence FROM chunks ORDER BY first")]
    counts = {fund: dict(mints=0, burns=0, matched_burns=0, unmatched_burns=0, zero_to_zero=0)
              for fund in FUNDS.values()}
    blocks = 0
    for chunk in chunks:
        blocks += chunk["last"]["number"] - chunk["first"]["number"] + 1
        for transaction in chunk["transactions"]:
            for event in transaction["events"]:
                counter = counts[event["fund"]]
                if event["kind"] == "burn":
                    counter["burns"] += 1
                    counter["matched_burns" if "payout" in event else "unmatched_burns"] += 1
                else:
                    counter["mints" if event["kind"] == "mint" else "zero_to_zero"] += 1
    return {"window": window, "blocks_scanned": blocks, "funds": counts, "chunks": chunks}


def utc_midnight(value):
    return int(datetime.combine(date.fromisoformat(value), datetime.min.time(), timezone.utc).timestamp())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan", help="append a bounded amount of finalized coverage")
    scan_parser.add_argument("--db", type=Path, required=True)
    scan_parser.add_argument("--from-block", type=int)
    scan_parser.add_argument("--through-block", type=int, help="inclusive")
    scan_parser.add_argument("--from-date", type=utc_midnight, metavar="YYYY-MM-DD")
    scan_parser.add_argument("--before-date", type=utc_midnight, metavar="YYYY-MM-DD", help="exclusive UTC date")
    scan_parser.add_argument("--chunk-size", type=int, choices=range(1, 101), default=100, metavar="1..100")
    scan_parser.add_argument("--max-chunks", type=int, choices=range(1, 65), default=12, metavar="1..64")
    commands.add_parser("report", help="export stored coverage and receipt evidence without RPC").add_argument(
        "--db", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "report":
            with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                result = report(db)
        else:
            window = {"version": SCHEMA_VERSION, "chain_id": 1}
            blocks = (args.from_block, args.through_block)
            dates = (args.from_date, args.before_date)
            if None not in blocks and dates == (None, None) and 0 <= blocks[0] <= blocks[1]:
                window.update(zip(("from_block", "through_block"), blocks))
            elif None not in dates and blocks == (None, None) and dates[0] < dates[1]:
                window.update(zip(("from_timestamp", "before_timestamp"), dates))
            else:
                parser.error("specify an ordered block pair or an ordered UTC date pair")
            args.db.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(args.db)) as db:
                bind_window(db, window)
                result = scan(db, window, args.chunk_size, args.max_chunks)
        print(json.dumps(result, indent=2, sort_keys=True))
    except (KeyError, IndexError, TypeError, ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Logger stopped: {error}. Earlier committed chunks are retained.\n")


if __name__ == "__main__":
    main()
