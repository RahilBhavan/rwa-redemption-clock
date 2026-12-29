"""Check the later-sample extension against independent Ethereum endpoints. Never changes pins."""

import json
import time

from scripts import verify_redemption_study as s
from scripts.route_audit import PIN, extension_plan


def price_at(burn):
    tag = hex(burn["block"])
    reads = []
    for url in s.ARCHIVE_PROVIDERS:
        h = s.rpc(url, "eth_getBlockByNumber", tag, False)
        s.require(h["hash"] == burn["block_hash"], "fork")
        price, scale = [
            s.rpc(url, "eth_call", {"to": s.REDEMPTION_IDLE, "data": selector}, tag)
            for selector in ("0x3aeef3d3", "0x8e7dc4c0")
        ]
        header = dict(number=burn["block"], timestamp=int(h["timestamp"], 16), hash=h["hash"])
        reads.append(dict(header=header, price=price, scale=scale))
    s.require(reads[0] == reads[1], "archive disagreement")
    s.gross(burn, {str(burn["block"]): reads[0]})
    return reads[0]


def main():
    bundle = s.read_pin()
    _, regular, targets, _ = s.context(bundle["burns"])
    extension = json.loads(PIN.read_text())
    base = bundle["search"]["nav"]
    s.require_archive_mainnet()
    burns = {str(x["block"]): x for x in regular["burns"] if str(x["block"]) not in base}
    s.require(burns.keys() == extension["nav"].keys(), "NAV coverage")
    for key, burn in burns.items():
        time.sleep(2.2)
        s.require(price_at(burn) == extension["nav"][key], "price drift at " + key)
    spans, prices = extension_plan(targets, base)
    s.require(s.compact_scan(spans, prices, s.DECOY_PERCENT) == extension["chunks"], "transfer drift")
    print("Matched all extension prices, USDC digests, candidates and placebo counts.")


if __name__ == "__main__":
    main()
