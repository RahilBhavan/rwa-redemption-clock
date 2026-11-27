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
