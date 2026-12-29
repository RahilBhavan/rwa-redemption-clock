"""Two bounded examples, independent of the USTB and OUSG denominators."""

import json
from pathlib import Path
from scripts import verify_redemption_study as s

CASES = {
    "USYC": (
        "0x136471a34f6ef19fe571effc1ca711fdb8e49f2b",
        "0xee35f963bfc71b51ec95147f26c030d674ea30e6",
        "0x80d2194272991e885e7dd4eaef3d792688115415f4af645f97d9bcd5510a996b",
    ),
    "USDY": (
        "0x96f6ef951840721adbf46ac996b59e0235cb985c",
        "0xa42613c243b67bf6194ac327795b926b4b491f15",
        "0xf9bba6e149f83225a6779dcb1f701be1fe38b49eee2356f1e95c9da99df226a3",
    ),
}


def fetch(url):
    s.require(s.rpc(url, "eth_chainId") == "0x1", "chain id")
    results = {}
    for name, (token, manager, tx) in CASES.items():
        receipt = s.rpc(url, "eth_getTransactionReceipt", tx)
        block = s.rpc(url, "eth_getBlockByNumber", receipt["blockNumber"], False)
        r = s.project_receipt(receipt, s.rpc(url, "eth_getTransactionByHash", tx), block)
        s.require(tx == r["hash"] and block["hash"] == receipt["blockHash"], "transaction or block mismatch")
        results[name] = r
    return results


def collect():
    a, b = [fetch(url) for url in (s.DRPC, s.BLOCKPI)]
    s.require(a == b, "comparator provider mismatch")
    return a


from scripts import kill_test as k
from decimal import Decimal

WITHDRAW = "0xfbde797d201c681b91056529119e0b02407c7bb96a4a2c75c01fc9667232c8db"
PIN = Path(__file__).resolve().parents[1] / "evidence/comparators.json"


def verify(data):
    k.require(data.keys() == CASES.keys(), "missing comparator")
    result = {}
    for name, (token, manager, tx) in CASES.items():
        r = data[name]
        logs = r["logs"]
        ids = [z["index"] for z in logs]
        k.require(
            r["hash"] == tx
            and r["status"] == 1
            and 26524359 <= r["block"] <= 26529358
            and ids == sorted(set(ids)),
            "invalid case",
        )
        topic = WITHDRAW if name == "USYC" else k.ONDO_REDEMPTION
        markers = [z for z in logs if z["address"] == manager and z["topics"][:1] == [topic]]
        k.require(len(markers) == 1, "nonunique marker")
        event = markers[0]
        if name == "USYC":
            k.require(r["to"] == manager and r["input"].startswith("0xba087652"), "direct Teller redeem")
            shares, receiver, owner = k.words(r["input"][10:], 3)
            paid, amount = k.words(event["data"][2:], 2)
            recipient = k.address(receiver)
            source = k.address(owner)
            k.require(
                shares == amount
                and event["topics"] == [topic, k.indexed(r["from"]), "0x" + receiver, "0x" + owner],
                "Teller fields",
            )
            order = []
        else:
            k.require(len(event["topics"]) == 3, "manager fields")
            recipient = k.address(event["topics"][1][2:])
            amount, asset, paid, _, _ = k.words(event["data"][2:], 5)
            k.require(
                k.address(asset) == k.USDC and r["to"] == recipient and recipient != manager, "routed payout"
            )
            source = manager
            order = [k.transfer(logs, token, recipient, manager, amount)["index"]]
        k.require(
            min(int(amount, 16), int(paid, 16)) > 0 and k.ZERO not in (source, recipient),
            "invalid amounts or participants",
        )
        burn = k.transfer(logs, token, source, k.ZERO, amount)
        payments = [
            z
            for z in logs
            if z["address"] == k.USDC
            and z["topics"][:1] == [k.TRANSFER]
            and z["topics"][2:] == [k.indexed(recipient)]
        ]
        k.require(len(payments) == 1 and payments[0]["data"] == "0x" + paid, "USDC leg")
        pay = payments[0]
        sender = k.address(pay["topics"][1][2:])
        k.require(sender not in (recipient, k.ZERO) and (name == "USYC" or sender == manager), "sender")
        order.extend([burn["index"], pay["index"], event["index"]])
        k.require(order == sorted(set(order)), "leg order")
        result[name] = dict(tx=tx, block=r["block"], logs=order, usdc=str(Decimal(int(paid, 16)).scaleb(-6)))
    return result


if __name__ == "__main__":
    data = collect()
    k.require(s.canonical(data) == PIN.read_bytes(), "live receipt drift")
    print(json.dumps(verify(data), indent=2))
