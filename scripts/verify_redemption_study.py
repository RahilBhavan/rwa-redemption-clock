"""Reproduce the shared Ethereum burn denominator and cross-wallet USDC search."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import gzip
import json
from statistics import median
from time import sleep

from scripts.kill_test import (
    BLOCKSCOUT, DRPC, EVIDENCE, IMPLEMENTATION_SLOT, ONDO_MANAGER, OUSG, PUBLICNODE, REDEMPTION_IDLE, TRANSFER,
    USDC, USTB, ZERO, LogRangeLimit, RetryableRead, address, digest, fetch_json, indexed, project_receipt, require, rpc,
    words,
)
from scripts.redemption_logger import BLOCKPI, PROVIDERS, agreed_header, checked_hex, finalized_header, first_at_or_after, header
from scripts.verify_ustb_delayed import NAV_SCALE, merged, parse_nav, transfer_chunk, validate_candidate
from scripts.verify_ustb_range import WINDOWS, agreed_burn_logs, read_receipts, pin, summarize, totals


BURN_PIN = EVIDENCE.with_name("study-burns.json.gz")
PIN = EVIDENCE.with_name("ustb-cross-wallet.json")
WEEK = (26450000, 26503983)
REGULAR = WEEK  # every standalone offchainRedeem in the shared census, not a reviewer-chosen start
MIDAS = "0x569d7dccbf6923350521ecbc28a555a500c4f0ec"
FRAX = "0x19d7df1387e7722fccce2aab4b7ffc72e6592934"
MTBILL = "0xdd629e5241cbc5919847783e6c96b2de4754e438"
FRXUSD = "0xcacd6fd266af91b8aed52accc382b4e165586e29"
MIDAS_BLOCK = 26491715
VAULT_HORIZON_SECONDS = 7 * 86400
WITHDRAW = "0x9ca7c1e047552a8048d924a5a8d3c150eb861086a72a9100e5f19d1176c1b746"
LOG_PROVIDERS = PROVIDERS
NODIES = "https://eth-pokt.nodies.app"
ARCHIVE_PROVIDERS = (DRPC, NODIES)
NODIES_BLOCKS = 50  # largest log range its public endpoint accepts
SECOND_LOG_SOURCE = BLOCKPI  # checks every dRPC transfer read; --archive-logs selects Nodies
BAND = 20_000  # ±0.02 USDC
BEFORE = 50   # ordering control: in-band transfers up to this many blocks before a burn
AFTER = 300   # credit search window in blocks after a burn (about 1 hour); a parameter, pinned with the evidence
DECOY_PERCENT = (-5, -2, 2, 5)  # placebo prices: gross shifted by these percents, to measure chance in-band hits


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def in_band(amount, gross_numerator):
    # Compare at full oracle precision, before rounding to USDC units.
    return abs(amount * NAV_SCALE - gross_numerator) <= BAND * NAV_SCALE


def window(burns, token, first, last):
    logs = [log for log in burns["logs"]
            if log["address"] == token and first <= int(log["blockNumber"], 16) <= last]
    receipts = {log["transactionHash"]: burns["receipts"][log["transactionHash"]] for log in logs}
    return summarize(logs, receipts, first, last, token)


def read_burns():
    first, last = WEEK
    require(finalized_header(LOG_PROVIDERS)["number"] >= last, "study end has not finalized")
    logs = agreed_burn_logs(first, last, (USTB, OUSG), 5000, LOG_PROVIDERS)
    receipts = {tx: burn_receipt(receipt) for tx, receipt in read_receipts(logs).items()}
    return {"logs": logs, "receipts": receipts,
            "boundaries": [agreed_header(number, LOG_PROVIDERS) for number in WEEK]}


def burn_receipt(receipt):
    """Keep the provenance and log payloads used by the study's burn and route checks."""
    indices = [log["index"] for log in receipt["logs"]]
    require(indices == sorted(set(indices)), "invalid receipt log order")
    logs = [log for log in receipt["logs"]
            if log["address"] in (USTB, OUSG, REDEMPTION_IDLE, ONDO_MANAGER, USDC)
            or (log["address"] == MIDAS and log["topics"][:1] == [WITHDRAW])
            or (log["address"] in (MTBILL, FRXUSD) and log["topics"][:1] == [TRANSFER])]
    calldata = receipt["input"] if receipt["to"] in (USTB, MIDAS, ONDO_MANAGER, REDEMPTION_IDLE) else None
    return {**receipt, "input": calldata, "logs": logs}


RECEIPT_PROVIDERS = (PUBLICNODE, *ARCHIVE_PROVIDERS)  # PublicNode drops receipts after about a week


