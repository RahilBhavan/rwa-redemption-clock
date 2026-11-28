"""Pin the census, payee-split and pairing rules that the offline replay alone did not constrain."""
import copy
from contextlib import redirect_stdout
import hashlib
import io
import json
import unittest
from unittest.mock import patch

from scripts import verify_redemption_study as study
from scripts import verify_ustb_delayed as delayed
from scripts.kill_test import EVIDENCE, REDEMPTION_IDLE, SUPERSTATE_REDEEM, classify

ZERO = study.ZERO
BURNER, PAYEE, OTHER_PAYEE = ("0x" + char * 40 for char in "abc")
SENDER_A, SENDER_B = "0x" + "d" * 40, "0x" + "e" * 40
SCALE = study.NAV_SCALE


def synthetic_burn(block, shares_raw=100_000_000):
    return {"block": block, "block_hash": f"0x{block:064x}", "log_index": 1, "hash": f"0x{block + 1:064x}",
            "from": BURNER, "shares_raw": shares_raw}


def synthetic_nav(burns, price=SCALE):
    nav = {}
    for burn in burns:
        timestamp = burn["block"] * 12
        nav[str(burn["block"])] = {
            "header": {"hash": burn["block_hash"], "number": burn["block"], "timestamp": timestamp},
            "price": "0x" + "".join(f"{word:064x}" for word in (0, timestamp - 1, price)),
            "scale": f"0x{SCALE:064x}",
        }
    return nav


def credit(burn, offset, sender, recipient, serial=0, amount=100_000_000):
    block = burn["block"] + offset
    return {"block": block, "block_hash": f"0x{block:064x}", "log_index": serial, "tx_index": 0,
            "tx": f"0x{block * 10 + serial:064x}", "sender": sender, "recipient": recipient, "usdc_raw": amount}


def headers_for(hits):
    return {str(hit["block"]): {"hash": hit["block_hash"], "number": hit["block"], "timestamp": hit["block"] * 12}
            for hit in hits}


def pair(burns, hits):
    return study.pair_rows(burns, synthetic_nav(burns), hits, headers_for(hits))


class PairingRules(unittest.TestCase):
    burns = [synthetic_burn(1000 * n) for n in (1, 2, 3)]

    def test_credit_in_the_burn_block_is_not_after_the_burn(self):
        burn = self.burns[0]
        same_block = credit(burn, 0, SENDER_A, PAYEE)
        (row,) = pair([burn], [same_block, credit(burn, 3, SENDER_A, PAYEE, 1)])
        self.assertEqual(row["before_or_same_block"], [same_block])
        self.assertEqual(len(row["after_candidates"]), 1)
        rows = pair(self.burns[:2], [credit(b, 0, SENDER_A, PAYEE) for b in self.burns[:2]])
        self.assertTrue(all(r["credit"] is None and len(r["before_or_same_block"]) == 1 for r in rows))

    def test_a_tied_leading_route_is_not_chosen_and_a_clear_leader_is(self):
        both = [credit(b, 5, sender, PAYEE if sender == SENDER_A else OTHER_PAYEE, i)
                for i, sender in enumerate((SENDER_A, SENDER_B)) for b in self.burns[:2]]
        self.assertTrue(all(r["credit"] is None for r in pair(self.burns[:2], both)))
        third = credit(self.burns[2], 5, SENDER_A, PAYEE)
        rows = pair(self.burns, [*both, third])
        self.assertEqual([r["credit"]["sender"] for r in rows], [SENDER_A] * 3)

    def test_a_single_burn_cannot_establish_a_route(self):
        (row,) = pair(self.burns[:1], [credit(self.burns[0], 5, SENDER_A, PAYEE)])
        self.assertIsNone(row["credit"])
        self.assertTrue(row["amount_only_unique"])

    def test_burner_as_payee_mints_and_self_transfers_are_not_eligible_support(self):
        hits = []
        for burn in self.burns[:2]:
            hits += [credit(burn, 4, SENDER_A, BURNER), credit(burn, 6, SENDER_B, PAYEE, 1)]
        rows = pair(self.burns[:2], hits)
        self.assertEqual([r["credit"]["sender"] for r in rows], [SENDER_B] * 2)
        self.assertTrue(all(len(r["after_candidates"]) == 2 for r in rows))
        for ineligible in (credit(self.burns[0], 4, ZERO, PAYEE), credit(self.burns[0], 4, SENDER_A, ZERO),
                           credit(self.burns[0], 4, SENDER_A, SENDER_A)):
            self.assertIsNone(pair(self.burns[:2], [ineligible, replace_burn(ineligible, self.burns[1])])[0]["credit"])

    def test_search_window_is_a_parameter_that_bounds_the_lag(self):
        burns = self.burns
        late = [credit(burns[0], 214, SENDER_A, PAYEE), credit(burns[1], 17, SENDER_A, PAYEE),
                credit(burns[2], 17, SENDER_A, PAYEE)]
        nav, headers = synthetic_nav(burns), headers_for(late)
        wide = study.pair_rows(burns, nav, late, headers, 50, 300)
        self.assertEqual([row["blocks"] for row in wide], [214, 17, 17])
        narrow = study.pair_rows(burns, nav, late[1:], headers, 50, 50)
        self.assertEqual([row["blocks"] for row in narrow], [None, 17, 17])
        self.assertEqual(study.search_windows(burns[:1], 7, 9), [(burns[0]["block"] - 7, burns[0]["block"] + 9)])
        self.assertEqual(study.regular_spans(burns[:1], 0, 60), [(1000, 1024), (1025, 1049), (1050, 1060)])


    def test_a_credit_whose_header_is_not_after_the_burn_is_refused(self):
        burn = self.burns[0]
        hits = [credit(burn, 5, SENDER_A, PAYEE), credit(self.burns[1], 5, SENDER_A, PAYEE)]
        nav = synthetic_nav(self.burns[:2])
        for delta in (0, -1):
            headers = headers_for(hits)
            headers[str(hits[0]["block"])]["timestamp"] = nav[str(burn["block"])]["header"]["timestamp"] + delta
            with self.assertRaisesRegex(ValueError, "nonpositive credit lag"):
                study.pair_rows(self.burns[:2], nav, hits, headers)
        headers = headers_for(hits)
        headers[str(hits[0]["block"])]["timestamp"] = nav[str(burn["block"])]["header"]["timestamp"] + 1
        self.assertEqual(study.pair_rows(self.burns[:2], nav, hits, headers)[0]["seconds"], 1)


