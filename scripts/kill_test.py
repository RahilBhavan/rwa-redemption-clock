"""Verify the pinned Ethereum OUSG and USTB instant USDC redemption cases."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit
import re
import subprocess


EVIDENCE = Path(__file__).resolve().parents[1] / "evidence" / "kill-test.json"
PUBLICNODE = "https://ethereum-rpc.publicnode.com"
DRPC = "https://eth.drpc.org"
BLOCKSCOUT = "https://eth.blockscout.com/api/v2/smart-contracts/"
IMPLEMENTATION_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"

ZERO = "0x" + "0" * 40
USDC = "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"
OUSG = "0x1b19c19393e2d034d8ff31ff34c81252fcbbee92"
USTB = "0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e"
ONDO_MANAGER = "0x93358db73b6cd4b98d89c8f5f230e81a95c2643a"
REDEMPTION_IDLE = "0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
ONDO_REDEMPTION = "0x7023b7bcd020761014c9e1590603f4effceabc102cf0b8023c3f2b14db9ffb6e"
SUPERSTATE_REDEEM = "0x5672b8cf9019e04abf8b13cb4c77d156d0cc231cc52c14f65f00892482beb87a"
OFFCHAIN_REDEEM = "0x5380355699fac5266e4d95cf6985cf6a48abe03aa33d07723bdd0338a367af25"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def words(data, count):
    require(re.fullmatch(r"[0-9a-f]{" + str(64 * count) + "}", data), "invalid ABI data")
    return [data[i:i + 64] for i in range(0, len(data), 64)]


def address(word):
    require(re.fullmatch(r"0{24}[0-9a-f]{40}", word), "invalid ABI address")
    return "0x" + word[24:]


def unique_log(logs, emitter, topics, data=None):
    matches = [
        log for log in logs
        if log["address"] == emitter and log["topics"] == topics
        and (data is None or log["data"] == data)
    ]
    require(len(matches) == 1, f"expected one {topics[0][:10]} log from {emitter}, got {len(matches)}")
    return matches[0]


def indexed(account):
    return "0x" + account[2:].zfill(64)


def transfer(logs, token, sender, recipient, amount):
    return unique_log(logs, token, [TRANSFER, indexed(sender), indexed(recipient)], "0x" + amount)


def classify(receipt):
    """Return one exact manager payout and burn, or raise ValueError."""
    require(receipt["status"] == 1, "transaction failed")
    route, sender, calldata = receipt["to"], receipt["from"], receipt["input"]
    logs = receipt["logs"]
    indices = [log["index"] for log in logs]
    require(indices == sorted(set(indices)), "invalid receipt log order")

    ondo = route == ONDO_MANAGER
    direct = ondo or route == REDEMPTION_IDLE
    manager = ONDO_MANAGER if ondo else REDEMPTION_IDLE
    token = OUSG if ondo else USTB
    topic = ONDO_REDEMPTION if ondo else SUPERSTATE_REDEEM
    events = [log for log in logs if log["address"] == manager and log["topics"][:1] == [topic]]
    if not direct:
        require(events, "no authenticated instant redemption event")
    require(len(events) == 1, f"expected one instant redemption event, got {len(events)}")
    event = events[0]
    require(len(event["topics"]) == 3, "invalid redemption event topics")
    redeemer = address(event["topics"][1][2:])
    require(redeemer not in (ZERO, manager) and (not direct or redeemer == sender), "event redeemer mismatch")

    if ondo:
        require(calldata.startswith("0xd8780161"), "outside direct OUSG redeem selector")
        amount, requested_token, minimum = words(calldata[10:], 3)
        event_amount, receiving_token, payout, _, _ = words(event["data"][2:], 5)
        require(address(requested_token) == address(receiving_token) == USDC, "payout asset is outside USDC scope")
        require(int(payout, 16) >= int(minimum, 16), "payout below calldata minimum")
        recipient = sender
    else:
        event_amount, payout, gross = words(event["data"][2:], 3)
        amount = event_amount
        recipient = address(event["topics"][2][2:])
        if direct:
            selector = calldata[:10]
            require(selector in ("0xdb006a75", "0x1e9a6950"), "outside direct USTB redeem selectors")
            args = words(calldata[10:], 1 if selector == "0xdb006a75" else 2)
            amount = args[-1]
            require(recipient == (sender if len(args) == 1 else address(args[0])), "event recipient mismatch")
        require(int(payout, 16) <= int(gross, 16), "net payout greater than gross")

    require(amount == event_amount and int(amount, 16) > 0, "share amount mismatch or zero")
    require(int(payout, 16) > 0 and recipient not in (ZERO, manager), "invalid payout")
    ingress = transfer(logs, token, redeemer, manager, amount)["index"]
    burn = transfer(logs, token, manager, ZERO, amount)["index"]
    payment = transfer(logs, USDC, manager, recipient, payout)["index"]
    order = [ingress, burn, payment]
    if not ondo:
        manager_topic = indexed(manager)
        offchain = unique_log(logs, USTB, [OFFCHAIN_REDEEM, manager_topic, manager_topic], "0x" + amount)["index"]
        order = [ingress, payment, burn, offchain]
        related = [
            log["index"] for log in logs
            if (log["address"] == USTB and log["topics"][:1] == [TRANSFER]
                and manager_topic in log["topics"][1:3])
            or (log["address"] == USTB and log["topics"][:1] == [OFFCHAIN_REDEEM]
                and manager_topic in log["topics"][1:3])
            or (log["address"] == USDC and log["topics"][:2] == [TRANSFER, manager_topic])
        ]
        require(set(related) == set(order), "ambiguous USTB manager legs")
    require(order == sorted(order) and order[-1] < event["index"], "route log sequence mismatch")
    return {
        "fund": "OUSG" if ondo else "USTB",
        "route": "direct" if direct else "routed",
        "redeemer": redeemer,
        "recipient": recipient,
        "shares_raw": int(amount, 16),
        "usdc_raw": int(payout, 16),
        "ingress_log": ingress,
        "burn_log": burn,
        "payout_log": payment,
        "event_log": event["index"],
        "same_transaction": True,
    }


def endpoint_label(url):
    parsed = urlsplit(url)
    # The study's own endpoints are public. For other URLs omit paths and credentials.
    if url in (PUBLICNODE, DRPC) or re.fullmatch(re.escape(BLOCKSCOUT) + r"0x[0-9a-f]{40}", url):
        return url
    return f"{parsed.scheme}://{parsed.hostname}"


class RetryableRead(ValueError):
    """A public read timed out or was rate-limited."""


def fetch_json(url, body=None):
    method = body["method"] if body is not None else "GET"
    label = f"{endpoint_label(url)} {method}"
    cmd = ["curl", "-q", "-sS", "--compressed", "--max-time", "20", "-w", "\n%{http_code}", url]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
    payload = None if body is None else json.dumps(body, separators=(",", ":"))
    for attempt in range(2):
        try:
            response = subprocess.run(cmd, input=payload, capture_output=True, text=True)
        except OSError:
            raise ValueError(f"{label}: could not run curl") from None
        if response.returncode == 28:
            raise RetryableRead(f"{label}: curl exit 28")
        if response.returncode:
            raise ValueError(f"{label}: curl exit {response.returncode}")
        content, _, status = response.stdout.rpartition("\n")
        status = status if len(status) == 3 and status.isascii() and status.isdigit() else "unknown"
        if status.startswith("5") and attempt == 0:
            continue
        if status in ("408", "429"):
            raise RetryableRead(f"{label}: HTTP {status}")
        require(status.startswith("2"), f"{label}: HTTP {status}")
        try:
            return json.loads(content)
        except ValueError:
            raise ValueError(f"{label}: invalid JSON") from None


class LogRangeLimit(ValueError):
    """The provider explicitly reports that a log query exceeded its result cap."""


def rpc(url, method, *params):
    response = fetch_json(url, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    label = f"{endpoint_label(url)} {method}"
    require(isinstance(response, dict), f"{label}: no RPC result")
    error = response.get("error")
    if method == "eth_getLogs" and isinstance(error, dict) and (
        any(isinstance(error.get(field), str) and error[field].startswith("Query returned more than ")
            for field in ("data", "message"))
        or (url == DRPC and error.get("code") == -32602 and isinstance(error.get("message"), str)
            and re.fullmatch(r"query exceeds max results \d+, retry with the range \d+-\d+", error["message"]))
    ):
        raise LogRangeLimit(f"{label}: log result cap exceeded")
    require(response.get("result") is not None, f"{label}: no RPC result")
    return response["result"]


def project_receipt(r, tx, block):
    """Keep the complete ordered log payload and the transaction and block pins."""
    hash_ = r["transactionHash"]
    require(hash_ == tx["hash"], "transaction hash mismatch")
    require(r["blockHash"] == tx["blockHash"] == block["hash"], "block hash mismatch")
    require(r["blockNumber"] == tx["blockNumber"] == block["number"], "block number mismatch")
    require(r["from"] == tx["from"] and r["to"] == tx["to"], "transaction parties mismatch")
    require(r["transactionIndex"] == tx["transactionIndex"], "transaction index mismatch")
    logs = []
    for log in r["logs"]:
        require(not log["removed"] and log["transactionHash"] == hash_
                and log["blockHash"] == block["hash"] and log["blockNumber"] == block["number"]
                and log["transactionIndex"] == r["transactionIndex"], "log provenance mismatch")
        logs.append({
            "index": int(log["logIndex"], 16),
            "address": log["address"],
            "topics": log["topics"],
            "data": log["data"],
        })
    return {
        "hash": hash_, "block": int(block["number"], 16), "block_hash": block["hash"],
        "timestamp": int(block["timestamp"], 16), "status": int(r["status"], 16),
        "transaction_index": int(r["transactionIndex"], 16),
        "from": r["from"], "to": r["to"], "input": tx["input"], "logs": logs,
    }


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_runtime(contract, tag):
    deployed = contract["deployed"]
    if "proxy" in contract:
        slot = rpc(DRPC, "eth_getStorageAt", contract["proxy"], IMPLEMENTATION_SLOT, tag)
        require(address(slot[2:]) == deployed, f"implementation mismatch for {contract['proxy']}")
    code = rpc(DRPC, "eth_getCode", deployed, tag)
    require(digest(bytes.fromhex(code[2:])) == contract["bytecode_sha256"], f"code changed for {deployed}")
    return code


def verify_live(case):
    # dRPC: PublicNode drops receipts after about a week.
    pin = case["receipt"]
    hash_ = pin["hash"]
    require(rpc(DRPC, "eth_chainId") == "0x1", "expected Ethereum mainnet")
    r = rpc(DRPC, "eth_getTransactionReceipt", hash_)
    tx = rpc(DRPC, "eth_getTransactionByHash", hash_)
    block = rpc(DRPC, "eth_getBlockByNumber", hex(pin["block"]), False)
    require(project_receipt(r, tx, block) == pin, "receipt differs from pinned evidence")
    print(f"  dRPC receipt, transaction and block {pin['block']} match")

    checks = case.get("contract_checks")
    if checks is None:
        return
    require(rpc(DRPC, "eth_chainId") == "0x1", "expected Ethereum mainnet")
    tag = hex(pin["block"])
    archive_block = rpc(DRPC, "eth_getBlockByNumber", tag, False)
    require(archive_block["hash"] == pin["block_hash"], "archive endpoint block hash mismatch")
    for contract in checks["code"]:
        deployed = contract["deployed"]
        code = verify_runtime(contract, tag)
        source = fetch_json(BLOCKSCOUT + deployed)
        require(source["is_verified"] and source["deployed_bytecode"].lower() == code,
                "explorer bytecode mismatch")
        parts = {source["file_path"]: source["source_code"]}
        parts.update({item["file_path"]: item["source_code"] for item in source["additional_sources"]})
        for path, sha256 in contract["source_sha256"].items():
            require(digest(parts[path].encode()) == sha256, f"source mismatch for {path}")
        print(f"  dRPC historical bytecode and Blockscout source match at {deployed}")
    for token, expected in checks["decimals"].items():
        result = rpc(DRPC, "eth_call", {"to": token, "data": "0x313ce567"}, tag)
        require(int(result, 16) == expected, f"decimal mismatch for {token}")
        print(f"  dRPC decimals {expected} at {token}")

    if "discovery" in checks:
        window = checks["discovery"]
        found = rpc(DRPC, "eth_getLogs", {
            "address": pin["to"], "topics": [window["topic"]],
            "fromBlock": hex(window["first"]), "toBlock": hex(window["last"]),
        })
        require([log["transactionHash"] for log in found] == [hash_], "bounded event lookup differs")
        print(f"  dRPC blocks {window['first']}–{window['last']} contain one route event")


def verify_case(name, case, live):
    if live:
        verify_live(case)
    receipt = case["receipt"]
    timestamp = datetime.fromtimestamp(receipt["timestamp"], timezone.utc).isoformat()
    try:
        result = classify(receipt)
    except ValueError as error:
        expected = case.get("rejected")
        require(str(error) == expected, f"{name}: {error}")
        print(f"{name}: excluded ({error}), block {receipt['block']}, {timestamp}")
        return None
    require(result == case.get("expected"), f"{name}: match differs from expectation")
    decimals = case["contract_checks"]["decimals"]
    shares = Decimal(result["shares_raw"]).scaleb(-decimals[OUSG if result["fund"] == "OUSG" else USTB])
    usdc = Decimal(result["usdc_raw"]).scaleb(-decimals[USDC])
    role = "manager recipient only" if result["route"] == "routed" else "direct recipient"
    print(f"{name}: {shares:f} {result['fund']} burned, {usdc:f} USDC to {result['recipient']} ({role}), "
          f"block {receipt['block']}, {timestamp}, same transaction "
          f"(burn log {result['burn_log']}, payout log {result['payout_log']})")
    return result["fund"]


def main():
    cases = json.loads(EVIDENCE.read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="re-read pinned public chain evidence and bytecode")
    parser.add_argument("--case", choices=cases, help="verify just one case")
    args = parser.parse_args()
    names = [args.case] if args.case else cases
    try:
        funds = {verify_case(name, cases[name], args.live) for name in names} - {None}
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Verification failed: {error}\n")
    if not args.case:
        require(funds == {"OUSG", "USTB"}, "distinct fund gate failed")
        print("Kill test passed: 2 distinct funds.")


if __name__ == "__main__":
    main()
