import copy
import json
import sqlite3
import unittest
from unittest.mock import patch

from scripts import redemption_logger as logger
from scripts.kill_test import EVIDENCE, OUSG, TRANSFER, ZERO, indexed


CASES = json.loads(EVIDENCE.read_text())
BLOCKS = {"version": logger.SCHEMA_VERSION, "chain_id": 1, "from_block": 1, "through_block": 7}
DATES = {"version": logger.SCHEMA_VERSION, "chain_id": 1, "from_timestamp": 120, "before_timestamp": 180}


def hash_for(number):
    return f"0x{number:064x}"


class Chain:
    def __init__(self):
        self.providers = (logger.PUBLICNODE, logger.BLOCKPI)
        self.reads = {}
        self.finalized = [7, 7]
        self.receipts = {}
        self.fail_range = None
        self.omit = {}
        self.header_override = {}
        self.timestamps = {}
        self.status = {}
        self.removed = False
        self.chain_id = "0x1"
        for height, name in [(2, "ousg"), (3, "ousg-subscribe"), (6, "ustb-offchain")]:
            receipt = copy.deepcopy(CASES[name]["receipt"])
            receipt.update(block=height, block_hash=hash_for(height))
            self.receipts[receipt["hash"]] = receipt

    def raw_logs(self, receipt, removed=False):
        provenance = {
            "blockNumber": hex(receipt["block"]), "blockHash": receipt["block_hash"],
            "transactionHash": receipt["hash"], "transactionIndex": hex(receipt["transaction_index"]),
        }
        return [
            {"address": log["address"], "topics": log["topics"], "data": log["data"],
             "logIndex": hex(log["index"]), "removed": removed, **provenance}
            for log in receipt["logs"]
        ]

    def __call__(self, url, method, *args):
        provider = self.providers.index(url)
        self.reads.setdefault(method, set()).add(url)
        if method == "eth_chainId":
            return self.chain_id
        if method == "eth_getBlockByNumber":
            height = self.finalized[provider] if args[0] == "finalized" else int(args[0], 16)
            return {
                "number": hex(height), "hash": self.header_override.get((provider, height), hash_for(height)),
                "timestamp": hex(self.timestamps.get(height, 100 + 12 * height)), "parentHash": hash_for(max(0, height - 1)),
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
                logs.extend(log for log in self.raw_logs(receipt, self.removed)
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
            return {**fields, "transactionHash": args[0], "status": self.status.get(args[0], "0x1"), "logs": self.raw_logs(receipt)}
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
        self.assertFalse(logger.report(self.db)["coverage"]["complete"])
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
                         dict(mints=1, burns=1, matched_burns=1, unmatched_burns=0, zero_to_zero=0,
                              burn_buckets={"matched_direct": 1}))
        self.assertEqual(result["funds"]["USTB"]["unmatched_burns"], 1)
        self.assertEqual(result["funds"]["USTB"]["burn_buckets"], {"standalone_offchain_redeem": 1})
        self.assertTrue(result["coverage"]["complete"])
        self.assertEqual(logger.scan(self.db, BLOCKS, 2, 12)["committed_chunks"], 0)
        self.assertEqual(logger.report(self.db), result)

    def test_date_boundaries_include_start_exclude_end_and_resume(self):
        self.chain.providers = (logger.PUBLICNODE, logger.DRPC)
        logger.bind_window(self.db, DATES)
        self.chain.finalized = [1, 7]
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["state"], "waiting_for_start")
        self.chain.finalized = [4, 7]
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["state"], "waiting_for_finality")
        self.assertFalse(logger.report(self.db)["coverage"]["complete"])
        self.chain.finalized = [7, 7]
        self.assertEqual(logger.scan(self.db, DATES, 1, 1)["state"], "batch_limit")
        partial = logger.report(self.db)["coverage"]
        self.assertEqual(partial["stop_block_exclusive"], 7)
        self.assertFalse(partial["complete"])
        status = logger.scan(self.db, DATES, 4, 12)
        self.assertEqual(status["state"], "complete")
        self.assertEqual(status["stop_block_exclusive"], 7)
        self.assertEqual(logger.report(self.db)["blocks_scanned"], 5)
        coverage = logger.report(self.db)["coverage"]
        self.assertTrue(coverage["complete"])
        self.assertEqual(coverage["date_stop"]["previous"], coverage["last"])
        self.assertEqual(logger.scan(self.db, DATES, 4, 12)["committed_chunks"], 0)

        for method in ("eth_chainId", "eth_getBlockByNumber", "eth_getLogs"):
            self.assertEqual(self.chain.reads[method], {logger.PUBLICNODE, logger.DRPC})
        for method in ("eth_getTransactionReceipt", "eth_getTransactionByHash"):
            self.assertEqual(self.chain.reads[method], {logger.PUBLICNODE})

    def test_date_boundary_at_exact_timestamp(self):
        self.chain.providers = (logger.PUBLICNODE, logger.DRPC)
        window = {**DATES, "from_timestamp": 124, "before_timestamp": 172}
        logger.bind_window(self.db, window)
        self.assertEqual(logger.scan(self.db, window, 10, 1)["state"], "complete")
        chunk, = logger.report(self.db)["chunks"]
        self.assertEqual((chunk["first"]["number"], chunk["last"]["number"]), (2, 5))
        self.assertEqual(logger.report(self.db)["funds"]["USTB"]["burns"], 0)

    def test_first_block_at_or_after_a_timestamp_requires_the_boundary_to_be_reached(self):
        # Block n has timestamp 100 + 12n in the fixture.
        exact = logger.first_at_or_after(124, 1, 7)
        self.assertEqual((exact["header"]["number"], exact["previous"]["number"]), (2, 1))
        later = logger.first_at_or_after(125, 1, 7)
        self.assertEqual(later["header"]["number"], 3)
        with self.assertRaisesRegex(ValueError, "invalid date boundary"):
            logger.first_at_or_after(100 + 12 * 7 + 1, 1, 7)
        self.chain.header_override[(0, 2)] = hash_for(99)
        with self.assertRaises(ValueError):
            logger.first_at_or_after(124, 1, 7)

    def test_the_block_before_a_date_boundary_must_be_strictly_earlier(self):
        self.assertEqual(logger.first_at_or_after(124, 2, 7)["previous"]["number"], 1)
        self.chain.timestamps[1] = 124
        with self.assertRaisesRegex(ValueError, "invalid parent at date boundary"):
            logger.first_at_or_after(124, 2, 7)

    def test_stored_date_stop_must_match_a_later_record(self):
        logger.bind_window(self.db, DATES)
        stop = {"header": {"number": 7}, "previous": {"number": 6}}
        logger.record_date_stop(self.db, stop)
        logger.record_date_stop(self.db, stop)
        self.assertEqual(logger.read_date_stop(self.db), stop)
        with self.assertRaisesRegex(ValueError, "stored exclusive date boundary differs"):
            logger.record_date_stop(self.db, {"header": {"number": 8}, "previous": {"number": 7}})

    def test_failed_transaction_receipt_is_rejected(self):
        logger.bind_window(self.db, BLOCKS)
        self.chain.status[CASES["ousg"]["receipt"]["hash"]] = "0x0"
        with self.assertRaisesRegex(ValueError, "invalid supply event transaction"):
            logger.scan(self.db, BLOCKS, 2, 12)
        self.assertIsNone(logger.checkpoint(self.db))

    def test_removed_log_from_a_reorg_is_rejected(self):
        logger.bind_window(self.db, BLOCKS)
        self.chain.removed = True
        with self.assertRaisesRegex(ValueError, "invalid or duplicate range log"):
            logger.scan(self.db, BLOCKS, 2, 12)
        self.assertIsNone(logger.checkpoint(self.db))

    def test_wrong_chain_id_is_rejected_before_any_read(self):
        logger.bind_window(self.db, BLOCKS)
        self.chain.chain_id = "0x5"
        with self.assertRaisesRegex(ValueError, "expected Ethereum mainnet"):
            logger.scan(self.db, BLOCKS, 2, 12)
        with self.assertRaisesRegex(ValueError, "expected Ethereum mainnet"):
            logger.finalized_header()
        self.assertIsNone(logger.checkpoint(self.db))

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

    def test_legacy_database_is_preserved(self):
        self.db.execute("CREATE TABLE scope (id INTEGER PRIMARY KEY, config TEXT NOT NULL)")
        legacy = (1, json.dumps({**BLOCKS, "version": 1}))
        self.db.execute("INSERT INTO scope VALUES (?, ?)", legacy)
        self.db.commit()
        with self.assertRaisesRegex(ValueError, "use a fresh v2 database"):
            logger.report(self.db)
        with self.assertRaisesRegex(ValueError, "use a fresh v2 database"):
            logger.bind_window(self.db, BLOCKS)
        self.assertEqual(self.db.execute("SELECT * FROM scope").fetchone(), legacy)
        self.assertEqual(self.db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall(),
                         [("scope",)])

    def test_date_window_with_no_blocks_can_complete(self):
        self.chain.providers = (logger.PUBLICNODE, logger.DRPC)
        window = {**DATES, "from_timestamp": 101, "before_timestamp": 111}
        logger.bind_window(self.db, window)
        self.assertEqual(logger.scan(self.db, window, 10, 1)["state"], "complete")
        report = logger.report(self.db)
        self.assertEqual(report["blocks_scanned"], 0)
        self.assertTrue(report["coverage"]["complete"])

    def test_standalone_marker_does_not_identify_transfer_to_book_entry_as_redemption(self):
        receipt = copy.deepcopy(CASES["ustb-offchain"]["receipt"])
        burn = logger.supply_event(receipt["logs"][0])
        receipt["input"] = "0xa9059cbb" + indexed(receipt["to"])[2:] + receipt["input"][10:]
        self.assertEqual(logger.burn_bucket(burn, receipt), "book_entry")
        receipt["to"] = receipt["from"]
        self.assertEqual(logger.burn_bucket(burn, receipt), "offchain_redeem_or_book_entry")

    def test_nonadjacent_marker_is_unclassified(self):
        receipt = copy.deepcopy(CASES["ustb-offchain"]["receipt"])
        burn, marker = receipt["logs"]
        event = logger.supply_event(burn)
        self.assertEqual(logger.burn_bucket(event, receipt), "standalone_offchain_redeem")
        marker["index"] += 1
        self.assertEqual(logger.burn_bucket(event, receipt), "unclassified_burn")

    def test_bridge_and_admin_markers_classify_supply_change(self):
        receipt = copy.deepcopy(CASES["ustb-offchain"]["receipt"])
        burn_log, marker = receipt["logs"]
        burn = logger.supply_event(burn_log)
        marker["topics"][0] = logger.ADMIN_BURN
        self.assertEqual(logger.burn_bucket(burn, receipt), "admin_burn")
        burner = indexed(burn["from"])
        marker["topics"] = [logger.BRIDGE, burner, indexed(ZERO)]
        for chain_id, bucket in ((0, "book_entry"), (137, "bridge")):
            with self.subTest(chain_id=chain_id):
                marker["data"] = burner + f"{burn['shares_raw']:064x}{128:064x}{chain_id:064x}{0:064x}"
                self.assertEqual(logger.burn_bucket(burn, receipt), bucket)

    def test_scan_records_routed_manager_recipient(self):
        receipt = copy.deepcopy(CASES["ustb-routed"]["receipt"])
        receipt.update(block=7, block_hash=hash_for(7))
        self.chain.receipts[receipt["hash"]] = receipt
        logger.bind_window(self.db, BLOCKS)
        logger.scan(self.db, BLOCKS, 7, 1)
        report = logger.report(self.db)
        transaction = report["chunks"][0]["transactions"][-1]
        event, = transaction["events"]
        self.assertEqual(event["burn_bucket"], "matched_routed")
        self.assertEqual(event["payout"]["recipient"], CASES["ustb-routed"]["expected"]["recipient"])
        self.assertEqual(report["funds"]["USTB"]["burn_buckets"],
                         {"matched_routed": 1, "standalone_offchain_redeem": 1})

    def test_zero_to_zero_transfer_not_classified_as_burn(self):
        zero_log = {
            "index": 0, "address": OUSG,
            "topics": [TRANSFER, indexed(ZERO), indexed(ZERO)],
            "data": f"0x{0:064x}",
        }
        event = logger.supply_event(zero_log)
        self.assertEqual(event["kind"], "zero_to_zero")
        receipt = copy.deepcopy(CASES["ousg"]["receipt"])
        receipt.update(block=4, block_hash=hash_for(4), hash=hash_for(404), logs=[zero_log])
        self.chain.receipts[receipt["hash"]] = receipt
        logger.bind_window(self.db, BLOCKS)
        logger.scan(self.db, BLOCKS, 7, 1)
        counts = logger.report(self.db)["funds"]["OUSG"]
        self.assertEqual((counts["zero_to_zero"], counts["burns"], counts["mints"]), (1, 1, 1))

    def test_finalized_header_changed_rejected(self):
        base_call = self.chain

        def diverging_finalized(url, method, *args):
            result = base_call(url, method, *args)
            if method == "eth_getBlockByNumber" and args[0] == "finalized" and url == logger.PROVIDERS[1]:
                return {**result, "hash": "0x" + "ee" * 32}
            return result

        with patch.object(logger, "rpc", side_effect=diverging_finalized):
            with self.assertRaisesRegex(ValueError, "finalized header changed"):
                logger.finalized_header()

    def test_receipt_with_out_of_order_or_duplicate_log_indices_rejected(self):
        receipt = copy.deepcopy(CASES["ustb-offchain"]["receipt"])
        receipt.update(block=6, block_hash=hash_for(6))
        block = {"number": 6, "hash": hash_for(6), "timestamp": 100 + 12 * 6}
        for label, bad_logs in (
            ("out_of_order", list(reversed(receipt["logs"]))),
            ("duplicate", [receipt["logs"][0], copy.deepcopy(receipt["logs"][0])]),
        ):
            with self.subTest(label=label):
                self.chain.receipts[receipt["hash"]] = {**receipt, "logs": bad_logs}
                with self.assertRaisesRegex(ValueError, "invalid receipt log order"):
                    logger.read_receipt(receipt["hash"], block)

    def test_collect_rejects_chunk_not_extending_checkpoint(self):
        with self.assertRaisesRegex(ValueError, "chunk does not extend checkpoint"):
            logger.collect(2, 2, {"hash": "0x" + "ff" * 32})


if __name__ == "__main__":
    unittest.main()