def replace_burn(hit, burn):
    return {**hit, "block": burn["block"] + 4, "block_hash": f"0x{burn['block'] + 4:064x}", "tx": f"0x{burn['block']:064x}"}


class CohortReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = study.read_pin()
        output = io.StringIO()
        with patch.object(study, "rpc", side_effect=AssertionError("attempted live read")), patch(
            "sys.argv", ["study"]
        ), redirect_stdout(output):
            study.main()
        cls.text = output.getvalue()
        cls.report = json.loads(cls.text)

    def test_the_whole_report_is_pinned(self):
        self.assertEqual(hashlib.sha256(self.text.encode()).hexdigest(), EXPECTED_REPORT_SHA256)

    def test_cohort_is_every_standalone_burn_by_one_redeemer_with_a_wide_window(self):
        standalone = self.report["standalone"]
        self.assertEqual(study.REGULAR, study.WEEK)
        self.assertEqual((standalone["targets"], standalone["unique_matches"], standalone["unpaired_burns"]), (24, 24, 0))
        self.assertEqual(standalone["search_window_blocks"], {"before": 50, "after": 300})
        self.assertEqual(len(standalone["burners"]), 1)
        self.assertEqual(standalone["lag_blocks"][-4:], [21, 36, 45, 214])
        self.assertGreater(max(standalone["lag_seconds"]), 2500)
        self.assertLess(max(standalone["lag_blocks"]), study.AFTER)

    def test_routed_split_by_share_source_and_buckets(self):
        week = self.report["comparisons"]["week"]["USTB"]
        routed = {}
        for row in week["sources"]:
            if row["bucket"] == "matched_routed":
                routed[row["share_source"]] = row["logs"]
        self.assertEqual(routed[study.FRAX], 106)
        self.assertEqual(routed[study.MIDAS], 21)
        self.assertEqual(sum(routed.values()), 143)
        self.assertEqual(sum(count for source, count in routed.items() if source not in (study.FRAX, study.MIDAS)), 16)
        buckets = {name: row["burn_logs"] for name, row in week["buckets"].items()}
        self.assertEqual(buckets, {"matched_routed": 143, "matched_direct": 23, "standalone_offchain_redeem": 24,
                                   "book_entry": 12, "unclassified_burn": 6, "offchain_redeem_or_book_entry": 2})
        midas = [row for row in week["sources"] if row["bucket"] == "midas_withdrawal"]
        self.assertEqual([(row["burn_from"], row["share_source"], row["logs"]) for row in midas],
                         [(study.MIDAS, study.MIDAS, 2)])

    def test_instant_or_pattern_percentages_include_the_pattern_shares(self):
        percent = {name: self.report["comparisons"][name]["USTB"]["instant_or_pattern_percent"]
                   for name in ("week", "reviewer", "selected")}
        self.assertEqual(percent, {"week": "36.155", "reviewer": "7.622", "selected": "100.000"})
        week = self.report["comparisons"]["week"]["USTB"]
        self.assertEqual((week["matched_percent_of_shares"], week["pattern_burn_logs"]), ("27.108", 24))
        self.assertEqual(self.report["comparisons"]["regular_cohort"], self.report["comparisons"]["week"])

    def test_midas_selector_is_required_for_the_withdrawal_label(self):
        burns = self.bundle["burns"]
        rows = study.window(burns, study.USTB, *study.WEEK)["burns"]
        vault = next(row for row in rows if row["block"] == study.MIDAS_BLOCK and row["from"] == study.MIDAS)
        receipts = copy.deepcopy(burns["receipts"])
        labels = {row["bucket"] for row in study.bucket_sources([vault], receipts)}
        self.assertEqual(labels, {"midas_withdrawal"})
        receipts[vault["hash"]]["input"] = "0xdeadbeef" + receipts[vault["hash"]]["input"][10:]
        self.assertEqual({row["bucket"] for row in study.bucket_sources([vault], receipts)},
                         {"offchain_redeem_or_book_entry"})

    def test_sender_is_a_high_volume_minter_so_repetition_is_not_the_evidence(self):
        (census,) = self.report["standalone"]["sender_census"].values()
        self.assertEqual((census["transfers_to_payee"], census["transfers"], census["distinct_recipients"]), (24, 13730, 751))
        self.assertGreater(census["transfers_to_others_above_1000_usdc"], 4000)
        chance = self.report["standalone"]["chance_hits"]
        self.assertEqual((chance["placebo_windows"], chance["placebo_hits"], chance["mean_hits_per_window"]),
                         (96, 4, "0.041667"))

    def test_vault_candidate_must_arrive_after_the_withdrawal(self):
        nav_time = self.bundle["search"]["nav"][str(study.MIDAS_BLOCK)]["header"]["timestamp"]
        for delta, accepted in ((0, False), (1, True)):
            with self.subTest(delta=delta):
                bundle = copy.deepcopy(self.bundle)
                for block, header in bundle["vault"]["headers"].items():
                    header["timestamp"] = nav_time + delta
                    for receipt in bundle["vault"]["receipts"].values():
                        if receipt["block"] == int(block):
                            receipt["timestamp"] = nav_time + delta
                if accepted:
                    with redirect_stdout(io.StringIO()):
                        study.report(bundle)
                else:
                    with self.assertRaisesRegex(ValueError, "nonpositive vault candidate lag"):
                        study.report(bundle)

    def test_census_must_match_the_payee_audit(self):
        bundle = copy.deepcopy(self.bundle)
        (row,) = bundle["search"]["sender_census"].values()
        row["transfers_to_payee"] += 1
        with self.assertRaisesRegex(ValueError, "sender census differs"):
            study.report(bundle)
        bundle = copy.deepcopy(self.bundle)
        bundle["search"]["window"]["after"] = 0
        with self.assertRaisesRegex(ValueError, "invalid pinned search window"):
            study.report(bundle)
        bundle = copy.deepcopy(self.bundle)
        for chunk in bundle["search"]["regular_scan"]:
            chunk["decoy_hits"].pop("5")
        with self.assertRaisesRegex(ValueError, "decoy coverage differs"):
            study.report(bundle)


