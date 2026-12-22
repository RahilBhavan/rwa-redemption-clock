"""Close a gap in the year-end capture from two archive readers when PublicNode refuses the blocks.

dRPC supplies receipts. dRPC and Nodies must agree on headers, finality and logs, as in the normal scan."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import time

from scripts import redemption_logger as logger
from scripts.kill_test import DRPC, RetryableRead

NODIES = "https://eth-pokt.nodies.app"
ARCHIVE_PROVIDERS = (DRPC, NODIES)
WAITS = (5, 10, 20, 40, 80)


def patient(read, gap, sleep=time.sleep, clock=time.monotonic):
    """Space Nodies reads by gap seconds and retry only rate limits and timeouts."""
    state = {"gap": gap, "last": None}

    def paced(url, method, *params):
        for wait in (*WAITS, None):
            if url == NODIES:
                if state["last"] is not None:
                    sleep(max(0, state["last"] + state["gap"] - clock()))
                state["last"] = clock()
            try:
                return read(url, method, *params)
            except RetryableRead:
                if wait is None:
                    raise
                state["gap"] = min(state["gap"] * 1.3, 5)
                sleep(wait)
    return paced


def backfill(db, seconds, chunk_size, clock=time.monotonic):
    """Append to an existing date-window database until it reaches finality or the time budget ends."""
    window = logger.read_window(db)
    logger.require("from_timestamp" in window, "backfill needs a date-window database")
    logger.require(logger.checkpoint(db) is not None, "backfill needs a database with stored coverage")
    end = clock() + seconds
    while True:
        result = logger.scan(db, window, chunk_size, 8, ARCHIVE_PROVIDERS)
        print(result["state"], "next block", result["next_block"], "finalized", result["finalized"]["number"], flush=True)
        if result["state"] != "batch_limit" or clock() >= end:
            return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=1700, help="stop after the batch that passes this time")
    parser.add_argument("--gap", type=float, default=0.4, help="minimum seconds between Nodies reads")
    parser.add_argument("--chunk-size", type=int, choices=range(1, 51), default=50, metavar="1..50",
                        help="Nodies accepts at most 50 blocks per log request")
    args = parser.parse_args()
    logger.rpc = patient(logger.rpc, args.gap)
    try:
        with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=rw", uri=True, timeout=30)) as db:
            result = backfill(db, args.seconds, args.chunk_size)
    except (KeyError, IndexError, TypeError, ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Backfill stopped: {error}. Earlier committed chunks are retained.\n")
    parser.exit(3 if result["state"] == "batch_limit" else 0)


if __name__ == "__main__":
    main()
