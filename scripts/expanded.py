"""Additional receipt evidence. Never silently relabel the strict v2 classifier."""

from scripts import kill_test as k


def candidates(receipt):
    logs = receipt["logs"]
    indices = [z["index"] for z in logs]
    k.require(receipt["status"] == 1 and indices == sorted(set(indices)), "receipt status or order")
    ustb = [
        i
        for i, z in enumerate(logs)
        if z["address"] == k.REDEMPTION_IDLE and z["topics"][:1] == [k.SUPERSTATE_REDEEM]
    ]
    ondo = [z for z in logs if z["address"] == k.ONDO_MANAGER and z["topics"][:1] == [k.ONDO_REDEMPTION]]
    k.require(not (ustb and ondo), "mixed issuers")
    if len(ustb) > 1:
        k.require(receipt["to"] not in (k.REDEMPTION_IDLE, k.ONDO_MANAGER), "direct batch")
        matches = []
        start = 0
        for end in ustb:
            matches.append(k.classify({**receipt, "logs": logs[start : end + 1]}))
            start = end + 1
        used = {m[field] for m in matches for field in ("ingress_log", "payout_log", "burn_log")}
        manager = k.REDEMPTION_IDLE
        asset = k.USTB
        k.require(
            not any(
                z["address"] == asset
                and z["topics"][:1] == [k.OFFCHAIN_REDEEM]
                and k.indexed(manager) in z["topics"][1:3]
                for z in logs[start:]
            ),
            "trailing marker",
        )
    elif len(ondo) == 1 and receipt["to"] != k.ONDO_MANAGER:
        event = ondo[0]
        manager, asset = k.ONDO_MANAGER, k.OUSG
        k.require(len(event["topics"]) == 3, "event topics")
        owner = k.address(event["topics"][1][2:])
        amount, token, paid, _, _ = k.words(event["data"][2:], 5)
        k.require(
            k.address(token) == k.USDC
            and min(int(amount, 16), int(paid, 16)) > 0
            and owner not in (k.ZERO, manager),
            "invalid routed payout",
        )
        legs = [
            k.transfer(logs, *spec)["index"]
            for spec in (
                (asset, owner, manager, amount),
                (asset, manager, k.ZERO, amount),
                (k.USDC, manager, owner, paid),
            )
        ]
        k.require(legs == sorted(legs) and legs[-1] < event["index"], "routed order")
        used = set(legs)
        matches = [
            dict(
                fund="OUSG",
                route="routed",
                redeemer=owner,
                recipient=owner,
                shares_raw=int(amount, 16),
                usdc_raw=int(paid, 16),
                ingress_log=legs[0],
                burn_log=legs[1],
                payout_log=legs[2],
                event_log=event["index"],
            )
        ]
    else:
        return []
    related = {
        z["index"]
        for z in logs
        if z["topics"][:1] == [k.TRANSFER]
        and (
            (z["address"] == asset and k.indexed(manager) in z["topics"][1:3])
            or (z["address"] == k.USDC and z["topics"][1:2] == [k.indexed(manager)])
        )
    }
    k.require(related == used and len(used) == 3 * len(matches), "extra or reused legs")
    return matches
