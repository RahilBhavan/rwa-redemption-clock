import copy
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import unittest
from unittest.mock import patch

from scripts import verify_ustb_range as audit


class UstbRangeTest(unittest.TestCase):
    def test_offline_cli_replays_both_windows_without_rpc(self):
        output = io.StringIO()
        with patch("sys.argv", ["audit", "--window", "all", "--offline"]), redirect_stdout(output):
            with patch.object(audit, "rpc", side_effect=AssertionError("offline read attempted")):
                audit.main()
        selected, neutral = json.loads(output.getvalue())
        self.assertEqual((selected["burn_logs"], selected["total_shares_raw"]), (16, 94956235300))
        self.assertEqual((neutral["burn_logs"], neutral["total_shares_raw"]), (22, 2400975616970))
        self.assertEqual(neutral["buckets"]["matched_routed"]["shares_raw"], 92531232288)
        self.assertEqual(neutral["buckets"]["matched_direct"]["burn_logs"], 1)

    def test_pinned_logs_and_receipts_reconstruct_both_pins(self):
        for window, bounds in audit.WINDOWS.items():
            with self.subTest(window=window):
                fixture = audit.inputs(window)
                self.assertEqual(audit.summarize(fixture["logs"], fixture["receipts"], *bounds), audit.pin(window))

    def test_removed_range_log_or_receipt_log_fails(self):
        fixture = audit.inputs("selected")
        bounds = audit.WINDOWS["selected"]
        logs, receipts = fixture["logs"], fixture["receipts"]
        with self.assertRaisesRegex(ValueError, "receipt and range burn logs differ"):
            audit.summarize(logs[1:], receipts, *bounds)

        receipt = receipts[logs[0]["transactionHash"]]
        index = int(logs[0]["logIndex"], 16)
        receipt["logs"] = [log for log in receipt["logs"] if log["index"] != index]
        with self.assertRaisesRegex(ValueError, "range log missing from receipts"):
            audit.summarize(logs, receipts, *bounds)

    def test_live_disagreement_exits_without_a_summary(self):
        fixture = audit.inputs("selected")
        stderr, stdout = io.StringIO(), io.StringIO()
        first, last = audit.WINDOWS["selected"]
        with patch("sys.argv", ["audit"]), redirect_stderr(stderr), redirect_stdout(stdout):
            with patch.multiple(audit, finalized_header=lambda: {"number": last},
                                agreed_header=lambda n: fixture["boundaries"][int(n == last)],
                                verify_runtime=lambda *_: None):
                with patch.object(audit, "burn_logs", side_effect=[fixture["logs"], fixture["logs"][1:]]):
                    with self.assertRaises(SystemExit) as exit_:
                        audit.main()
        self.assertEqual(exit_.exception.code, 1)
        self.assertIn("Verification failed: USTB range log providers disagree", stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")

    def test_wrong_receipt_block_hash_fails(self):
        fixture = audit.inputs("neutral")
        logs = copy.deepcopy(fixture["logs"])
        logs[0]["blockHash"] = "0x" + "00" * 32
        with self.assertRaisesRegex(ValueError, "invalid burn provenance"):
            audit.summarize(logs, fixture["receipts"], *audit.WINDOWS["neutral"])

    def test_failed_or_removed_burn_provenance_fails(self):
        fixture = audit.inputs("neutral")
        bounds = audit.WINDOWS["neutral"]
        logs = copy.deepcopy(fixture["logs"])
        logs[0]["removed"] = True
        with self.assertRaisesRegex(ValueError, "invalid burn provenance"):
            audit.summarize(logs, fixture["receipts"], *bounds)
        receipts = copy.deepcopy(fixture["receipts"])
        receipts[fixture["logs"][0]["transactionHash"]]["status"] = 0
        with self.assertRaisesRegex(ValueError, "invalid burn provenance"):
            audit.summarize(fixture["logs"], receipts, *bounds)

    def test_wrong_chain_id_is_rejected(self):
        with patch.object(audit, "rpc", return_value="0x5") as read:
            with self.assertRaisesRegex(ValueError, "expected Ethereum mainnet"):
                audit.burn_logs(audit.PROVIDERS[0], 1, 2)
            with self.assertRaisesRegex(ValueError, "expected Ethereum mainnet"):
                audit.read_receipts([])
        self.assertEqual(read.call_count, 2)

    def test_range_past_the_finalized_head_is_rejected_live(self):
        first, last = audit.WINDOWS["selected"]
        for head, message in ((last - 1, "USTB range extends past finality"), (last, None)):
            with self.subTest(head=head):
                with patch.object(audit, "finalized_header", return_value={"number": head}), \
                     patch.object(audit, "agreed_header", side_effect=ValueError("past the finality guard")):
                    with self.assertRaisesRegex(ValueError, message or "past the finality guard"):
                        audit.verify("selected", offline=False)
