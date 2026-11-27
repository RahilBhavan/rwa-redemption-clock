import subprocess
import unittest
from unittest.mock import patch

from scripts.kill_test import DRPC, LogRangeLimit, rpc


def response(status, content='{"result":"0x1"}', exit_code=0):
    return subprocess.CompletedProcess([], exit_code, f"{content}\n{status}", "secret stderr")


class PublicReadsTest(unittest.TestCase):
    def test_drpc_result_cap_is_distinct_from_other_invalid_params(self):
        cap = response(200, '{"error":{"code":-32602,"message":"query exceeds max results 20000, retry with the range 1-20"}}')
        with patch("subprocess.run", return_value=cap):
            with self.assertRaises(LogRangeLimit):
                rpc(DRPC, "eth_getLogs")
        bad_filter = response(200, '{"error":{"code":-32602,"message":"invalid address"}}')
        with patch("subprocess.run", return_value=bad_filter):
            with self.assertRaises(ValueError) as error:
                rpc(DRPC, "eth_getLogs")
            self.assertNotIsInstance(error.exception, LogRangeLimit)

    def test_one_retry_on_5xx(self):
        with patch("subprocess.run", side_effect=[response(500), response(200)]) as run:
            self.assertEqual(rpc(DRPC, "eth_chainId"), "0x1")
        self.assertEqual(run.call_count, 2)
        with patch("subprocess.run", side_effect=[response(502), response(503)]) as run:
            with self.assertRaisesRegex(ValueError, r"eth.drpc.org eth_chainId: HTTP 503"):
                rpc(DRPC, "eth_chainId")
        self.assertEqual(run.call_count, 2)

    def test_non_5xx_errors_do_not_retry_or_leak_inputs(self):
        for reply, name in (
            (response(403), "HTTP 403"),
            (response(408), "HTTP 408"),
            (response(429), "HTTP 429"),
            (response(200, '{"error":{"message":"secret response"}}'), "no RPC result"),
            (response(200, "secret response"), "invalid JSON"),
            (response(0, exit_code=28), "curl exit 28"),
        ):
            with self.subTest(name=name), patch("subprocess.run", return_value=reply) as run:
                with self.assertRaises(ValueError) as raised:
                    rpc("https://fixture:placeholder@example.invalid/test?token=placeholder", "eth_call", "secret params")
                self.assertEqual(str(raised.exception), f"https://example.invalid eth_call: {name}")
                self.assertEqual(run.call_count, 1)
                self.assertNotIn("secret params", str(run.call_args.args))