def read_credit_receipt(txid, block):
    """Read one receipt from the first provider that still serves it, in a fixed order."""
    for url in RECEIPT_PROVIDERS:
        try:
            return project_receipt(rpc(url, "eth_getTransactionReceipt", txid),
                                   rpc(url, "eth_getTransactionByHash", txid),
                                   rpc(url, "eth_getBlockByNumber", block, False))
        except ValueError as error:
            if "no RPC result" not in str(error):
                raise
    raise ValueError(f"no provider serves receipt {txid}")


def credit_receipts(hits):
    keys = {hit["tx"]: hex(hit["block"]) for hit in hits}
    for url in RECEIPT_PROVIDERS:
        require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum mainnet")
    with ThreadPoolExecutor(max_workers=3) as pool:
        receipts = dict(pool.map(lambda item: (item[0], read_credit_receipt(*item)), keys.items()))
    for receipt in receipts.values():
        receipt["logs"] = [log for log in receipt["logs"] if log["address"] == USDC
                           and log["topics"][:1] == [TRANSFER]]
        if receipt["to"] != USDC or not receipt["input"].startswith("0xa9059cbb") or len(receipt["input"]) != 138:
            receipt["input"] = None
    return receipts


def withdrawal(row, receipt):
    require(row["from"] == MIDAS and receipt["to"] == MIDAS
            and row["burn_bucket"] == "offchain_redeem_or_book_entry"
            and receipt["input"].startswith("0x3ccdbb28"), "unexpected Midas withdrawal")
    token, amount, destination = words(receipt["input"][10:], 3)
    require(address(token) == address(destination) == USTB and int(amount, 16) == row["shares_raw"],
            "withdrawal calldata differs from burn")
    expected = {
        "index": row["log_index"] + 2, "address": MIDAS,
        "topics": [WITHDRAW, indexed(receipt["from"]), indexed(USTB), indexed(USTB)], "data": "0x" + amount,
    }
    require(expected in receipt["logs"], "WithdrawToken event missing")
    require(not any(log["address"] == USDC for log in receipt["logs"]), "unexpected USDC log in withdrawal")
    return {"caller": receipt["from"], "vault": MIDAS, "token": USTB, "destination": USTB,
            "shares_raw": row["shares_raw"], "tx": row["hash"], "withdraw_log": expected["index"]}


def context(burns):
    require(all(log["address"] in (USTB, OUSG) for log in burns["logs"]), "unexpected token in burn census")
    require([header["number"] for header in burns["boundaries"]] == list(WEEK), "wrong week boundaries")
    for name, bounds in WINDOWS.items():
        require(window(burns, USTB, *bounds) == pin(name), f"shared census differs from {name} USTB pin")
    week = {token: window(burns, token, *WEEK) for token in (USTB, OUSG)}
    regular = window(burns, USTB, *REGULAR)
    by_tx = burns["receipts"]
    targets = [row for row in regular["burns"] if row["burn_bucket"] == "standalone_offchain_redeem"]
    require(targets, "no regular-route targets")
    vault, = (row for row in regular["burns"] if row["block"] == MIDAS_BLOCK and row["from"] == MIDAS)
    withdrawal(vault, by_tx[vault["hash"]])
    return week, regular, targets, vault


def nav_reads(targets, receipts):
    result = {}
    require_archive_mainnet()
    for burn in targets:
        tag = hex(burn["block"])
        header = agreed_header(burn["block"], LOG_PROVIDERS)
        receipt = receipts[burn["hash"]]
        require(header["hash"] == burn["block_hash"] and header["timestamp"] == receipt["timestamp"],
                "burn receipt differs from agreed header")
        reads = []
        for url in ARCHIVE_PROVIDERS:
            block = rpc(url, "eth_getBlockByNumber", tag, False)
            require(block["hash"] == header["hash"], "archive provider serves a different block")
            args = {"to": REDEMPTION_IDLE}
            price = rpc(url, "eth_call", {**args, "data": "0x3aeef3d3"}, tag)
            scale = rpc(url, "eth_call", {**args, "data": "0x8e7dc4c0"}, tag)
            reads.append((price, scale))
        require(reads[0] == reads[1], "archive providers disagree on NAV")
        price, scale = reads[0]
        require(int(checked_hex(scale, 32), 16) == NAV_SCALE, "unexpected NAV precision")
        parse_nav(price, header["timestamp"])
        result[str(burn["block"])] = {"header": header, "price": price, "scale": scale}
    return result


def require_archive_mainnet():
    for url in ARCHIVE_PROVIDERS:
        require(rpc(url, "eth_chainId") == "0x1", f"{url}: expected Ethereum archive mainnet")


