"""Scan a bounded Ethereum window for OUSG/USTB share supply events."""

import argparse
from contextlib import closing
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import sqlite3

from scripts.kill_test import (
    DRPC, OFFCHAIN_REDEEM, OUSG, PUBLICNODE, REDEMPTION_IDLE, TRANSFER, USTB, ZERO, address, classify, indexed,
    project_receipt, require, rpc, words,
)


BLOCKPI = "https://ethereum.public.blockpi.network/v1/rpc/public"
# Pinned block ranges and the verification commands read old blocks, which PublicNode refuses (HTTP 403).
# Calendar windows read recent blocks from DATE_PROVIDERS.
PROVIDERS = (DRPC, BLOCKPI)
DATE_PROVIDERS = (PUBLICNODE, DRPC)
FUNDS = {OUSG: "OUSG", USTB: "USTB"}
ZERO_TOPIC = indexed(ZERO)
FILTERS = {"mint": [TRANSFER, ZERO_TOPIC], "burn": [TRANSFER, None, ZERO_TOPIC]}
SCHEMA_VERSION = 2
ADMIN_BURN = "0xa0222c54f2ca627a77e5ce2b2b1346919bc0357e1501f9817c567e5151397c81"
BRIDGE = "0xb636c803e5654f044e1b724dda035449558155d348b39be4ffb37988592461bf"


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


def agreed_header(number, providers=PROVIDERS):
    left, right = (header(url, number) for url in providers)
    require(left == right, f"providers disagree on header {number}")
    return left


def finalized_header(providers=PROVIDERS):
    for url in providers:
        require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum mainnet")
    tips = [header(url, "finalized") for url in providers]
    common = min(tip["number"] for tip in tips)
    block = agreed_header(common, providers)
    require(all(tip["number"] != common or tip == block for tip in tips), "finalized header changed")
    return block


def first_at_or_after(timestamp, low, high, providers=PROVIDERS):
    """Find the first block at a UTC boundary, with a finalized upper bracket."""
    while low < high:
        middle = (low + high) // 2
        if header(providers[0], middle)["timestamp"] < timestamp:
            low = middle + 1
        else:
            high = middle
    block = agreed_header(low, providers)
    require(block["timestamp"] >= timestamp, "invalid date boundary")
    parent = None
    if low:
        parent = agreed_header(low - 1, providers)
        require(block["parent_hash"] == parent["hash"] and parent["timestamp"] < timestamp,
                "invalid parent at date boundary")
    return {"header": block, "previous": parent}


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


def read_receipt(tx_hash, block, url=PROVIDERS[0]):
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


def burn_bucket(event, receipt):
    if event["fund"] != "USTB":
        return "unclassified_burn"
    # The reviewed USTB implementation emits these markers immediately after _burn.
    marker = next((log for log in receipt["logs"] if log["index"] == event["log_index"] + 1), None)
    if marker is None or marker["address"] != USTB or len(marker["topics"]) != 3:
        return "unclassified_burn"
    topic, _, source = marker["topics"]
    amount = f"{event['shares_raw']:064x}"
    if topic == BRIDGE and marker["topics"][1] == indexed(event["from"]):
        # Bridge data head is caller, amount, string offset, and destination chain ID.
        data = marker["data"]
        if (len(data) >= 322 and data[:66] == indexed(event["from"])
                and data[66:130] == amount and data[130:194] == f"{128:064x}"):
            return "book_entry" if data[194:258] == "0" * 64 else "bridge"
    if source == indexed(event["from"]) and marker["data"] == "0x" + amount:
        if topic == ADMIN_BURN:
            return "admin_burn"
        if topic == OFFCHAIN_REDEEM and event["from"] != REDEMPTION_IDLE:
            token_arg = indexed(USTB)[2:]
            book_inputs = ("0xa9059cbb" + token_arg + amount,
                           "0x23b872dd" + indexed(event["from"])[2:] + token_arg + amount)
            if receipt["to"] == USTB and receipt["input"] in book_inputs:
                return "book_entry"
            if (receipt["to"] == USTB and receipt["from"] == event["from"]
                    and receipt["input"] == "0xa1bee8f1" + amount
                    and marker["topics"][1] == indexed(event["from"])):
                return "standalone_offchain_redeem"
            return "offchain_redeem_or_book_entry"
    return "unclassified_burn"


