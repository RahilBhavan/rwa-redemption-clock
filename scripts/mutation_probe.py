"""Single-line mutation probe for the input checks and published-number rules.

Applies each mutant to a scratch copy, runs the unit suite and reports killed or SURVIVED. Group `r5` is the ten
input-check mutants the round-five reviewer found surviving (the card, kill test, logger and verifier guards).
Group `x` adds further guards and the collision-count rules. Group `r6` is the round-six reviewer's fresh survivors
(receipt status, reorged logs, chain ID, finality, dot-over-text, axis bounds, collision rounding and forward pick). Not included: `order[-1] < event index` to `<=`, which
is equivalent because the event log and the manager legs are distinct logs with distinct indices. A mutant whose text is not found reports `n/a` and
counts as a failure, so a refactor cannot hide a mutant silently.
Usage: python3 scripts/mutation_probe.py   (exits 1 if any mutant survives or is missing)
The card tests need the packages in requirements-figure.txt; run with that environment's Python."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F, K, L, V, A, R, D = ("scripts/figure.py", "scripts/kill_test.py", "scripts/redemption_logger.py",
                       "scripts/verify_redemption_study.py", "scripts/amount_collisions.py",
                       "scripts/verify_ustb_range.py", "scripts/verify_ustb_delayed.py")
# (name, file, old text, new text, group)
MUTANTS = [
 ("card word limit 20 to 25", F, "WORD_LIMIT = 20", "WORD_LIMIT = 25", "r5"),
 ("card word check > to >=", F, "if count > WORD_LIMIT:", "if count >= WORD_LIMIT:", "r5"),
 ("card contrast threshold 4.5 to 0.5", F, "if ratio < 4.5:", "if ratio < 0.5:", "r5"),
 ("card dot distance 2 radii to 1", F, "< 2 * radius:", "< radius:", "r5"),
 ("kill payout minimum guard removed", K, "require(int(payout, 16) >= int(minimum, 16), \"payout below calldata minimum\")",
  "require(True, \"payout below calldata minimum\")", "r5"),
 ("kill payout minimum >= to >", K, "int(payout, 16) >= int(minimum, 16)", "int(payout, 16) > int(minimum, 16)", "r5"),
 ("kill route sequence guard removed", K, "order == sorted(order) and order[-1] < event[\"index\"]", "order == sorted(order)", "r5"),
 ("kill transactionIndex check removed", K, "require(r[\"transactionIndex\"] == tx[\"transactionIndex\"], \"transaction index mismatch\")",
  "require(True, \"transaction index mismatch\")", "r5"),
 ("logger boundary timestamp >= to >", L, "require(block[\"timestamp\"] >= timestamp, \"invalid date boundary\")",
  "require(block[\"timestamp\"] > timestamp, \"invalid date boundary\")", "r5"),
 ("logger boundary timestamp guard removed", L, "require(block[\"timestamp\"] >= timestamp, \"invalid date boundary\")",
  "require(True, \"invalid date boundary\")", "r5"),
 ("logger stored date stop check removed", L, "require(read_date_stop(db) == boundary,", "require(True,", "r5"),
 ("placebo window upper bound <= to <", V, "return sum(low <= log[\"block\"] <= high and", "return sum(low <= log[\"block\"] < high and", "r5"),
 ("placebo window lower bound <= to <", V, "return sum(low <= log[\"block\"] <= high and", "return sum(low < log[\"block\"] <= high and", "r5"),
 ("credit lag > 0 to >= 0", V, "require(lag > 0, \"nonpositive credit lag\")", "require(lag >= 0, \"nonpositive credit lag\")", "r5"),
 # further guards and rules
 ("logger parent timestamp < to <=", L, "parent[\"timestamp\"] < timestamp", "parent[\"timestamp\"] <= timestamp", "x"),
 ("kill net payout <= gross to <", K, "int(payout, 16) <= int(gross, 16)", "int(payout, 16) < int(gross, 16)", "x"),
 ("kill positive payout > to >=", K, "require(int(payout, 16) > 0 and", "require(int(payout, 16) >= 0 and", "x"),
 ("amount band <= to <", V, "<= BAND * NAV_SCALE", "< BAND * NAV_SCALE", "x"),
 ("search window after > 0 to >= 0", V, "require(before >= 0 and after > 0,", "require(before >= 0 and after >= 0,", "x"),
 ("route support needs >= 2 to >= 1", V, "ranked[0][1] >= 2", "ranked[0][1] >= 1", "x"),
 ("one credit per burn == 1 to >= 1", V, "credit = candidates[0] if len(candidates) == 1 else None",
  "credit = candidates[0] if len(candidates) >= 1 else None", "x"),
 ("credit reuse guard removed", V, "require(key not in used, \"a USDC credit fits more than one burn\")",
  "require(True, \"a USDC credit fits more than one burn\")", "x"),
 ("vault lag > 0 to >= 0", V, "require(lag > 0, \"nonpositive vault candidate lag\")", "require(lag >= 0, \"nonpositive vault candidate lag\")", "x"),
 ("collisions: onward needs the payee as sender", A, "log[\"sender\"] == credit[\"recipient\"]\n                  and log[\"recipient\"] == forward_to",
  "True\n                  and log[\"recipient\"] == forward_to", "x"),
 ("collisions: credit not excluded from others", A, "if credit is None or (log[\"tx\"], log[\"log_index\"]) != (credit[\"tx\"], credit[\"log_index\"])]\n        onward",
  "]\n        onward", "x"),
 ("collisions: substantive > to >=", A, "credit[\"usdc_raw\"] > SUBSTANTIVE_RAW", "credit[\"usdc_raw\"] >= SUBSTANTIVE_RAW", "x"),
 ("collisions: forward sender check", A, "credit[\"sender\"] == forward_to", "credit[\"sender\"] != forward_to", "x"),
 # round-six survivors
 ("logger receipt status == 1 dropped", L, "receipt[\"status\"] == 1 and receipt[\"transaction_index\"] >= 0", "receipt[\"transaction_index\"] >= 0", "r6"),
 ("logger removed-log guard loosened", L, "raw[\"removed\"] is False and first <= block", "raw[\"removed\"] is not None and first <= block", "r6"),
 ("logger chain ID guard removed", L, "        require(rpc(url, \"eth_chainId\") == \"0x1\", f\"{url}: expected Ethereum mainnet\")\n    tips",
  "        pass\n    tips", "r6"),
 ("range removed-log guard loosened", R, "index >= 0 and raw[\"removed\"] is False", "index >= 0 and raw[\"removed\"] is not None", "r6"),
 ("range receipt status == 1 dropped", R, "and receipt[\"hash\"] == txid and receipt[\"status\"] == 1", "and receipt[\"hash\"] == txid", "r6"),
 ("range log chain ID guard removed", R, "    require(rpc(url, \"eth_chainId\") == \"0x1\", f\"{url}: expected Ethereum mainnet\")\n    size",
  "    pass\n    size", "r6"),
 ("range receipt chain ID guard removed", R, "require(rpc(DRPC, \"eth_chainId\") == \"0x1\", \"expected Ethereum mainnet\")", "pass", "r6"),
 ("range finality guard removed", R, "require(finalized_header()[\"number\"] >= last,", "require(True,", "r6"),
 ("range finality >= last to >= first", R, "finalized_header()[\"number\"] >= last", "finalized_header()[\"number\"] >= first", "r6"),
 ("card dot-over-text guard disabled", F, "if box.x0 - radius < x < box.x1 + radius and box.y0 - radius < y < box.y1 + radius:", "if False:", "r6"),
 ("card axis max > to >=", F, "max(minutes) > X_MAX", "max(minutes) >= X_MAX", "r6"),
 ("card axis min < to <=", F, "min(minutes) < X_MIN", "min(minutes) <= X_MIN", "r6"),
 ("collisions: mean rounding 1 to 2 places", A, "/ len(collided), 1)", "/ len(collided), 2)", "r6"),
 ("collisions: forward pick most to least common", A, "forwards.most_common(1)[0][0]", "forwards.most_common()[-1][0]", "r6"),
 # round-seven survivors
 ("study credit header hash check dropped", V, 'header["number"] == credit["block"] and header["hash"] == credit["block_hash"]',
  'header["number"] == credit["block"]', "r7"),
 ("logger zero_to_zero classification removed", L,
  'kind = "zero_to_zero" if sender == recipient else ("mint" if sender == ZERO else "burn")',
  'kind = "mint" if sender == ZERO else "burn"', "r7"),
 ("logger finalized header changed guard removed", L,
  'require(all(tip["number"] != common or tip == block for tip in tips), "finalized header changed")',
  'require(True, "finalized header changed")', "r7"),
 ("logger receipt log order check removed", L,
  'require(indices and indices == sorted(set(indices)) and indices[0] >= 0, "invalid receipt log order")',
  'require(indices and indices[0] >= 0, "invalid receipt log order")', "r7"),
 ("logger chunk extends checkpoint guard removed", L,
  'require(start["parent_hash"] == anchor["hash"], "chunk does not extend checkpoint")',
  'require(True, "chunk does not extend checkpoint")', "r7"),
 ("delayed cutoff finality guard removed", D,
  'require(tip["timestamp"] >= CUTOFF, "delayed search cutoff has not finalized")',
  'require(True, "delayed search cutoff has not finalized")', "r7"),
]


def main(repo=ROOT):
    repo = Path(repo)
    results = []
    for name, rel, old, new, group in MUTANTS:
        source = (repo / rel).read_text()
        if source.count(old) != 1:
            results.append((name, group, "n/a"))
            continue
        with tempfile.TemporaryDirectory(prefix="mutant-") as tmp:
            work = Path(tmp) / "repo"
            shutil.copytree(repo, work, ignore=shutil.ignore_patterns("data", "node_modules", "dist", ".git", "__pycache__", ".venv"))
            (work / rel).write_text(source.replace(old, new, 1))
            run = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", "discover", "-s", "tests"],
                                 cwd=work, capture_output=True, text=True)
            results.append((name, group, "killed" if run.returncode else "SURVIVED"))
    for group in ("r5", "x", "r6", "r7"):
        rows = [r for r in results if r[1] == group]
        print(f"group {group}: killed {sum(r[2] == 'killed' for r in rows)}/{len(rows)}")
    for name, group, status in results:
        print(f"{status:9} {group:3} {name}")
    return int(any(r[2] != "killed" for r in results))


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