def gross(burn, nav):
    row = nav[str(burn["block"])]
    require(row["header"]["hash"] == burn["block_hash"] and row["header"]["number"] == burn["block"]
            and int(checked_hex(row["scale"], 32), 16) == NAV_SCALE, "invalid NAV pin")
    _, price = parse_nav(row["price"], row["header"]["timestamp"])
    return burn["shares_raw"] * price


def agreed_transfers(first, last, recipient=None, sender=None):
    extra = {} if sender is None else {"sender": sender}

    def query(url, low, high):
        try:
            for delay in (5, 15, 45):
                try:
                    return transfer_chunk(url, low, high, recipient, **extra)
                except RetryableRead:
                    sleep(delay)
            return transfer_chunk(url, low, high, recipient, **extra)
        except LogRangeLimit:
            if low == high:
                raise
            middle = (low + high) // 2
            return query(url, low, middle) + query(url, middle + 1, high)

    try:
        left = [log for low, high in chunked([(first, last)], 100) for log in query(DRPC, low, high)]
        size = NODIES_BLOCKS if SECOND_LOG_SOURCE == NODIES else last - first + 1
        right = [log for low, high in chunked([(first, last)], size) for log in query(SECOND_LOG_SOURCE, low, high)]
    except ValueError as error:
        raise ValueError(f"USDC blocks {first}–{last}: {error}") from None
    require(left == right, f"USDC providers disagree in {first}–{last}")
    return left