def classify_burns(receipt, events):
    if all(event["kind"] != "burn" for event in events):
        return
    match, reason = None, None
    try:
        match = classify(receipt)
    except ValueError as error:
        reason = str(error)
    for event in events:
        if event["kind"] != "burn":
            continue
        if match and (match["fund"], match["burn_log"]) == (event["fund"], event["log_index"]):
            # Keep the v2 wire field for existing SQLite checkpoints and pinned exports.
            payout = match.copy()
            payout.pop("same_transaction")
            payout["payout_minus_burn_blocks"] = 0
            event["payout"] = payout
            event["burn_bucket"] = "matched_" + match["route"]
        else:
            event["unmatched"] = reason or "burn is outside the receipt's matched redemption"
            event["burn_bucket"] = burn_bucket(event, receipt)


def collect(first, last, anchor, providers=PROVIDERS):
    start = agreed_header(first, providers)
    end = agreed_header(last, providers) if last != first else start
    if anchor is not None:
        require(start["parent_hash"] == anchor["hash"], "chunk does not extend checkpoint")
    left, right = (scan_logs(url, first, last) for url in providers)
    require(left == right, f"providers disagree on supply logs in {first}–{last}")

    by_transaction = {}
    for key in sorted(left):
        log = left[key]
        by_transaction.setdefault((log["block"], log["hash"]), []).append(log)
    headers = {first: start, last: end}
    transactions = []
    for (number, tx_hash), discovered in by_transaction.items():
        if number not in headers:
            headers[number] = agreed_header(number, providers)
        receipt = read_receipt(tx_hash, headers[number], providers[0])
        receipt_logs = [
            {**log, "block": number, "block_hash": receipt["block_hash"],
             "hash": tx_hash, "transaction_index": receipt["transaction_index"]}
            for log in receipt["logs"] if supply_event(log) is not None
        ]
        require(receipt_logs == discovered, "range logs and receipt supply logs differ")
        events = [supply_event(log) for log in discovered]
        classify_burns(receipt, events)
        transactions.append({"receipt": receipt, "events": events})

    return {"previous": anchor, "first": start, "last": end, "transactions": transactions}


