"""Pin the amount-collision numbers quoted in the README, RESULTS and drafts, and the rules behind them."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import amount_collisions as collisions
from scripts import verify_redemption_study as study

PAYEE, FORWARD, MINTER, BURNER = ("0x" + c * 40 for c in "pfmb")


def log(tx, sender, recipient):
    return {"block": 2 if sender == PAYEE else 1, "tx": tx, "log_index": 0, "sender": sender, "recipient": recipient}


def pair(block, candidates, credit):
    return {"burn_block": block, "gross_numerator": 100_000 * 10**12 + 5 * 10**3,
            "after_candidates": candidates, "credit": credit}


class Rules(unittest.TestCase):
    def test_credit_onward_and_unrelated_transfers_are_separated(self):
        credit = log("c", MINTER, PAYEE) | {"recipient": PAYEE}
        onward = log("o", PAYEE, FORWARD)
        stranger = log("s", MINTER, "0x" + "9" * 40)
        pairs = [pair(1, [credit, onward], credit), pair(2, [credit, stranger, stranger | {"tx": "t"}], credit),
                 pair(3, [credit, onward | {"tx": "q"}], credit)]
        forward, rows = collisions.classify_candidates(pairs)
        self.assertEqual(forward, FORWARD)
        self.assertEqual([(r["onward_to_forward_address"], r["unrelated"]) for r in rows], [(1, 0), (0, 2), (1, 0)])
        self.assertEqual(rows[0]["gross_usdc"], "100000.00")

    def test_a_transfer_to_the_forward_address_from_anyone_else_is_unrelated(self):
        credit = log("c", MINTER, PAYEE)
        pairs = [pair(1, [credit, log("o", PAYEE, FORWARD)], credit),
                 pair(2, [credit, log("x", MINTER, FORWARD) | {"block": 3}], credit),
                 pair(3, [credit, log("o2", PAYEE, FORWARD)], credit)]
        _, rows = collisions.classify_candidates(pairs)
        self.assertEqual([(r["onward_to_forward_address"], r["unrelated"]) for r in rows], [(1, 0), (0, 1), (1, 0)])

    def test_forward_address_is_the_most_frequent_onward_recipient(self):
        other = "0x" + "e" * 40
        credit = log("c", MINTER, PAYEE)
        pairs = [pair(1, [credit, log("o1", PAYEE, other)], credit),
                 pair(2, [credit, log("o2", PAYEE, FORWARD), log("o3", PAYEE, FORWARD)], credit),
                 pair(3, [credit, log("o4", PAYEE, other),log("o5", PAYEE, other)], credit)]
        forward, rows = collisions.classify_candidates(pairs)
        self.assertEqual(forward, other)
        self.assertEqual([(r["onward_to_forward_address"], r["unrelated"]) for r in rows], [(1, 0), (0, 2), (2, 0)])

    def test_mean_unrelated_per_collided_burn_is_rounded_to_one_decimal(self):
        credit = log("c", MINTER, PAYEE)
        strangers = lambda n: [log(f"s{i}", MINTER, "0x" + "9" * 40) for i in range(n)]
        report = {"standalone": {"chance_hits": {"placebo_windows": 1, "placebo_hits": 0, "mean_hits_per_window": "0"},
                                 "amount_only_unique": 0},
                  "pairs": [pair(1, [credit, *strangers(1)], credit), pair(2, [credit, *strangers(2)], credit),
                            pair(3, [credit], credit)]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pin.json"
            path.write_text(json.dumps({"burns": []}))
            summary = collisions.summarize(report, path)
        self.assertEqual(summary["unrelated_mean_per_window_on_those_burns"], "1.5")
        self.assertEqual(summary["unrelated_mean_per_window_all_burns"], "1.000")

    def test_an_unpaired_burn_counts_every_in_band_transfer_as_unrelated(self):
        _, rows = collisions.classify_candidates([pair(1, [log("a", MINTER, PAYEE)], None)])
        self.assertEqual((rows[0]["route_credit"], rows[0]["unrelated"]), (False, 1))

    def test_same_wallet_control_counts_only_substantive_credits_once(self):
        credit = {"tx": "a", "log_index": 1, "block": 5, "sender": FORWARD, "usdc_raw": 2_000_000}
        dust = {"tx": "d", "log_index": 2, "block": 6, "sender": MINTER, "usdc_raw": 100}
        one_usdc = {"tx": "e", "log_index": 3, "block": 7, "sender": FORWARD, "usdc_raw": collisions.SUBSTANTIVE_RAW}
        pin = {"burns": [{"credits": [credit, dust, one_usdc]}, {"credits": [credit, dust]}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pin.json"
            path.write_text(json.dumps(pin))
            result = collisions.burner_credits_from_forward(FORWARD, path)
        self.assertEqual((result["substantive_credits"], result["from_forward_address"]), (1, 1))
        self.assertEqual(result["usdc"], ["2.00"])


    def test_credit_timing_is_the_signed_block_distance_to_the_nearest_onward_transfer(self):
        credits = [{"tx": t, "log_index": 0, "block": b, "sender": FORWARD, "usdc_raw": 2_000_000}
                   for t, b in (("a", 100), ("b", 200), ("c", 300))]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pin.json"
            path.write_text(json.dumps({"burns": [{"credits": credits}]}))
            result = collisions.burner_credits_from_forward(FORWARD, path, onward=[90, 205, 400])
            self.assertEqual(result["blocks_to_nearest_onward"], [-10, 5, -95])
            self.assertEqual(collisions.burner_credits_from_forward(FORWARD, path)["blocks_to_nearest_onward"],
                             [None, None, None])

    def test_onward_blocks_lists_each_payee_to_forward_transfer_once(self):
        credit = log("c", MINTER, PAYEE) | {"block": 1}
        onward = log("o", PAYEE, FORWARD) | {"block": 7}
        pairs = [pair(1, [credit, onward, log("x", MINTER, FORWARD) | {"block": 3} | {"block": 8}], credit),
                 pair(2, [credit, onward], credit)]
        self.assertEqual(collisions.onward_blocks(pairs, FORWARD), [7])


class PinnedNumbers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with redirect_stdout(io.StringIO()), patch.object(study, "rpc", side_effect=AssertionError("live read")):
            cls.summary = collisions.summarize(study.report(study.read_pin()))

    def test_placebo_and_real_collisions(self):
        s = self.summary
        self.assertEqual(s["placebo"], {"windows": 96, "hits": 4, "mean_hits_per_window": "0.041667"})
        self.assertEqual((s["burns"], s["paired"], s["in_band_after_burn"]), (24, 24, 99))
        self.assertEqual((s["onward_to_forward_address"], s["burns_with_an_onward_transfer"]), (18, 18))
        self.assertEqual(s["unrelated_in_band"], 57)
        self.assertEqual((s["burns_with_no_unrelated_in_band"], s["burns_with_unrelated_in_band"]), (20, 4))
        self.assertEqual(s["only_in_band_transfer_burns"], 4)
        self.assertEqual(s["unrelated_mean_per_window_all_burns"], "2.375")
        self.assertEqual([(b["gross_usdc"], b["unrelated"]) for b in s["collided_burns"]],
                         [("100000.00", 33), ("115004.26", 2), ("250000.00", 10), ("200000.02", 12)])

    def test_mean_unrelated_on_collided_burns_is_pinned(self):
        self.assertEqual(self.summary["unrelated_mean_per_window_on_those_burns"], "14.2")

    def test_forward_address_also_sent_usdc_to_the_burning_wallet(self):
        s = self.summary
        self.assertEqual(s["forward_address"], "0x0fc356edfbe4248b5dc8dbb84355da39de391034")
        self.assertEqual(s["same_wallet_control"]["substantive_credits"], 4)
        self.assertEqual(s["same_wallet_control"]["from_forward_address"], 4)
        self.assertEqual(s["same_wallet_control"]["senders"], [s["forward_address"]])
        self.assertEqual(s["same_wallet_control"]["usdc"], ["581319.70", "50164.74", "120248.22", "752244.73"])
        self.assertEqual(s["same_wallet_control"]["blocks_to_nearest_onward"], [253, -1374, -92, 322])


if __name__ == "__main__":
    unittest.main()
