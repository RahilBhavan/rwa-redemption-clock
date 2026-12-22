import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch

from scripts import backfill_gap as backfill
from scripts import redemption_logger as logger
from scripts.kill_test import RetryableRead
from tests.test_redemption_logger import BLOCKS, DATES, Chain


class BackfillTest(unittest.TestCase):
    def setUp(self):
        self.chain = Chain()
        self.db = self.enterContext(closing(sqlite3.connect(":memory:")))

    def seed(self):
        """Store one block the normal way, then leave the rest as a gap."""
        logger.bind_window(self.db, DATES)
        self.chain.providers = logger.DATE_PROVIDERS
        with patch.object(logger, "rpc", self.chain):
            logger.scan(self.db, DATES, 1, 1)
        self.chain.reads.clear()
        self.chain.providers = backfill.ARCHIVE_PROVIDERS

    def test_gap_closes_from_archive_readers_only(self):
        self.seed()
        with patch.object(logger, "rpc", self.chain), patch("builtins.print"):
            self.assertEqual(backfill.backfill(self.db, 60, 2)["state"], "complete")
        self.assertTrue(logger.report(self.db)["coverage"]["complete"])
        used = set().union(*self.chain.reads.values())
        self.assertEqual(used, set(backfill.ARCHIVE_PROVIDERS))
        self.assertNotIn(logger.PUBLICNODE, used)
        self.assertEqual(self.chain.reads["eth_getTransactionReceipt"], {logger.DRPC})

    def test_archive_disagreement_stops_without_storing_the_chunk(self):
        self.seed()
        before = logger.checkpoint(self.db)
        self.chain.header_override[1, before["number"] + 1] = "0x" + "f" * 64
        with patch.object(logger, "rpc", self.chain), patch("builtins.print"):
            with self.assertRaisesRegex(ValueError, "providers disagree on header"):
                backfill.backfill(self.db, 60, 2)
        self.assertEqual(logger.checkpoint(self.db), before)

    def test_block_window_and_empty_database_are_refused(self):
        logger.bind_window(self.db, BLOCKS)
        with self.assertRaisesRegex(ValueError, "date-window"):
            backfill.backfill(self.db, 60, 2)
        with closing(sqlite3.connect(":memory:")) as empty:
            logger.bind_window(empty, DATES)
            with self.assertRaisesRegex(ValueError, "stored coverage"):
                backfill.backfill(empty, 60, 2)

    def test_only_rate_limits_are_retried_and_nodies_is_paced(self):
        waits, replies = [], [RetryableRead("HTTP 429"), "0x1", "0x2"]

        def read(*_):
            reply = replies.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply

        paced = backfill.patient(read, 1, waits.append, lambda: 0)
        self.assertEqual(paced(backfill.NODIES, "eth_chainId"), "0x1")
        self.assertEqual(waits, [5, 1.3])
        self.assertEqual(paced(logger.DRPC, "eth_chainId"), "0x2")
        self.assertEqual(waits, [5, 1.3])
        replies[:] = [ValueError("providers disagree")]
        with self.assertRaisesRegex(ValueError, "providers disagree"):
            paced(logger.DRPC, "eth_chainId")
        replies[:] = [RetryableRead("HTTP 429")] * (len(backfill.WAITS) + 1)
        with self.assertRaises(RetryableRead):
            paced(logger.DRPC, "eth_chainId")
        self.assertEqual(replies, [])


if __name__ == "__main__":
    unittest.main()