def bind_window(db, window):
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS scope (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS chunks (first INTEGER PRIMARY KEY, last INTEGER UNIQUE NOT NULL, "
                   "evidence TEXT NOT NULL)")
        db.execute("INSERT OR IGNORE INTO scope VALUES (1, ?)", (json.dumps(window, sort_keys=True),))
        require(read_window(db) == window, "database belongs to a different scan window or version")
        db.execute("CREATE TABLE IF NOT EXISTS date_stop (id INTEGER PRIMARY KEY CHECK (id = 1), evidence TEXT NOT NULL)")


def read_window(db):
    row = db.execute("SELECT config FROM scope WHERE id = 1").fetchone()
    require(row is not None, "missing scan window")
    window = json.loads(row[0])
    require(window["version"] == SCHEMA_VERSION,
            "different scan window or version: use a fresh v2 database or report with the v1 code")
    return window


def read_date_stop(db):
    row = db.execute("SELECT evidence FROM date_stop WHERE id = 1").fetchone()
    return json.loads(row[0]) if row else None


def record_date_stop(db, boundary):
    with db:
        db.execute("INSERT OR IGNORE INTO date_stop VALUES (1, ?)", (json.dumps(boundary),))
        require(read_date_stop(db) == boundary, "stored exclusive date boundary differs")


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


def scan(db, window, chunk_size, max_chunks, providers=None):
    anchor = checkpoint(db)
    providers = providers or (PROVIDERS if "from_block" in window else DATE_PROVIDERS)
    tip = finalized_header(providers)
    if anchor is not None:
        require(anchor["number"] <= tip["number"] and agreed_header(anchor["number"], providers) == anchor,
                "checkpoint is ahead of or differs from the agreed finalized chain")
    if "from_block" in window:
        start, stop = window["from_block"], window["through_block"] + 1
    else:
        after, before = window["from_timestamp"], window["before_timestamp"]
        if tip["timestamp"] < after:
            return {"state": "waiting_for_start", "finalized": tip, "committed_chunks": 0}
        start = anchor["number"] + 1 if anchor else first_at_or_after(after, 0, tip["number"], providers)["header"]["number"]
        stop = None
        if tip["timestamp"] >= before:
            boundary = first_at_or_after(before, start, tip["number"], providers)
            record_date_stop(db, boundary)
            stop = boundary["header"]["number"]

    next_block = anchor["number"] + 1 if anchor else start
    eligible_last = min(tip["number"], stop - 1) if stop is not None else tip["number"]
    count = 0
    while next_block <= eligible_last and count < max_chunks:
        previous = anchor
        if previous is None and next_block > 0:
            previous = agreed_header(next_block - 1, providers)
        last = min(eligible_last, next_block + chunk_size - 1)
        chunk = collect(next_block, last, previous, providers)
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


def checked_transactions(chunk, seen):
    for transaction in chunk["transactions"]:
        receipt = transaction["receipt"]
        require(receipt["hash"] not in seen, "duplicate transaction")
        seen.add(receipt["hash"])
        require(receipt["status"] == 1 and chunk["first"]["number"] <= receipt["block"] <= chunk["last"]["number"],
                "receipt outside chunk")
        events = [e for log in receipt["logs"] if (e := supply_event(log))]
        require(events and len({e["log_index"] for e in events}) == len(events), "duplicate or missing supply event")
        classify_burns(receipt, events)
        require(events == transaction["events"], "stored classification differs from receipt")
        yield transaction


def report(db, summary=False):
    with db:
        db.execute("BEGIN")
        window = read_window(db)
        stop = read_date_stop(db)
        stream = (json.loads(row[0]) for row in db.execute("SELECT evidence FROM chunks ORDER BY first"))
        return summarize_chunks(window, stream, stop, summary)


def summarize_chunks(window, stream, date_stop, summary):
    chunks, seen = [], set()
    counts = {fund: dict(mints=0, burns=0, matched_burns=0, unmatched_burns=0, zero_to_zero=0, burn_buckets={})
              for fund in FUNDS.values()}
    blocks = 0
    previous = None
    for chunk in stream:
        if not chunks:
            previous = chunk["previous"]
        if summary and len(chunks)==2:
            chunks.pop()
        chunks.append(chunk)
        first = chunk["first"]
        last = chunk["last"]
        linked = first["number"] == 0 if previous is None else (
            first["number"] == previous["number"] + 1 and first["parent_hash"] == previous["hash"]
        )
        require(chunk["previous"] == previous and linked
                and first["number"] <= last["number"] and first["timestamp"] <= last["timestamp"],
                "discontinuous stored coverage")
        previous = last
        blocks += last["number"] - first["number"] + 1
        for transaction in checked_transactions(chunk, seen):
            for event in transaction["events"]:
                counter = counts[event["fund"]]
                if event["kind"] == "burn":
                    counter["burns"] += 1
                    counter["matched_burns" if "payout" in event else "unmatched_burns"] += 1
                    bucket = event["burn_bucket"]
                    counter["burn_buckets"][bucket] = counter["burn_buckets"].get(bucket, 0) + 1
                else:
                    counter["mints" if event["kind"] == "mint" else "zero_to_zero"] += 1
    return {"window": window, "coverage": coverage(window, chunks, date_stop), "blocks_scanned": blocks,
            "funds": counts, "integrity": "replayed", "transactions": len(seen), "chunks": [] if summary else chunks}


def coverage(window, chunks, date_stop):
    first = chunks[0]["first"] if chunks else None
    last = chunks[-1]["last"] if chunks else None
    if "from_block" in window:
        stop = window["through_block"] + 1
        if first:
            require(first["number"] == window["from_block"] and last["number"] < stop,
                    "stored coverage outside block window")
        complete = bool(last and last["number"] + 1 == stop)
    else:
        after, before = window["from_timestamp"], window["before_timestamp"]
        stop, complete = None, False
        if first:
            parent = chunks[0]["previous"]
            require(after <= first["timestamp"] <= last["timestamp"] < before
                    and (parent is None or parent["timestamp"] < after), "stored coverage outside date window")
        if date_stop is not None:
            boundary, parent = date_stop["header"], date_stop["previous"]
            stop = boundary["number"]
            valid_parent = stop == 0 if parent is None else (
                parent["timestamp"] < before and stop == parent["number"] + 1
                and boundary["parent_hash"] == parent["hash"]
            )
            require(boundary["timestamp"] >= before and valid_parent, "invalid stored date boundary")
            if last:
                require(last["number"] < stop, "stored coverage overlaps exclusive date boundary")
                complete = last["number"] + 1 == stop
                require(not complete or last == parent, "stored coverage and date boundary disagree")
            else:
                complete = parent is None or parent["timestamp"] < after
    return {"complete": complete, "first": first, "last": last, "stop_block_exclusive": stop,
            "date_stop": date_stop}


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
    reporting = commands.add_parser("report", help="export stored coverage and receipt evidence without RPC")
    reporting.add_argument("--summary",action="store_true")
    reporting.add_argument(
        "--db", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "report":
            with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                result = report(db,args.summary)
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