def decoy_count(logs, windows, percent):
    """Count (window, transfer) pairs in band of the window's gross shifted by percent."""
    return sum(low <= log["block"] <= high and in_band(log["usdc_raw"], amount * (100 + percent) // 100)
               for low, high, amount in windows for log in logs)


def compact_scan(spans, prices, decoys=()):
    """Keep exact-band transfers plus coverage and a digest of every normalized log.

    With decoys, also count in-band transfers for each placebo price (gross shifted by that percent)
    inside each burn's own search window, to measure how often an amount band hits by chance."""
    with ThreadPoolExecutor(max_workers=2) as pool:
        def scan(bounds):
            first, last = bounds
            logs = agreed_transfers(first, last)
            eligible = [(low, high, amount) for low, high, amount in prices if low <= last and high >= first]
            chunk = {
                "first": first, "last": last, "transfers": len(logs),
                "sha256": digest(canonical(logs)),
                "hits": [log for log in logs if any(low <= log["block"] <= high
                                                   and in_band(log["usdc_raw"], amount)
                                                   for low, high, amount in eligible)],
            }
            if decoys:
                chunk["decoy_hits"] = {str(percent): decoy_count(logs, eligible, percent) for percent in decoys}
            return chunk

        return list(pool.map(scan, spans))


def chunked(spans, size):
    for first, last in spans:
        for start in range(first, last + 1, size):
            yield start, min(last, start + size - 1)


def search_windows(targets, before=BEFORE, after=AFTER):
    return [(row["block"] - before, row["block"] + after) for row in targets]


def regular_spans(targets, before=BEFORE, after=AFTER):
    return list(chunked(merged(search_windows(targets, before, after)), 25))


def collect_search(burns, before=BEFORE, after=AFTER):
    _, _, targets, vault = context(burns)
    nav = nav_reads([*targets, vault], burns["receipts"])
    spans = regular_spans(targets, before, after)
    windows = search_windows(targets, before, after)
    search = compact_scan(spans, [(low, high, gross(row, nav)) for (low, high), row in zip(windows, targets)],
                          DECOY_PERCENT)
    hits = [log for chunk in search for log in chunk["hits"]]
    headers = {str(block): agreed_header(block, LOG_PROVIDERS) for block in sorted({log["block"] for log in hits})}
    # Discover the cohort before checking the inferred sender/recipient relationship over the full interval.
    pairs = pair_rows(targets, nav, hits, headers, before, after)
    payees = {row["credit"]["recipient"] for row in pairs if row["credit"] is not None}
    credits = {payee: recipient_credits(payee, *REGULAR) for payee in sorted(payees | {MIDAS})}
    receipts = credit_receipts(hits)
    matched = [pair["credit"] for pair in pairs if pair["credit"] is not None]
    roles = read_minter_roles(matched, headers)
    senders = {credit["sender"] for credit in matched}
    census = {sender: sender_census(sender, *REGULAR, matched[0]["recipient"]) for sender in sorted(senders)}
    return {"window": {"before": before, "after": after}, "nav": nav, "regular_scan": search,
            "headers": headers, "recipient_audits": credits,
            "credit_receipts": receipts, "minter_roles": roles,
            "sender_census": census}


def sender_census(sender, first, last, payee):
    """Summarize every canonical USDC transfer the paired sender made, to show how much else it does."""
    logs = [log for low, high in chunked([(first, last)], 1000) for log in agreed_transfers(low, high, sender=sender)]
    recipients = Counter(log["recipient"] for log in logs)
    amounts = Counter(log["usdc_raw"] for log in logs if log["recipient"] != payee)
    return {
        "sender": sender, "first": first, "last": last, "transfers": len(logs),
        "sha256": digest(canonical(logs)), "distinct_recipients": len(recipients),
        "transfers_to_payee": recipients[payee], "usdc_raw_total": sum(log["usdc_raw"] for log in logs),
        "transfers_to_others_above_1000_usdc": sum(log["usdc_raw"] > 1000 * NAV_SCALE
                                                    for log in logs if log["recipient"] != payee),
        "most_repeated_amount_to_others": [list(item) for item in amounts.most_common(1)],
    }


def recipient_credits(recipient, first, last):
    # Filtered ranges return quickly. Keep them sequential to avoid bursting the public endpoints.
    return [log for low, high in chunked([(first, last)], 1000)
            for log in agreed_transfers(low, high, recipient)]


def pair_rows(targets, nav, hits, headers, back=BEFORE, ahead=AFTER):
    def route(log):
        return log["sender"], log["recipient"]

    def eligible(log, burner):
        return log["recipient"] not in (ZERO, burner, log["sender"]) and log["sender"] != ZERO

    rows = []
    support = Counter()
    for burn in targets:
        block = burn["block"]
        price = gross(burn, nav)
        possible = [log for log in hits if -back <= log["block"] - block <= ahead
                    and in_band(log["usdc_raw"], price)]
        after = [log for log in possible if log["block"] > block]
        before = [log for log in possible if log["block"] <= block]
        support.update({route(log) for log in after if eligible(log, burn["from"])})
        rows.append({"burn_block": block, "burn_log": burn["log_index"], "burn_tx": burn["hash"],
                     "burner": burn["from"], "shares_raw": burn["shares_raw"],
                     "gross_numerator": price, "after_candidates": after, "before_or_same_block": before})
    ranked = support.most_common(2)
    corridor = None
    if ranked and ranked[0][1] >= 2 and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
        corridor = ranked[0][0]

    used = set()
    for row in rows:
        block = row["burn_block"]
        candidates = [log for log in row["after_candidates"] if route(log) == corridor and eligible(log, row["burner"])]
        credit = candidates[0] if len(candidates) == 1 else None
        row.update(credit=credit, seconds=None,
                   blocks=None, amount_only_unique=len(row["after_candidates"]) == 1)
        if credit is None:
            continue
        header = headers[str(credit["block"])]
        require(header["number"] == credit["block"] and header["hash"] == credit["block_hash"],
                "credit differs from agreed header")
        lag = header["timestamp"] - nav[str(block)]["header"]["timestamp"]
        require(lag > 0, "nonpositive credit lag")
        key = credit["tx"], credit["log_index"]
        require(key not in used, "a USDC credit fits more than one burn")
        used.add(key)
        raw_delta = credit["usdc_raw"] * NAV_SCALE - row["gross_numerator"]
        row.update(seconds=lag, blocks=credit["block"] - block,
                   amount_minus_gross_usdc=str(Decimal(raw_delta).scaleb(-12)))
    return rows


def read_minter_roles(credits, headers):
    require_archive_mainnet()
    results = {}
    for number, sender in sorted({(row["block"], row["sender"]) for row in credits}):
        data = "0xaa271e1a" + indexed(sender)[2:]  # isMinter(address)
        tag = hex(number)
        responses = []
        for url in ARCHIVE_PROVIDERS:
            block = rpc(url, "eth_getBlockByNumber", tag, False)
            require(block["hash"] == headers[str(number)]["hash"], "USDC role provider is on a different block")
            responses.append(rpc(url, "eth_call", {"to": USDC, "data": data}, tag))
        require(responses[0] == responses[1], "archive providers disagree on USDC minter role")
        result = int(checked_hex(responses[0], 32), 16)
        require(result in (0, 1), "invalid USDC minter role")
        results[f"{number}:{sender}"] = bool(result)
    return results


def vault_credit_evidence(chunks, last):
    hits = [hit for chunk in chunks for hit in chunk["hits"]]
    headers = {str(number): agreed_header(number, LOG_PROVIDERS) for number in sorted({h["block"] for h in hits})}
    recipients = {hit["recipient"] for hit in hits}
    return {
        "boundary": agreed_header(last, LOG_PROVIDERS), "chunks": chunks, "headers": headers,
        "receipts": credit_receipts(hits),
        "recipient_audits": {payee: recipient_credits(payee, MIDAS_BLOCK + 1, last) for payee in sorted(recipients)},
        "minter_roles": read_minter_roles(hits, headers),
    }


def vault_search(burn, nav, last):
    first = burn["block"] + 1
    require(first <= last, "empty vault search")
    chunks = compact_scan(chunked([(first, last)], 25), [(first, last, gross(burn, nav))])
    return vault_credit_evidence(chunks, last)


CONTRACTS = {
    MIDAS: ("0x489a797714708cf088d158714a376d8ff740d701", "RedemptionVaultWithUSTB", (
        "contracts/RedemptionVaultWithUSTB.sol", "contracts/RedemptionVault.sol",
        "contracts/abstract/ManageableVault.sol",
    )),
    FRAX: ("0x941be12d710f6333ffc8c8e1eded53b329fd3ee7", "RWARedemptionCoordinator", (
        "src/contracts/FraxNet/RWARedemptionCoordinator.sol",
    )),
}


def read_contracts(burns):
    require(rpc(DRPC, "eth_chainId") == "0x1", "expected Ethereum archive mainnet")
    ustb = window(burns, USTB, *WEEK)
    routed = defaultdict(dict)
    for row in ustb["burns"]:
        counterparty = row.get("payout", {}).get("redeemer", row["from"])
        if counterparty in CONTRACTS:
            routed[counterparty][row["block"]] = row["block_hash"]
    results = {}
    for proxy, (implementation, name, paths) in CONTRACTS.items():
        source = fetch_json(BLOCKSCOUT + implementation)
        require(source["is_verified"] and source["name"] == name, "unexpected intermediary source")
        deployed = source["deployed_bytecode"].lower()
        blocks = sorted(routed[proxy])
        require(blocks, "no intermediary activity to verify")
        for block in blocks:
            require(header(DRPC, block)["hash"] == routed[proxy][block],
                    "intermediary archive provider is on a different block")
            slot = rpc(DRPC, "eth_getStorageAt", proxy, IMPLEMENTATION_SLOT, hex(block))
            require(address(checked_hex(slot, 32)[2:]) == implementation, "intermediary implementation differs")
            require(rpc(DRPC, "eth_getCode", implementation, hex(block)) == deployed, "intermediary bytecode differs")
        sources = {item["file_path"]: item["source_code"] for item in source["additional_sources"]}
        sources[source["file_path"]] = source["source_code"]
        results[proxy] = {
            "implementation": implementation, "name": name, "blocks": blocks,
            "bytecode_sha256": digest(bytes.fromhex(deployed[2:])),
            "source_sha256": {path: digest(sources[path].encode()) for path in paths},
        }
    return results


def scan_hits(chunks, spans, prices):
    require([(chunk["first"], chunk["last"]) for chunk in chunks] == spans, "USDC scan coverage differs")
    hits = []
    for chunk in chunks:
        checked_hex("0x" + chunk["sha256"], 32)
        require(chunk["transfers"] >= len(chunk["hits"]), "invalid USDC transfer count")
        for log in chunk["hits"]:
            require(chunk["first"] <= log["block"] <= chunk["last"]
                    and any(low <= log["block"] <= high and in_band(log["usdc_raw"], value)
                            for low, high, value in prices), "ineligible USDC search hit")
            hits.append(log)
    require(len({(log["block"], log["log_index"]) for log in hits}) == len(hits), "duplicate USDC hits")
    return hits


def bucket_sources(rows, receipts):
    grouped = defaultdict(lambda: {"logs": 0, "shares_raw": 0, "usdc_raw": 0})
    for row in rows:
        payout = row.get("payout")
        source = payout["redeemer"] if payout else row["from"]
        label = row["burn_bucket"]
        receipt = receipts[row["hash"]]
        if (label == "offchain_redeem_or_book_entry" and source == MIDAS and receipt["to"] == MIDAS
                and receipt["input"].startswith("0x3ccdbb28")):
            withdrawal(row, receipt)
            label = "midas_withdrawal"
        payee = payout["recipient"] if payout else None
        group = grouped[label, row["from"], source, payee]
        group["logs"] += 1
        group["shares_raw"] += row["shares_raw"]
        group["usdc_raw"] += payout["usdc_raw"] if payout else 0
    return [{"bucket": label, "burn_from": burner, "share_source": source, "instant_payee": payee, **group}
            for (label, burner, source, payee), group in sorted(grouped.items())]


def pair_ids(pairs):
    return [{"burn_tx": pair["burn_tx"], "burn_log": pair["burn_log"],
             "credit_tx": pair["credit"]["tx"], "credit_log": pair["credit"]["log_index"],
             "blocks": pair["blocks"], "seconds": pair["seconds"]}
            for pair in pairs if pair["credit"] is not None]


def decoy_summary(chunks, burn_windows):
    """Chance in-band hits: placebo gross prices searched over each burn's real window."""
    totals = {}
    for chunk in chunks:
        for percent, count in chunk["decoy_hits"].items():
            totals[percent] = totals.get(percent, 0) + count
    require(set(totals) == {str(p) for p in DECOY_PERCENT}, "decoy coverage differs")
    windows = burn_windows * len(totals)
    hits = sum(totals.values())
    return {"placebo_percent": sorted(int(p) for p in totals), "placebo_windows": windows,
            "placebo_hits": hits, "by_percent": {p: totals[p] for p in sorted(totals, key=int)},
            "mean_hits_per_window": str(round(Decimal(hits) / windows, 6))}


def report(bundle):
    burns, search, vault_scan = (bundle[key] for key in ("burns", "search", "vault"))
    week, regular, targets, vault = context(burns)
    nav = search["nav"]
    before, after = (search["window"][key] for key in ("before", "after"))
    require(before >= 0 and after > 0, "invalid pinned search window")
    windows = search_windows(targets, before, after)
    prices = [(low, high, gross(row, nav)) for (low, high), row in zip(windows, targets)]
    hits = scan_hits(search["regular_scan"], regular_spans(targets, before, after), prices)
    decoys = decoy_summary(search["regular_scan"], len(targets))
    headers = search["headers"]
    require(set(headers) == {str(log["block"]) for log in hits}, "hit headers differ from pin")
    for burn in [*targets, vault]:
        require(nav[str(burn["block"])]["header"]["timestamp"] == burns["receipts"][burn["hash"]]["timestamp"],
                "NAV header differs from burn receipt")
    for hit in hits:
        header = headers[str(hit["block"])]
        validate_candidate({"burner": hit["recipient"]}, {**hit, "timestamp": header["timestamp"]},
                           search["credit_receipts"][hit["tx"]])
        require(header["hash"] == hit["block_hash"] and header["number"] == hit["block"], "hit header mismatch")
    pairs = pair_rows(targets, nav, hits, headers, before, after)
    require(pair_ids(pairs) == bundle["expected_pairs"], "inferred pairs differ from pin")
    matches = [pair for pair in pairs if pair["credit"] is not None]
    roles = search["minter_roles"]
    require(set(roles) == {f"{p['credit']['block']}:{p['credit']['sender']}" for p in matches}
            and all(isinstance(result, bool) for result in roles.values()), "invalid pinned USDC minter roles")
    lags = sorted(pair["seconds"] for pair in matches)
    payees = sorted({pair["credit"]["recipient"] for pair in matches})
    audits = search["recipient_audits"]
    require(set(audits) == set(payees) | {MIDAS}, "recipient audit differs from discovered payees")
    paired_credits = {(pair["credit"]["tx"], pair["credit"]["log_index"]) for pair in matches}
    recipients = {}
    for payee, logs in audits.items():
        keys = [(log["block"], log["log_index"]) for log in logs]
        require(keys == sorted(set(keys)), "recipient audit has unordered or duplicate logs")
        require(all(log["recipient"] == payee and REGULAR[0] <= log["block"] <= REGULAR[1] for log in logs),
                "recipient audit has out-of-scope log")
        pair_logs = [pair["credit"] for pair in matches if pair["credit"]["recipient"] == payee]
        require(all(log in logs for log in pair_logs), "missing pair in recipient audit")
        recipients[payee] = {
            "all_credits": len(logs),
            "paired_credits": len(pair_logs),
            "other_credits_above_1000_usdc": [log for log in logs if log["usdc_raw"] > 1000 * NAV_SCALE
                                              and (log["tx"], log["log_index"]) not in paired_credits],
            "from_instant_manager_usdc_raw": sum(log["usdc_raw"] for log in logs if log["sender"] == REDEMPTION_IDLE),
            "all_usdc_raw": sum(log["usdc_raw"] for log in logs),
            "credits_after_withdrawal": [log for log in logs if payee == MIDAS and log["block"] > MIDAS_BLOCK],
        }

    census = search["sender_census"]
    require(set(census) == {pair["credit"]["sender"] for pair in matches}, "sender census differs from paired senders")
    for sender, row in census.items():
        from_sender = sum(log["sender"] == sender for payee in payees for log in audits[payee])
        require((row["first"], row["last"]) == REGULAR and row["transfers_to_payee"] == from_sender
                and row["distinct_recipients"] >= len(payees), "sender census differs from the payee audit")

    vault_last = vault_scan["boundary"]["number"]
    require(vault_last == WEEK[1], "wrong pinned vault search end")
    vault_first = MIDAS_BLOCK + 1
    vault_hits = scan_hits(vault_scan["chunks"], list(chunked([(vault_first, vault_last)], 25)),
                           [(vault_first, vault_last, gross(vault, nav))])

    vault_price = gross(vault, nav)
    vault_candidates = []
    for hit in vault_hits:
        header = vault_scan["headers"][str(hit["block"])]
        validate_candidate({"burner": hit["recipient"]}, {**hit, "timestamp": header["timestamp"]},
                           vault_scan["receipts"][hit["tx"]])
        require(header["hash"] == hit["block_hash"] and header["number"] == hit["block"],
                "vault candidate header mismatch")
        lag = header["timestamp"] - nav[str(MIDAS_BLOCK)]["header"]["timestamp"]
        require(lag > 0, "nonpositive vault candidate lag")
        audit = vault_scan["recipient_audits"][hit["recipient"]]
        require(hit in audit and all(log["recipient"] == hit["recipient"] and vault_first <= log["block"] <= vault_last
                                     for log in audit), "invalid vault recipient audit")
        vault_candidates.append({
            **hit,
            "seconds": lag, "blocks": hit["block"] - MIDAS_BLOCK,
            "amount_minus_gross_usdc": str(Decimal(hit["usdc_raw"] * NAV_SCALE - vault_price).scaleb(-12)),
            "sender_seen_in_cohort": any(pair["credit"]["sender"] == hit["sender"] for pair in matches),
            "sender_authorized_usdc_minter": vault_scan["minter_roles"][f"{hit['block']}:{hit['sender']}"],
            "other_recipient_credits": len(audit) - 1,
        })

    comparisons = {}
    matched_burns = {(pair["burn_tx"], pair["burn_log"]) for pair in matches}
    for name, bounds in [("week", WEEK), ("reviewer", WINDOWS["neutral"]), ("selected", WINDOWS["selected"]),
                         ("regular_cohort", REGULAR)]:
        comparisons[name] = {}
        for token, fund in [(USTB, "USTB"), (OUSG, "OUSG")]:
            result = window(burns, token, *bounds)
            rows = result["burns"]
            cohort = [row for row in rows if (row["hash"], row["log_index"]) in matched_burns]
            tally = totals(result)
            pattern_shares = sum(row["shares_raw"] for row in cohort)
            total = tally["total_shares_raw"]
            comparisons[name][fund] = {
                "blocks": list(bounds), "burn_logs": len(rows), **tally,
                "sources": bucket_sources(rows, burns["receipts"]),
                "pattern_burn_logs": len(cohort), "pattern_shares_raw": pattern_shares,
                "instant_or_pattern_percent": str(round(
                    Decimal(100) * (tally["matched_shares_raw"] + pattern_shares) / total, 3
                )) if total else None,
            }

    return {
        "boundaries": burns["boundaries"], "comparisons": comparisons, "pairs": pairs,
        "standalone": {
            "targets": len(targets), "unique_matches": len(matches), "burners": sorted({row["from"] for row in targets}),
            "senders": sorted({pair["credit"]["sender"] for pair in matches}), "recipients": payees,
            "lag_seconds": lags, "median_seconds": median(lags) if lags else None,
            "after_candidates": sum(len(pair["after_candidates"]) for pair in pairs),
            "amount_only_unique": sum(pair["amount_only_unique"] for pair in matches),
            "lag_blocks": sorted(pair["blocks"] for pair in matches),
            "search_window_blocks": {"before": before, "after": after},
            "unpaired_burns": len(targets) - len(matches),
            "chance_hits": decoys,
            "repeated_route_preburn_candidates": sum(
                log["sender"] == pair["credit"]["sender"] and log["recipient"] == pair["credit"]["recipient"]
                for pair in matches for log in pair["before_or_same_block"]
            ),
            "before_or_same_block_candidates": sum(len(pair["before_or_same_block"]) for pair in pairs),
            "scanned_blocks": sum(c["last"] - c["first"] + 1 for c in search["regular_scan"]), "scanned_transfers": sum(c["transfers"] for c in search["regular_scan"]),
            "recipient_audits": recipients,
            "minter_roles": roles,
            "sender_census": search["sender_census"],
        },
        "midas": {
            **withdrawal(vault, burns["receipts"][vault["hash"]]), "first_searched": vault_first,
            "through": vault_scan["boundary"], "gross_numerator": gross(vault, nav),
            "transfers_searched": sum(chunk["transfers"] for chunk in vault_scan["chunks"]),
            "search_hits": vault_candidates, "seven_day_cutoff_utc": datetime.fromtimestamp(
                nav[str(MIDAS_BLOCK)]["header"]["timestamp"] + VAULT_HORIZON_SECONDS, timezone.utc).isoformat(),
        },
        "contracts": bundle["contracts"],
    }


def read_pin():
    with gzip.open(BURN_PIN, "rt", encoding="utf-8") as source:
        burns = json.load(source)
    return {"burns": burns, **json.loads(PIN.read_text())}


def main():
    global SECOND_LOG_SOURCE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", nargs="?", const="all", choices=("all", "burns", "credits", "contracts", "vault"))
    parser.add_argument("--seven-day-vault", action="store_true",
                        help="run the unpinned follow-up after its full seven-day cutoff finalizes")
    parser.add_argument("--repin-credits", action="store_true",
                        help="re-read the regular-route credit search live and rewrite its pin")
    parser.add_argument("--after-blocks", type=int, default=AFTER,
                        help="credit search window after each burn, used with --repin-credits")
    parser.add_argument("--archive-logs", action="store_true",
                        help="check dRPC transfer logs against Nodies when BlockPI no longer serves the blocks")
    args = parser.parse_args()
    if args.archive_logs:
        SECOND_LOG_SOURCE = NODIES
    if args.live and (args.seven_day_vault or args.repin_credits):
        parser.error("choose one of a pinned live comparison, the seven-day follow-up or a re-pin")
    if args.seven_day_vault and args.repin_credits:
        parser.error("choose a pinned live comparison or the seven-day follow-up")
    try:
        bundle = read_pin()
        burns = bundle["burns"]
        if args.repin_credits:
            require(args.after_blocks > 0, "search window must be positive")
            require(finalized_header(LOG_PROVIDERS)["number"] >= REGULAR[1] + args.after_blocks,
                    "regular search has not finalized")
            search = collect_search(burns, BEFORE, args.after_blocks)
            _, _, targets, _ = context(burns)
            hits = [log for chunk in search["regular_scan"] for log in chunk["hits"]]
            pairs = pair_ids(pair_rows(targets, search["nav"], hits, search["headers"], BEFORE, args.after_blocks))
            PIN.write_text(json.dumps({**json.loads(PIN.read_text()), "search": search, "expected_pairs": pairs},
                                      indent=2) + "\n")
            print(f"Re-pinned {len(pairs)} pairs over a {args.after_blocks}-block window.")
            return
        if args.live in ("all", "burns"):
            require(read_burns() == burns, "burn evidence differs from pin")
        if args.live in ("all", "credits"):
            window_ = bundle["search"]["window"]
            require(finalized_header(LOG_PROVIDERS)["number"] >= REGULAR[1] + window_["after"],
                    "regular search has not finalized")
            require(collect_search(burns, window_["before"], window_["after"]) == bundle["search"],
                    "USDC search differs from pin")
        if args.live in ("all", "contracts"):
            require(read_contracts(burns) == bundle["contracts"], "intermediary evidence differs from pin")
        if args.live in ("all", "vault") or args.seven_day_vault:
            _, _, _, vault = context(burns)
            tip = finalized_header(LOG_PROVIDERS)
            last = WEEK[1]
            nav = bundle["search"]["nav"]
            if args.seven_day_vault:
                cutoff = nav[str(MIDAS_BLOCK)]["header"]["timestamp"] + VAULT_HORIZON_SECONDS
                require(tip["timestamp"] >= cutoff, "seven-day vault search end has not finalized")
                last = first_at_or_after(cutoff, MIDAS_BLOCK, tip["number"], LOG_PROVIDERS)["previous"]["number"]
            require(tip["number"] >= last, "vault search has not finalized")
            fresh_nav = nav_reads([vault], burns["receipts"])
            require(fresh_nav[str(MIDAS_BLOCK)] == nav[str(MIDAS_BLOCK)], "vault NAV differs from pin")
            scan = vault_search(vault, fresh_nav, last)
            if args.seven_day_vault:
                print(json.dumps(scan, indent=2))
                return
            require(scan == bundle["vault"], "bounded vault search differs from pin")
        print(json.dumps(report(bundle), indent=2))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"Verification failed: {error}\n")


if __name__ == "__main__":
    main()
