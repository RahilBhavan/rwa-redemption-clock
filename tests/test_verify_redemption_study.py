import copy
from contextlib import redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from scripts import verify_redemption_study as study
from scripts.kill_test import LogRangeLimit, RetryableRead


class StudyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = study.read_pin()

    def test_cli_reproduces_offline_with_no_network(self):
        output = io.StringIO()
        with patch.object(study, "rpc", side_effect=AssertionError("attempted live read")), patch(
            "sys.argv", ["study"]
        ), redirect_stdout(output):
            study.main()
        report = json.loads(output.getvalue())
        standalone = report["standalone"]
        self.assertEqual((standalone["targets"], standalone["unique_matches"]), (24, 24))
        self.assertEqual((min(standalone["lag_seconds"]), standalone["median_seconds"],
                          max(standalone["lag_seconds"])), (180, 216, 2568))
        self.assertEqual((standalone["amount_only_unique"], standalone["after_candidates"],
                          standalone["before_or_same_block_candidates"],
                          standalone["repeated_route_preburn_candidates"]), (4, 99, 2, 0))
        (payee,) = standalone["recipients"]
        audit = standalone["recipient_audits"][payee]
        self.assertEqual((audit["all_credits"], audit["paired_credits"],
                          audit["other_credits_above_1000_usdc"]), (29, 24, []))
        self.assertTrue(all(standalone["minter_roles"].values()))
        self.assertEqual(report["midas"]["withdraw_log"], 771)
        (vault_credit,) = report["midas"]["search_hits"]
        self.assertEqual((vault_credit["block"], vault_credit["log_index"],
                          vault_credit["seconds"], vault_credit["usdc_raw"]),
                         (26493242, 174, 18384, 21581859510000))
        self.assertNotEqual(vault_credit["recipient"], payee)
        self.assertTrue(vault_credit["sender_seen_in_cohort"])
        self.assertEqual(report["comparisons"]["reviewer"]["OUSG"]["burn_logs"], 0)
        self.assertEqual(report["comparisons"]["week"]["OUSG"]["total_shares_raw"], 8522243054371910686893)
        self.assertEqual(report["comparisons"]["week"]["USTB"]["total_shares_raw"], 3689095321324)

    def test_exact_band_uses_inclusive_integer_edges(self):
        gross = 100_000_000 * study.NAV_SCALE + 1
        self.assertFalse(study.in_band(99_980_000, gross))
        self.assertTrue(study.in_band(99_980_001, gross))
        self.assertTrue(study.in_band(100_020_000, gross))
        self.assertFalse(study.in_band(100_020_001, gross))
        self.assertTrue(study.in_band(99_980_000, gross - 1))

    def test_burn_projection_keeps_route_checks_and_discards_unrelated_payloads(self):
        burns = self.bundle["burns"]
        receipt = next(row for row in burns["receipts"].values() if row["block"] == 26489090)
        unrelated = {"index": 0, "address": study.ZERO, "topics": [], "data": "0x1234"}
        projected = study.burn_receipt({**receipt, "input": "0x1234", "logs": [unrelated, *receipt["logs"]]})
        self.assertEqual(projected, receipt)
        self.assertIn(257, {log["index"] for log in projected["logs"] if log["address"] == study.FRXUSD})
        _, _, _, vault = study.context(burns)
        withdrawal = burns["receipts"][vault["hash"]]
        self.assertTrue(study.burn_receipt(withdrawal)["input"].startswith("0x3ccdbb28"))

    def test_recipient_agnostic_query_and_log_cap_split(self):
        requests = []

        def read(url, start, stop, recipient):
            requests.append((url, start, stop, recipient))
            if url == study.DRPC and start != stop:
                raise LogRangeLimit("query exceeded cap")
            return [{"block": number} for number in range(start, stop + 1)]

        with patch.object(study, "transfer_chunk", side_effect=read):
            self.assertEqual(study.agreed_transfers(10, 11), [{"block": 10}, {"block": 11}])
        self.assertNotEqual(study.DRPC, study.BLOCKPI)
        self.assertEqual(requests, [
            (study.DRPC, 10, 11, None), (study.DRPC, 10, 10, None),
            (study.DRPC, 11, 11, None), (study.BLOCKPI, 10, 11, None),
        ])

    def test_archive_log_source_replaces_blockpi_only(self):
        with patch.object(study, "SECOND_LOG_SOURCE", study.NODIES), patch.object(
            study, "transfer_chunk", return_value=[]
        ) as fetch:
            study.agreed_transfers(10, 11)
            study.agreed_transfers(1, 101)
        self.assertEqual([call.args[:3] for call in fetch.call_args_list], [
            (study.DRPC, 10, 11), (study.NODIES, 10, 11), (study.DRPC, 1, 100), (study.DRPC, 101, 101),
            (study.NODIES, 1, 50), (study.NODIES, 51, 100), (study.NODIES, 101, 101),
        ])

    def test_provider_disagreement_and_unsplittable_range_fail_closed(self):
        with patch.object(study, "transfer_chunk", side_effect=[[], [{"block": 10}]]):
            with self.assertRaisesRegex(ValueError, "USDC providers disagree"):
                study.agreed_transfers(10, 10)
        with patch.object(study, "transfer_chunk", side_effect=LogRangeLimit("query exceeded cap")) as fetch:
            with self.assertRaisesRegex(ValueError, "query exceeded cap"):
                study.agreed_transfers(10, 10)
        self.assertEqual(fetch.call_count, 1)

    def test_recipient_audit_respects_the_drpc_block_limit(self):
        def read(url, start, stop, recipient):
            return [{"block": number, "recipient": recipient} for number in range(start, stop + 1)]

        with patch.object(study, "transfer_chunk", side_effect=read) as fetch:
            rows = study.agreed_transfers(1, 201, study.MIDAS)
        self.assertEqual([row["block"] for row in rows], list(range(1, 202)))
        self.assertEqual([call.args[1:3] for call in fetch.call_args_list], [(1, 100), (101, 200), (201, 201), (1, 201)])

    def test_rate_limited_scan_retries_the_same_range_and_still_compares_feeds(self):
        rows = [{"block": 10}]
        with patch.object(study, "sleep") as wait, patch.object(
            study, "transfer_chunk", side_effect=[RetryableRead("HTTP 429"), rows, rows]
        ) as fetch:
            self.assertEqual(study.agreed_transfers(10, 10), rows)
        wait.assert_called_once_with(5)
        self.assertEqual(fetch.call_args_list[0], fetch.call_args_list[1])

    def test_collisions_and_ordering_do_not_turn_into_pairs(self):
        search = self.bundle["search"]
        _, _, targets, _ = study.context(self.bundle["burns"])
        hits = [log for row in search["regular_scan"] for log in row["hits"]]
        nav = search["nav"]
        headers = search["headers"]
        by_burn = study.pair_rows(targets, nav, hits, headers)
        first = by_burn[0]
        credit = first["credit"]
        duplicate = {**credit, "log_index": credit["log_index"] + 1}
        early = {**credit, "block": first["burn_block"], "log_index": credit["log_index"] + 2}
        results = study.pair_rows(targets, nav, [*hits, duplicate, early], headers)
        self.assertIsNone(results[0]["credit"])
        self.assertIn(early, results[0]["before_or_same_block"])

    def test_chronological_halves_recover_the_same_route(self):
        search = self.bundle["search"]
        _, _, targets, _ = study.context(self.bundle["burns"])
        hits = [log for chunk in search["regular_scan"] for log in chunk["hits"]]
        midpoint = len(targets) // 2
        groups = []
        for cohort in (targets[:midpoint], targets[midpoint:]):
            pairs = study.pair_rows(cohort, search["nav"], hits, search["headers"])
            self.assertTrue(all(pair["credit"] is not None for pair in pairs))
            groups.append({(p["credit"]["sender"], p["credit"]["recipient"]) for p in pairs})
        self.assertEqual(len(groups[0]), 1)
        self.assertEqual(*groups)

    def test_one_credit_cannot_cover_two_burns(self):
        search = self.bundle["search"]
        _, _, targets, _ = study.context(self.bundle["burns"])
        hits = [log for row in search["regular_scan"] for log in row["hits"]]
        same_amount = {**targets[0], "log_index": targets[0]["log_index"] + 1}
        with self.assertRaisesRegex(ValueError, "fits more than one burn"):
            study.pair_rows([*targets, same_amount], search["nav"], hits, search["headers"])

    def test_mutated_coverage_or_withdrawal_log_fails(self):
        bundle = copy.deepcopy(self.bundle)
        bundle["search"]["regular_scan"].pop()
        with self.assertRaisesRegex(ValueError, "scan coverage differs"):
            study.report(bundle)
        _, _, _, vault = study.context(self.bundle["burns"])
        receipt = self.bundle["burns"]["receipts"][vault["hash"]]
        with self.assertRaisesRegex(ValueError, "WithdrawToken event missing"):
            study.withdrawal(vault, {**receipt, "logs": receipt["logs"][:-1]})

    def test_credit_block_hash_mismatch_rejected(self):
        search = self.bundle["search"]
        _, _, targets, _ = study.context(self.bundle["burns"])
        hits = [log for row in search["regular_scan"] for log in row["hits"]]
        first_credit = study.pair_rows(targets, search["nav"], hits, search["headers"])[0]["credit"]
        corrupted = [{**log, "block_hash": "0x" + "00" * 32}
                     if (log["tx"], log["log_index"]) == (first_credit["tx"], first_credit["log_index"])
                     else log for log in hits]
        with self.assertRaisesRegex(ValueError, "credit differs from agreed header"):
            study.pair_rows(targets, search["nav"], corrupted, search["headers"])
