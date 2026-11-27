import copy
from contextlib import redirect_stderr
import io
import json
import unittest
from unittest.mock import patch

from scripts.kill_test import EVIDENCE, classify, indexed, main


CASES = json.loads(EVIDENCE.read_text())
OTHER = "0x" + "a" * 40


class KillTest(unittest.TestCase):
    def test_pinned_matches_count_distinct_funds(self):
        funds = set()
        for name in ("ousg", "ustb", "ustb-default", "ustb-routed"):
            with self.subTest(name=name):
                case = CASES[name]
                result = classify(case["receipt"])
                self.assertEqual(result, case["expected"])
                funds.add(result["fund"])
        self.assertEqual(funds, {"OUSG", "USTB"})

    def test_live_failure_exits_with_diagnostic(self):
        for failure, message in (
            ({"result": None}, "https://ethereum-rpc.publicnode.com eth_chainId: no RPC result"),
            (ValueError("https://ethereum-rpc.publicnode.com eth_chainId: HTTP 503"),
             "https://ethereum-rpc.publicnode.com eth_chainId: HTTP 503"),
        ):
            with self.subTest(message=message):
                stderr = io.StringIO()
                with patch("sys.argv", ["kill_test", "--live", "--case", "ousg"]), redirect_stderr(stderr):
                    with patch("scripts.kill_test.fetch_json") as fetch:
                        if isinstance(failure, Exception):
                            fetch.side_effect = failure
                        else:
                            fetch.return_value = failure
                        with self.assertRaises(SystemExit) as exit_:
                            main()
                self.assertEqual(exit_.exception.code, 1)
                self.assertIn(f"Verification failed: {message}", stderr.getvalue())

    def test_pinned_false_matches(self):
        for name in ("ustb-offchain", "ustb-sweep", "ousg-subscribe"):
            with self.subTest(name=name):
                case = CASES[name]
                with self.assertRaisesRegex(ValueError, case["rejected"]):
                    classify(case["receipt"])

    def test_equal_amount_funding_hops_do_not_replace_payout(self):
        receipt = copy.deepcopy(CASES["ousg"]["receipt"])
        receipt["logs"] = [log for log in receipt["logs"] if log["index"] != 364]
        with self.assertRaisesRegex(ValueError, "got 0"):
            classify(receipt)

    def test_same_amount_with_wrong_recipient_sender_or_token(self):
        for field in ("recipient", "sender", "token"):
            with self.subTest(field=field):
                receipt = copy.deepcopy(CASES["ustb"]["receipt"])
                payout = next(log for log in receipt["logs"] if log["index"] == 477)
                if field == "token":
                    payout["address"] = OTHER
                else:
                    payout["topics"][2 if field == "recipient" else 1] = indexed(OTHER)
                with self.assertRaisesRegex(ValueError, "got 0"):
                    classify(receipt)

    def test_explicit_recipient_can_differ_from_transaction_sender(self):
        receipt = copy.deepcopy(CASES["ustb"]["receipt"])
        receipt["input"] = receipt["input"][:10] + indexed(OTHER)[2:] + receipt["input"][74:]
        for log in receipt["logs"]:
            if log["index"] in (477, 480):
                log["topics"][2] = indexed(OTHER)
        result = classify(receipt)
        self.assertEqual(result["redeemer"], receipt["from"])
        self.assertEqual(result["recipient"], OTHER)

    def test_event_recipient_must_agree_with_calldata(self):
        receipt = copy.deepcopy(CASES["ustb"]["receipt"])
        receipt["logs"][-1]["topics"][2] = indexed(OTHER)
        with self.assertRaisesRegex(ValueError, "event recipient mismatch"):
            classify(receipt)

    def test_burn_with_wrong_share_amount_is_excluded(self):
        receipt = copy.deepcopy(CASES["ousg"]["receipt"])
        burn = next(log for log in receipt["logs"] if log["index"] == 358)
        burn["data"] = "0x" + "0" * 63 + "1"
        with self.assertRaisesRegex(ValueError, "got 0"):
            classify(receipt)

    def test_duplicate_payout_is_ambiguous(self):
        receipt = copy.deepcopy(CASES["ousg"]["receipt"])
        receipt["logs"][-1]["index"] += 1
        duplicate = copy.deepcopy(receipt["logs"][-2])
        duplicate["index"] += 1
        receipt["logs"].insert(-1, duplicate)
        with self.assertRaisesRegex(ValueError, "got 2"):
            classify(receipt)

    def test_failed_transaction_is_excluded(self):
        receipt = {**CASES["ousg"]["receipt"], "status": 0}
        with self.assertRaisesRegex(ValueError, "transaction failed"):
            classify(receipt)

    def test_routed_recipient_is_manager_counterparty(self):
        receipt = CASES["ustb-routed"]["receipt"]
        result = classify(receipt)
        self.assertEqual(result["route"], "routed")
        self.assertEqual(result["recipient"], "0x569d7dccbf6923350521ecbc28a555a500c4f0ec")
        self.assertNotIn(result["recipient"], (receipt["from"], receipt["to"]))
        self.assertNotIn("beneficiary", result)

    def test_routed_requires_authentic_event_and_every_exact_leg(self):
        for index in (275, 276, 277, 278, 279):
            with self.subTest(index=index):
                receipt = copy.deepcopy(CASES["ustb-routed"]["receipt"])
                log = next(log for log in receipt["logs"] if log["index"] == index)
                log["address"] = OTHER
                with self.assertRaises(ValueError):
                    classify(receipt)

    def test_routed_fails_closed_with_extra_manager_legs(self):
        for index in (275, 276, 277, 278, 279):
            with self.subTest(index=index):
                receipt = copy.deepcopy(CASES["ustb-routed"]["receipt"])
                clone = copy.deepcopy(next(log for log in receipt["logs"] if log["index"] == index))
                clone["index"] = 284
                clone["data"] = clone["data"][:-1] + ("2" if clone["data"].endswith("1") else "1")
                receipt["logs"].append(clone)
                with self.assertRaisesRegex(ValueError, "ambiguous USTB manager legs|got 2"):
                    classify(receipt)

    def test_routed_rejects_burn_before_payout(self):
        receipt = copy.deepcopy(CASES["ustb-routed"]["receipt"])
        pay, burn = (log for log in receipt["logs"] if log["index"] in (276, 277))
        pay["index"], burn["index"] = burn["index"], pay["index"]
        receipt["logs"].sort(key=lambda log: log["index"])
        with self.assertRaisesRegex(ValueError, "route log sequence mismatch"):
            classify(receipt)


if __name__ == "__main__":
    unittest.main()
