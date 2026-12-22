import json
import unittest

from scripts import verify_ustb_delayed as delayed


class UstbDelayedTest(unittest.TestCase):
    def test_screen_uses_each_standalone_burn_and_its_own_cutoff(self):
        bundle = json.loads(delayed.PIN.read_text())
        burns = bundle["burns"]
        self.assertEqual(len(burns), 6)
        cutoff = bundle["cutoff_boundary"]["previous"]["number"]
        self.assertEqual(cutoff, 26503863)
        for burn, target in zip(burns, delayed.targets(), strict=True):
            with self.subTest(block=burn["block"]):
                self.assertEqual({key: burn[key] for key in target}, target)
                self.assertEqual(burn["through_block"], min(burn["block"] + delayed.HORIZON_BLOCKS, cutoff))
                for credit in burn["credits"]:
                    self.assertGreater((credit["block"], credit["tx_index"]), (burn["block"], burn["tx_index"]))
                    self.assertLessEqual(credit["block"], burn["through_block"])

    def test_one_candidate_and_exact_receipt_check(self):
        bundle = json.loads(delayed.PIN.read_text())
        (burn, credit), = delayed.amount_candidates(delayed.report(bundle["burns"]))
        self.assertEqual((burn["block"], credit["block"], credit["seconds_after_burn"]), (26486685, 26488894, 26556))
        self.assertFalse(credit["from_documented_instant_manager"])
        self.assertEqual(credit["percent_difference_from_gross_proxy"], "-0.858611")
        receipt = bundle["candidate_receipts"][credit["tx"]]
        delayed.validate_candidate(burn, credit, receipt)
        with self.assertRaisesRegex(ValueError, "candidate transfer missing"):
            delayed.validate_candidate(burn, credit, {**receipt, "logs": []})

    def test_band_edges_use_unrounded_comparison(self):
        row = {"shares_raw": 100_000_000, "nav_proxy_raw": 1_000_000, "timestamp": 1,
               "credits": [{"usdc_raw": amount, "sender": "test", "timestamp": 2}
                           for amount in (98_999_999, 99_000_000, 101_000_000, 101_000_001)]}
        (result,) = delayed.report([row])
        self.assertEqual([c["within_one_percent"] for c in result["credits_by_sender"]["test"]],
                         [False, True, True, False])

    def collect_with(self, sides, headers, nav=None):
        from unittest.mock import patch

        target = next(delayed.targets())
        cutoff = {"previous": {"number": target["block"] + 2}}
        payload = "0x" + "".join(f"{word:064x}" for word in (0, target["timestamp"], 11_000_000))
        with patch.multiple(
            delayed,
            finalized_header=lambda: {"timestamp": delayed.CUTOFF, "number": target["block"] + 3},
            targets=lambda: iter([target]),
            first_at_or_after=lambda *_: cutoff,
            agreed_header=lambda n: headers.get(n, {"number": n}),
            candidate_receipts=lambda _: {},
        ), patch.object(delayed, "credits", side_effect=sides), patch.object(
            delayed, "rpc", side_effect=[f"0x{delayed.NAV_SCALE:064x}", nav or payload]
        ):
            return delayed.collect()

    def test_collect_rejects_credit_provider_disagreement(self):
        with self.assertRaisesRegex(ValueError, "providers disagree"):
            self.collect_with([[], [{"block": 1}]], {})

    def test_collect_rejects_unusable_historical_price(self):
        timestamp = next(delayed.targets())["timestamp"]
        for values in ((1, timestamp, 11_000_000), (0, 0, 11_000_000),
                       (0, timestamp + 1, 11_000_000), (0, timestamp, 0)):
            with self.subTest(values=values), self.assertRaisesRegex(ValueError, "unusable NAV"):
                self.collect_with([[], []], {}, nav="0x" + "".join(f"{word:064x}" for word in values))

    def test_collect_rejects_credit_at_or_after_cutoff(self):
        block = next(delayed.targets())["block"] + 1
        log = {"block": block, "block_hash": "pinned"}
        for timestamp in (delayed.CUTOFF, delayed.CUTOFF + 1):
            with self.subTest(timestamp=timestamp), self.assertRaisesRegex(ValueError, "time bounds"):
                self.collect_with([[log], [log]], {block: {"timestamp": timestamp, "hash": "pinned"}})

    def test_collect_excludes_same_block_credit_before_burn_index(self):
        burn = next(delayed.targets())
        block = burn["block"]
        early = {"block": block, "block_hash": "pinned",
                 "tx_index": burn["tx_index"] + 1, "log_index": burn["log_index"] - 1}
        later = {**early, "log_index": burn["log_index"] + 1}
        result = self.collect_with([[early, later], [early, later]],
                                   {block: {"timestamp": burn["timestamp"], "hash": "pinned"}})
        self.assertEqual(result["burns"][0]["credits"], [{**later, "timestamp": burn["timestamp"]}])

    def test_collect_rejects_finalized_tip_before_cutoff(self):
        from unittest.mock import patch

        with patch.object(delayed, "finalized_header", return_value={"timestamp": delayed.CUTOFF - 1, "number": 100}):
            with self.assertRaisesRegex(ValueError, "delayed search cutoff has not finalized"):
                delayed.collect()
