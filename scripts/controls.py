"""Same gross amounts, approximately same weekday and time one week earlier.
Exploratory controls. Keep all in-band alternatives and the observed activity denominator.
"""

import json, sys
from pathlib import Path
from scripts import verify_redemption_study as s


def plan(b):
    _, _, targets, _ = s.context(b["burns"])
    return [
        (x["block"] - 50400 + 1, x["block"] - 50400 + 300, s.gross(x, b["search"]["nav"])) for x in targets
    ]


def spans(prices):
    return list(s.chunked(s.merged([(a, b) for a, b, _ in prices]), 50))


def collect(cache):
    prices = plan(s.read_pin())
    cache.mkdir(exist_ok=True)
    results = []
    for bounds in spans(prices):
        path = cache / str(bounds[0])
        if not path.exists():
            c = s.compact_scan([bounds], prices)[0]
            path.write_bytes(s.canonical(c))
        results.append(json.loads(path.read_bytes()))
    return results


def stats(b, chunks):
    prices = plan(b)
    hits = s.scan_hits(chunks, spans(prices), prices)
    (sender,) = b["search"]["sender_census"]
    (dest,) = set(b["search"]["recipient_audits"]) - {s.MIDAS}
    pools = [[z for z in hits if a <= z["block"] <= h and s.in_band(z["usdc_raw"], v)] for a, h, v in prices]
    from collections import Counter

    burner = s.context(b["burns"])[2][0]["from"]
    votes = Counter(
        pair
        for pool in pools
        for pair in {
            (z["sender"], z["recipient"])
            for z in pool
            if s.ZERO not in (z["sender"], z["recipient"])
            and z["sender"] != z["recipient"]
            and z["recipient"] != burner
        }
    )
    ranks = votes.most_common(2)
    leader = (
        ranks[0][0] if ranks and ranks[0][1] >= 2 and (len(ranks) == 1 or ranks[0][1] > ranks[1][1]) else None
    )

    def matched(pair):
        used = set()
        for pool in pools:
            chosen = [z for z in pool if (z["sender"], z["recipient"]) == pair]
            if len(chosen) == 1:
                key = chosen[0]["tx"], chosen[0]["log_index"]
                s.require(key not in used, "control transfer reused")
                used.add(key)
        return len(used)

    return dict(
        windows=len(pools),
        activity=sum(c["transfers"] for c in chunks),
        any_hit=sum(map(bool, pools)),
        fixed=matched((sender, dest)),
        rediscovered=matched(leader),
    )


if __name__ == "__main__":
    data = collect(Path(sys.argv[1]))
    print(stats(s.read_pin(), data))
    Path(sys.argv[2]).write_bytes(s.canonical(data))
