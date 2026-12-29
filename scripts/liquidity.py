"""Daily spot USDC inventories at the first recorded USTB manager payment block per UTC day."""

from scripts import verify_redemption_study as s
from pathlib import Path
from datetime import datetime, timezone
import json, gzip, sys, time


def anchors():
    result = {}
    for sample in json.loads(gzip.decompress(Path("evidence/later.json.gz").read_bytes()))["samples"]:
        for c in sample["chunks"]:
            for x in c["transactions"]:
                if any(e["fund"] == "USTB" and e.get("payout") for e in x["events"]):
                    h = x["receipt"]
                    day = datetime.fromtimestamp(h["timestamp"], timezone.utc).date().isoformat()
                    result.setdefault(
                        day, dict(number=h["block"], hash=h["block_hash"], timestamp=h["timestamp"])
                    )
    return result


def standalone():
    follow = json.loads(gzip.decompress(Path("evidence/later.json.gz").read_bytes()))["follow"]
    return {n: row["nav"]["header"] for n, row in follow.items()}


def validate(records, points, label):
    s.require(
        records.keys() == points.keys()
        and all(
            all(v.get(k) == value for k, value in points[n].items())
            and type(v.get("usdc_raw")) is int
            and 0 <= v["usdc_raw"] < 2**256
            for n, v in records.items()
        ),
        label + " coverage",
    )


def collect(folder, points):
    folder.mkdir(exist_ok=True)
    results = {}
    for day, h in points.items():
        p = folder / day
        if not p.exists():
            tag = hex(h["number"])
            answers = []
            time.sleep(1.7)
            for u in s.ARCHIVE_PROVIDERS:
                block = s.rpc(u, "eth_getBlockByNumber", tag, False)
                s.require(block["hash"] == h["hash"], "inventory block drift")
                answer = s.rpc(
                    u, "eth_call", dict(to=s.USDC, data="0x70a08231" + s.indexed(s.REDEMPTION_IDLE)[2:]), tag
                )
                answers.append(int(s.checked_hex(answer, 32), 16))
            s.require(answers[0] == answers[1], "inventory mismatch")
            p.write_bytes(s.canonical(dict(**h, usdc_raw=answers[0])))
        results[day] = json.loads(p.read_text())
    validate(results, points, "cache")
    return results


if __name__ == "__main__":
    result = collect(Path(sys.argv[1]), standalone() if "--standalone" in sys.argv else anchors())
    print(len(result), "inventory snapshots")
    Path(sys.argv[2]).write_bytes(s.canonical(result))