class DecoyCounts(unittest.TestCase):
    def test_placebo_prices_count_only_inside_their_own_window_and_band(self):
        logs = [{"block": 10, "usdc_raw": 105_000_000}, {"block": 20, "usdc_raw": 105_000_000},
                {"block": 10, "usdc_raw": 100_000_000}]
        windows = [(5, 15, 100_000_000 * SCALE)]
        self.assertEqual(study.decoy_count(logs, windows, 5), 1)
        self.assertEqual(study.decoy_count(logs, windows, 0), 1)
        self.assertEqual(study.decoy_count(logs, windows, -5), 0)
        self.assertEqual(study.decoy_count(logs, windows * 2, 5), 2)

    def test_placebo_window_includes_both_end_blocks_and_excludes_the_next(self):
        logs = [{"block": block, "usdc_raw": 100_000_000} for block in (4, 5, 15, 16)]
        self.assertEqual(study.decoy_count(logs, [(5, 15, 100_000_000 * SCALE)], 0), 2)


class ProviderFallbacks(unittest.TestCase):
    def test_receipt_falls_back_when_a_provider_has_pruned_it_and_stops_on_other_errors(self):
        calls = []

        def read(url, method, *params):
            calls.append((url, method))
            if url == study.PUBLICNODE:
                raise ValueError("publicnode eth_getTransactionReceipt: no RPC result")
            return {"eth_getTransactionReceipt": "receipt", "eth_getTransactionByHash": "tx",
                    "eth_getBlockByNumber": "block"}[method]

        with patch.object(study, "rpc", side_effect=read), patch.object(
            study, "project_receipt", side_effect=lambda *parts: parts
        ):
            self.assertEqual(study.read_credit_receipt("0x1", "0x2"), ("receipt", "tx", "block"))
        self.assertEqual(calls[0][0], study.PUBLICNODE)
        self.assertEqual(calls[1][0], study.DRPC)
        with patch.object(study, "rpc", side_effect=ValueError("HTTP 500")):
            with self.assertRaisesRegex(ValueError, "HTTP 500"):
                study.read_credit_receipt("0x1", "0x2")
        with patch.object(study, "rpc", side_effect=ValueError("x: no RPC result")):
            with self.assertRaisesRegex(ValueError, "no provider serves receipt"):
                study.read_credit_receipt("0x1", "0x2")

    def test_sender_filter_is_sent_as_the_first_indexed_topic_and_enforced(self):
        raw = {"blockNumber": "0xa", "logIndex": "0x0", "transactionIndex": "0x0", "removed": False,
               "address": delayed.USDC, "blockHash": "0x" + "1" * 64, "transactionHash": "0x" + "2" * 64,
               "topics": [delayed.TRANSFER, delayed.indexed(SENDER_A), delayed.indexed(PAYEE)],
               "data": f"0x{5:064x}"}
        with patch.object(delayed, "rpc", return_value=[raw]) as read:
            (log,) = delayed.transfer_chunk("url", 10, 10, sender=SENDER_A)
        self.assertEqual(read.call_args.args[2]["topics"], [delayed.TRANSFER, delayed.indexed(SENDER_A)])
        self.assertEqual((log["sender"], log["recipient"], log["usdc_raw"]), (SENDER_A, PAYEE, 5))
        with patch.object(delayed, "rpc", return_value=[raw]):
            with self.assertRaisesRegex(ValueError, "outside sender filter"):
                delayed.transfer_chunk("url", 10, 10, sender=SENDER_B)
            delayed.transfer_chunk("url", 10, 10, recipient=PAYEE)
        with patch.object(delayed, "rpc", return_value=[]) as read:
            delayed.transfer_chunk("url", 10, 10, recipient=PAYEE)
        self.assertEqual(read.call_args.args[2]["topics"], [delayed.TRANSFER, None, delayed.indexed(PAYEE)])


