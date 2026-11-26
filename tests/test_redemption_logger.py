import copy
import json
import sqlite3
import unittest
from unittest.mock import patch

from scripts import redemption_logger as logger
from scripts.kill_test import EVIDENCE, OUSG, TRANSFER, ZERO, indexed


CASES = json.loads(EVIDENCE.read_text())
BLOCKS = {"version": 1, "chain_id": 1, "from_block": 1, "through_block": 7}
DATES = {"version": 1, "chain_id": 1, "from_timestamp": 120, "before_timestamp": 180}


def hash_for(number):
    return f"0x{number:064x}"


class Chain:
    def __init__(self):
        self.finalized = [7, 7]
        self.receipts = {}
        self.fail_range = None
        self.omit = {}
        self.header_override = {}
        for height, name in [(2, "ousg"), (3, "ousg-subscribe"), (6, "ustb-offchain")]:
            receipt = copy.deepcopy(CASES[name]["receipt"])
            receipt.update(block=height, block_hash=hash_for(height))
            self.receipts[receipt["hash"]] = receipt

    def raw_logs(self, receipt):
        provenance = {
            "blockNumber": hex(receipt["block"]), "blockHash": receipt["block_hash"],
            "transactionHash": receipt["hash"], "transactionIndex": hex(receipt["transaction_index"]),
        }
        return [
            {"address": log["address"], "topics": log["topics"], "data": log["data"],
             "logIndex": hex(log["index"]), "removed": False, **provenance}
            for log in receipt["logs"]
        ]

    def __call__(self, url, method, *args):
        provider = logger.PROVIDERS.index(url)
        if method == "eth_chainId":
            return "0x1"
        if method == "eth_getBlockByNumber":
            height = self.finalized[provider] if args[0] == "finalized" else int(args[0], 16)
            return {
                "number": hex(height), "hash": self.header_override.get((provider, height), hash_for(height)),
                "timestamp": hex(100 + 12 * height), "parentHash": hash_for(max(0, height - 1)),
            }
        if method == "eth_getLogs":
            query = args[0]
            first, last = (int(query[key], 16) for key in ("fromBlock", "toBlock"))
            if self.fail_range == first:
                raise ValueError("simulated RPC failure")
            logs = []
            for receipt in self.receipts.values():
                if not first <= receipt["block"] <= last:
                    continue
                logs.extend(log for log in self.raw_logs(receipt)
                            if log["address"] in query["address"]
                            and all(topic is None or topic == actual
                                    for topic, actual in zip(query["topics"], log["topics"]))
                            and (receipt["block"], int(log["logIndex"], 16)) not in self.omit.get(provider, []))
            return logs
        receipt = self.receipts[args[0]]
        fields = {
            "blockNumber": hex(receipt["block"]), "blockHash": receipt["block_hash"],
            "transactionIndex": hex(receipt["transaction_index"]), "from": receipt["from"], "to": receipt["to"],
        }
        if method == "eth_getTransactionReceipt":
            return {**fields, "transactionHash": args[0], "status": "0x1", "logs": self.raw_logs(receipt)}
        if method == "eth_getTransactionByHash":
            return {**fields, "hash": args[0], "input": receipt["input"]}
        raise AssertionError(method)


class LoggerTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.chain = Chain()
        mock = patch.object(logger, "rpc", side_effect=self.chain)
        mock.start()
        self.addCleanup(mock.stop)

    def test_resume_after_error_and_finalized_lag_without_duplicates(self):
        logger.bind_window(self.db, BLOCKS)
        self.chain.finalized = [7, 4]
        self.chain.fail_range = 3
        with self.assertRaisesRegex(ValueError, "simulated RPC failure"):
            logger.scan(self.db, BLOCKS, 2, 12)
        self.assertEqual(logger.report(self.db)["blocks_scanned"], 2)
        self.chain.fail_range = None
        status = logger.scan(self.db, BLOCKS, 2, 12)
        self.assertEqual(status["state"], "waiting_for_finality")
        self.assertEqual(status["next_block"], 5)
        self.chain.finalized = [7, 7]
        status = logger.scan(self.db, BLOCKS, 2, 1)
        self.assertEqual(status["state"], "batch_limit")
        self.assertEqual(status["next_block"], 7)
        self.assertEqual(logger.scan(self.db, BLOCKS, 2, 12)["state"], "complete")
        result = logger.report(self.db)
        self.assertEqual([(c["first"]["number"], c["last"]["number"]) for c in result["chunks"]],
                         [(1, 2), (3, 4), (5, 6), (7, 7)])
        self.assertEqual(result["funds"]["OUSG"],
                         dict(mints=1, burns=1, matched_burns=1, unmatched_burns=0, zero_to_zero=0))
        self.assertEqual(result["funds"]["USTB"]["unmatched_burns"], 1)
        self.assertIn("outside the two direct instant routes",
                      result["chunks"][2]["transactions"][0]["events"][0]["unmatched"])
        self.assertEqual(logger.scan(self.db, BLOCKS, 2, 12)["committed_chunks"], 0)
        self.assertEqual(logger.report(self.db), result)

    def test_date_boundaries_include_start_exclude_end_and_resume(self):
        logger.bind_window(self.db, DATES)
        self.chain.finalized = [1, 7]
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["state"], "waiting_for_start")
        self.chain.finalized = [4, 7]
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["state"], "waiting_for_finality")
        self.chain.finalized = [7, 7]
        status = logger.scan(self.db, DATES, 4, 12)
        self.assertEqual(status["state"], "complete")
        self.assertEqual(status["stop_block_exclusive"], 7)
        self.assertEqual(logger.report(self.db)["blocks_scanned"], 5)
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["committed_chunks"], 0)

    def test_date_boundary_at_exact_timestamp(self):
        window = {**DATES, "from_timestamp": 124, "before_timestamp": 172}
        logger.bind_window(self.db, window)
        self.assertEqual(logger.scan(self.db, window, 10, 1)["state"], "complete")
        chunk, = logger.report(self.db)["chunks"]
        self.assertEqual((chunk["first"]["number"], chunk["last"]["number"]), (2, 5))
        self.assertEqual(logger.report(self.db)["funds"]["USTB"]["burns"], 0)

    def test_provider_disagreement_does_not_commit_empty_coverage(self):
        logger.bind_window(self.db, BLOCKS)
        self.chain.omit[0] = [(2, 358)]
        with self.assertRaisesRegex(ValueError, "disagree on supply logs"):
            logger.scan(self.db, BLOCKS, 2, 12)
        self.assertIsNone(logger.checkpoint(self.db))

    def test_receipt_cross_check_catches_otherwise_agreed_missing_log(self):
        logger.bind_window(self.db, BLOCKS)
        receipt = self.chain.receipts[CASES["ousg"]["receipt"]["hash"]]
        burn = next(log for log in receipt["logs"] if log["index"] == 358)
        new_log = {**burn, "index": 366}
        receipt["logs"].append(new_log)
        self.chain.omit = {0: [(2, 366)], 1: [(2, 366)]}
        with self.assertRaisesRegex(ValueError, "receipt supply logs differ"):
            logger.scan(self.db, BLOCKS, 2, 12)
        self.assertIsNone(logger.checkpoint(self.db))

    def test_other_burn_in_matched_receipt_stays_unmatched(self):
        logger.bind_window(self.db, BLOCKS)
        receipt = self.chain.receipts[CASES["ousg"]["receipt"]["hash"]]
        receipt["logs"].append({
            "index": 366, "address": OUSG, "topics": [TRANSFER, indexed(receipt["from"]), indexed(ZERO)],
            "data": "0x" + "0" * 63 + "1",
        })
        logger.scan(self.db, BLOCKS, 2, 1)
        tx, = logger.report(self.db)["chunks"][0]["transactions"]
        self.assertEqual([event["log_index"] for event in tx["events"]], [358, 366])
        self.assertIn("payout", tx["events"][0])
        self.assertIn("unmatched", tx["events"][1])

    def test_checkpoint_disagreement_and_conflicting_scope_stop(self):
        logger.bind_window(self.db, BLOCKS)
        logger.scan(self.db, BLOCKS, 2, 1)
        self.chain.header_override[1, 2] = hash_for(100)
        with self.assertRaisesRegex(ValueError, "providers disagree on header"):
            logger.scan(self.db, BLOCKS, 2, 1)
        with self.assertRaisesRegex(ValueError, "different scan window"):
            logger.bind_window(self.db, DATES)
        self.assertEqual(logger.report(self.db)["blocks_scanned"], 2)

    def test_stale_writer_leaves_committed_progress_intact(self):
        logger.bind_window(self.db, BLOCKS)
        logger.scan(self.db, BLOCKS, 2, 1)
        chunk, = logger.report(self.db)["chunks"]
        with self.assertRaisesRegex(ValueError, "checkpoint advanced"):
            logger.commit_chunk(self.db, chunk, None)
        self.assertEqual(logger.report(self.db)["blocks_scanned"], 2)


if __name__ == "__main__":
    unittest.main()