class PayoutGuards(unittest.TestCase):
    def test_net_payout_greater_than_gross_is_rejected(self):
        case = json.loads(EVIDENCE.read_text())["ustb"]
        receipt = copy.deepcopy(case["receipt"])
        event = next(log for log in receipt["logs"] if log["address"] == REDEMPTION_IDLE
                     and log["topics"][:1] == [SUPERSTATE_REDEEM])
        amount, payout, gross = (event["data"][2 + 64 * i:66 + 64 * i] for i in range(3))
        self.assertEqual(classify(receipt), case["expected"])
        for bad_payout in (f"{int(gross, 16) + 1:064x}",):
            event["data"] = "0x" + amount + bad_payout + gross
            with self.assertRaisesRegex(ValueError, "net payout greater than gross"):
                classify(receipt)

    def test_a_credit_of_exactly_one_usdc_is_not_dust_but_one_unit_less_is(self):
        row = {"shares_raw": 1_000_000, "nav_proxy_raw": SCALE, "timestamp": 1, "block": 1, "log_index": 0,
               "credits": [{"usdc_raw": amount, "sender": "s", "timestamp": 2}
                           for amount in (SCALE - 1, SCALE, SCALE + 1)]}
        (result,) = delayed.report([row])
        self.assertEqual([credit["dust_below_one_usdc"] for credit in result["credits_by_sender"]["s"]],
                         [True, False, False])


EXPECTED_REPORT_SHA256 = "51fea4e9554a12808572b4388763e28f17fe61b553bcd67560c2f454da687d89"


if __name__ == "__main__":
    unittest.main()
