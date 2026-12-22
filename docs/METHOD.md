# Method

## Dated route comparison

The [six-product table](RESULTS.md#six-product-route-comparison-as-of-2026-11-26) uses primary issuer, operator and regulator materials checked on 2026-11-26. The [source mapping](SOURCES.md#six-product-source-mapping) records each document’s date or access date, its role and where to find the relevant passage. A public prospectus supplies BENJI fund terms. The other rows rely on operating guides, public disclosures and dated announcements. Current private agreements, account acceptance, balances and third-party capacity remain unverified.

Track the request or token delivery, cutoff and NAV cycle, order acceptance, burn and investor-facing credit separately. A documented wire-processing day measures the operator’s stated action. A receipt can prove a stablecoin credit when the asset, payer, recipient and redemption are linked. A liquidity provider’s purchase of shares measures the trade. A later redemption by the buyer, liquidity-provider reimbursement, Treasury liquidation or bank credit each requires separate evidence.

The matcher and logger cover OUSG and USTB Ethereum deployments. The other four products have documentary coverage. BENJI’s registry, Circle’s USYC Teller registry and Ondo’s USDY InstantManager registry supply leads for future receipt work. BUIDL’s described primary wire would require agent or bank records for settlement attribution. The distributor also mentions daily USD or USDC redemption, with no verified primary USDC matching rule.

Keep the named receipts, narrow discovery windows, two USTB burn windows, 400-block backfill and logger spot checks scoped to their own denominators. The OUSG positive example repeats in the backfill. Three named USTB positives and the standalone control repeat in the selected USTB window. The control also repeats in the 50-block spot check.

## Historical kill test

The gate asks whether two distinct funds have an identifiable primary redemption where shares are burned and payment reaches the contract-designated address. The direct examples on Ethereum mainnet establish the gate. Routed USTB extends manager-payout coverage.

| Fund | Share token | Issuer-documented manager | Supported invocation |
| --- | --- | --- | --- |
| OUSG | `0x1b19c19393e2d034d8ff31ff34c81252fcbbee92` | Ondo InstantManager `0x93358db73b6cd4b98d89c8f5f230e81a95c2643a` | Direct `redeem(uint256,address,uint256)` with USDC |
| USTB | `0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e` | Superstate RedemptionIdle proxy `0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf` | Direct `redeem(uint256)` or `redeem(address,uint256)`, or an authenticated, isolated manager leg in a routed transaction |

Ethereum USDC is `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`. Historical reads verified 18 decimals for OUSG and 6 for USTB and USDC. See [issuer registries and contract sources](SOURCES.md#code-and-chain).

### Receipt and payout rules

1. Require a successful transaction, ordered unique log indices and a single redemption event from the documented manager. On direct calls, require exact supported calldata and check its share amount and the transaction sender against the event. On routed USTB calls, the manager’s `RedeemV2` identifies its redeemer and payee. Outer calldata and sender do not identify the manager’s counterparties.
2. Require the share token’s exact `Transfer` from the event redeemer to the manager and exact `Transfer` from the manager to zero. Require a distinct USDC `Transfer` from the manager to its designated recipient for the exact net payout. Check uniqueness within the receipt.
3. For OUSG, require USDC in calldata and event, payout at or above the calldata minimum, and the order ingress, burn, payout, `Redemption`. The two router funding hops can have the exact payout amount.
4. For USTB, enforce the direct calldata recipient or caller default where applicable. Require positive net payout at or below gross and the order ingress, USDC payout, burn, the share token’s matching manager `OffchainRedeem`, then `RedeemV2`. Reject multiple candidate manager events and extra USTB transfers involving the manager, manager-associated `OffchainRedeem` markers or manager USDC outflows, even at different amounts. A routed match records the recipient of the manager transfer, with ultimate entitlement unresolved.
5. Both matched legs must be in the same receipt. The classifier returns `same_transaction: true`. Block timestamps belong to the shared block and block-wide log indices supply only ordering. Logger v2 exports preserve their original `payout_minus_burn_blocks: 0` field for compatibility with the existing capture and its pin. That legacy field encodes the same-transaction rule.

Classify the paired token extinction and payment as primary at the manager leg. Contract inventory or other venues can fund the USDC. Superstate’s public disclosures describe an affiliated liquidity facility. Circle’s BUIDL purchase facility moves shares to a buyer and sits outside the primary burn-to-payout gate. [Issuer and operator descriptions](SOURCES.md#issuers-and-route-operators)

### Discovery and pins

On 2026-11-26, used one keyless Blockscout transaction-list page for each documented Ethereum manager and the USTB token. Method labels supplied leads. dRPC exact manager event filters corroborated one expected receipt each in blocks 26,477,920–26,477,940 for OUSG and 26,500,010–26,500,030 for USTB. These selected windows establish bounded cross-checks of the first examples.

PublicNode supplied transaction, block and receipt reads. PublicNode returned HTTP 403 for attempted historical range/state reads. dRPC supplied historical logs and state. Live verification compares block hashes before checking the OUSG manager runtime and resolving the USTB manager and token EIP-1967 slots at the pinned blocks. Historical implementation runtime bytes matched Blockscout’s deployed bytecode. The explorer flagged the sources as partially verified. The [fixture](../evidence/kill-test.json) preserves the full receipt projections, block timestamps, code hashes and source hashes.

## Reproduce

From the repository root, use curl and Python 3.10 or later for the verifiers and the offline tests (run on 3.10, 3.12 and 3.14). The card needs Python 3.11 or later (run on 3.12 and 3.14). Use your local resource controls for long pulls.

```sh
python -m unittest discover -s tests -v
python -m scripts.amount_collisions   # placebo rate, unrelated in-band transfers, forwarding address
python scripts/mutation_probe.py      # 41 one-line mutants; exits 1 if any survives (card tests need the card environment)
python -m scripts.kill_test
python -m scripts.kill_test --live
python -m scripts.kill_test --live --case ustb-routed
```

The single-case command verifies the routed receipt at block 26,499,700 and compares its historical manager and token implementations with the runtime and source pins. Use [Sources](SOURCES.md#logger-rpc-and-independent-checks) for an independent raw log check.

### Reproduce both USTB windows

```sh
# No network
python -m scripts.verify_ustb_range --window all --offline
# Keyless Ethereum RPC
python -m scripts.verify_ustb_range --window all
```

The verifier bypasses the logger’s SQLite and collection code. The window labels `neutral` and `selected` identify the independent reviewer’s consecutive 7,200 blocks and the original selected 1,850 blocks. See the [selection and comparison](RESULTS.md#reviewer-window-payout-share). Each inclusive range has a timestamp at its first and last block. Those are UTC observations of block times, with no implication that every redemption request in the time span appears as a burn.

The live verifier checks finality and verifies the USTB token and RedemptionIdle implementation slots and runtime hashes at the two endpoints of each interval. Endpoint spot checks can miss transient changes. It reads the USTB zero-recipient Transfer filter in 100-block slices from dRPC and BlockPI, requires both log sets to agree, and compares each receipt’s complete burn set with PublicNode transaction, receipt and block data. A zero-to-zero Transfer is tracked separately from burns. Offline mode reclassifies the pinned log and receipt inputs, verifies the exact burn rows and returns count and exact raw-share totals by bucket. Each USTB share has 10^6 raw units. Count measures burn logs. Share percentages divide shares with the stated classification by all burned shares in that window. Two providers can share an omission. No receipt-trie proof is performed.

### Shared burn census and cross-wallet search

```bash
set -e
mkdir -p "$HOME/scratch/rwa-redemption-clock"
proof=$(mktemp -d "$HOME/scratch/rwa-redemption-clock/verify.XXXXXXXX")
python3 -m scripts.verify_redemption_study > "$proof/offline.json"
for mode in burns credits contracts vault; do
  python3 -m scripts.verify_redemption_study --live "$mode" > "$proof/$mode.json"
  cmp "$proof/offline.json" "$proof/$mode.json"
done
sha256sum "$proof/"*.json
```

Each live mode compares the named evidence layer with the local pin and emits the same report. Bare `--live` runs all four. The live vault search is the largest download. Run each live command through your local workload controls. The commands use curl and require no endpoint keys or external Python packages.

1. **Denominator.** Enumerate every zero-recipient Transfer at the Ethereum USTB and OUSG token addresses over blocks 26,450,000–26,503,983 inclusive. Compare dRPC and BlockPI logs and check agreement on the interval headers. Verify the logs against the full PublicNode receipts and reapply the logger's burn classifier. The reviewer and selected windows are subsets. Keep the ERC-20 burn sender, ingress share source and immediate manager payee as separate fields.
2. **Target selection.** Take every standalone USTB `offchainRedeem` in 26,450,000–26,503,983, the whole shared census. Require a successful top-level call to USTB from the burning address, matching calldata amount and adjacent token marker. This independently selects the 24-burn cohort, all by one wallet, without specifying a sender or destination for the USDC leg. Earlier revisions searched only the last 15 (from block 26,478,000).
3. **Oracle and candidate search.** Compute gross micro-USDC as raw USTB shares × RedemptionIdle `getChainlinkPrice()` ÷ `CHAINLINK_FEED_PRECISION()`. dRPC and Nodies independently read both calls at the end of each burn block. dRPC and BlockPI agree on the burn and candidate headers. Both archive endpoints must agree on the historical burn block hash. Search every canonical Ethereum USDC Transfer in the following 300 blocks (`AFTER`, a parameter pinned with the evidence; `--after-blocks` with `--repin-credits` re-pins it), using an inclusive ±0.02 USDC band at full precision. Query adjacent blocks together in at most 25-block slices and bisect a request on an explicit result-cap error. The slice fingerprint still covers the original bounds. Retry timeouts and HTTP 429 with bounded backoff and fail the comparison if reads still fail. Search starting 50 blocks before each burn through the burn block as an ordering control. Estimate the chance of an unrelated in-band transfer by repeating the amount test with gross values shifted by ±2% and ±5% over each burn's own window (`decoy_hits`). Summarize the paired sender's complete USDC transfer history over the study blocks (`sender_census`: count, distinct recipients, transfers to the payee). Merge overlapping spans and retain all in-band transfers, including any competing sender, destination or amount collision.
4. **Pairing and follow-up.** An amount-only pair requires a unique later in-band transfer between distinct addresses, excluding mints, zero destinations, and the burner as payee. Check that the same transfer cannot serve two burns. Infer the route from the eligible sender/payee tuple that recurs across the most target burns, requiring at least two burns and a unique leader. Report every competing transfer. A burn gets a pattern match only when there is exactly one later eligible credit on the inferred route. This rule permits a match with competing amounts at other addresses and leaves tied routes unresolved. In `python -m scripts.amount_collisions`, `burns_with_no_unrelated_in_band` (20) counts burns with no unrelated in-band transfer (allowing the payee's same-amount onward forward), whereas `only_in_band_transfer_burns` (4) counts the stricter subset where the paired credit is the only in-band transfer in the window. Validate candidate logs with full receipts from PublicNode, falling back in a fixed order to dRPC and Nodies when PublicNode no longer serves a transaction (it returns nothing for receipts older than about a week). Independently read the recurring sender’s historical USDC `isMinter(address)` state at the observed credit blocks. That getter establishes a contract permission. Audit all canonical USDC credits to the discovered payee and the Midas vault over the fixed cohort interval with both log providers. dRPC uses requests of at most 100 blocks for the destination audit. Report other credits above 1,000 USDC to the discovered payee. The amount band and timestamp test identify a ledger pattern. The regular-route NAV accepted by the transfer agent, fees, payout instructions, wallet owners, entitlement and legal settlement remain unknown.
5. **Vault and intermediaries.** Decode the Midas withdrawals from calldata and `WithdrawToken` events. Read historical EIP-1967 slots and runtime from dRPC at each observed block involving the two intermediaries. Match the block hashes to the receipt pins and the runtime to Blockscout, which also supplies the verified source fingerprints. Search the same recipient-agnostic USDC amount band after the largest vault withdrawal through block 26,503,983. Verify each later amount match against agreed headers and a PublicNode receipt. Audit all credits to each discovered destination over the same bounds. The proxy is a gross estimate, and the scan covers a single transfer in canonical Ethereum USDC. Follow-up can miss USD, other tokens or chains, split or netted transfers, different amounts or later payment. The seven-day endpoint becomes observable after **2026-12-02 10:51:47 UTC** finalizes. For that follow-up, run `python3 -m scripts.verify_redemption_study --seven-day-vault` under local workload controls. It derives the exclusive UTC boundary from finalized headers. If BlockPI times out on these older blocks, as it did on December 22, 2026, add `--archive-logs`: Nodies then checks every dRPC log read, in requests of at most 50 blocks.

The compressed burn pin keeps all zero-recipient filter results and the receipt identity, status and block fields used to verify them. It retains USTB, OUSG, manager and USDC logs for the classifier, Midas withdrawal events, mTBILL and frxUSD transfers for the intermediary examples, and calldata for direct calls to the decoded contracts. The shorter credit and deployment pin keeps the oracle responses, historical minter status, headers, in-band hits and receipt USDC transfers, direct USDC transfer calldata, destination audits, and the ordered per-slice counts and SHA-256 of all normalized USDC transfers. The offline verifier checks slice coverage and reproduces classification, matching and arithmetic from those inputs. Recreating the complete USDC log census and validating bounded nulls requires the live run. Different public endpoints can share an upstream or an omission. The checks use provider agreement without receipt-trie proofs.

### Rebuild and check the card

```sh
python3 -m venv .venv && .venv/bin/python -m pip install --only-binary=:all: -r requirements-figure.txt   # Python 3.11 or later; numpy 2.3.5 has 3.14 wheels
.venv/bin/python -m scripts.figure --check
```

`scripts/figure.py` replays the pinned report offline and plots every paired lag on a log axis. Its title, subtitle and median label are built from the same report. `--check` verifies the plotted lags against the report, the title range and subtitle numbers, text bounds and overlaps, dot overlaps, the 20-word limit and 13.20:1 text contrast. It does not compare PNG bytes, which depend on the rasterizer. `tests/test_figure.py` runs the check and skips when matplotlib is absent. To change the search window and re-pin the credits, run `python3 -m scripts.verify_redemption_study --repin-credits --after-blocks 300` under the workload gate and rerun the tests.

### Search for later USTB credits

```sh
python -m scripts.verify_ustb_delayed
python -m scripts.verify_ustb_delayed --live
```

This historical screen is a control for the recipient assumption. dRPC and BlockPI enumerate only transfers to the burning wallet for six burns in the two original pinned windows. Search later transactions in the burn block and subsequent blocks up to burn + 7,200, stopping strictly before **2026-11-27 03:30 UTC**. Test the 1% gross-value band using dRPC archive NAV, and check any substantive amount candidate against its complete receipt. The output flags credits below one USDC separately. This screen's amount band and recipient filter can select unrelated credits and miss a payment to the portal-selected destination. See the [alternate credit and dust results](RESULTS.md#superseded-same-wallet-candidate).

## Manual finalized logger

The logger scans all share-token `Transfer` logs with a zero sender or zero recipient for OUSG and USTB on Ethereum. Mints and zero-to-zero events have separate counts. Each burn receives a bucket.

| Bucket | Evidence |
| --- | --- |
| `matched_direct`, `matched_routed` | Exact manager payout for the identified fund and burn index. |
| `bridge`, `book_entry`, `admin_burn` | USTB token evidence of the corresponding supply change. These actions can occur without a redemption. |
| `standalone_offchain_redeem` | Exact direct call to the USTB token’s `offchainRedeem` with the linked burn and token event. This path can initiate a regular redemption with the configured payout destination. |
| `offchain_redeem_or_book_entry` | USTB token `OffchainRedeem` marker linked to a burn, with unresolved purpose. |
| `unclassified_burn` | Remaining burns. This includes unsupported or ambiguous redemptions and supply changes whose purpose is unavailable. |

Unmatched burns retain the classifier’s rejection reason. Later and offchain payouts, their attribution and their timing require separate evidence.

The logger uses PublicNode and dRPC for date windows. The block-range command and the original pinned backfill use dRPC and BlockPI, because PublicNode refuses old blocks. Each invocation takes the lower finalized height, checks the hash on both providers and scans inclusive chunks of at most 100 blocks. Both providers must agree on the mint and burn logs, including empty chunks. For each observed transaction, the logger cross-checks the full receipt and input against an agreed header and the complete set of its share supply logs. Each new chunk’s first block must extend the preceding checkpoint. Both providers can make the same omission, and there is no receipt-trie proof. See [RPC sources and spot checks](SOURCES.md#logger-rpc-and-independent-checks).

SQLite binds to one chain, window and schema version. Each chunk commits its boundary headers, receipts, events and coverage atomically. On a failed read, malformed evidence, provider disagreement or stale writer, rerun to resume from the first uncommitted block. The v2 format requires a fresh database. Keep v1 files intact and read them with the v1 code in commit `1ff01ad` (subject: “Capture finalized supply events and retain unmatched burns”) or replay their windows into fresh v2 files. Both v2 commands reject v1 files explicitly.

`scan` reports the finalized head, number of chunks committed and its state. `batch_limit` means finalized work remains. `waiting_for_start` and `waiting_for_finality` indicate future coverage. `report` exports a consistent offline snapshot, including burn buckets and `coverage.complete`. For block scans, both requested ends must be covered. For date scans, the stored exclusive-stop header and its predecessor must close the stored contiguous prefix. A partial scan can learn the stop boundary before it reaches it.

### Replay the pinned historical backfill

The selected interval is inclusive blocks **26,477,920–26,478,319** (400 blocks). Use a fresh v2 database and the default chunk size to reproduce the same evidence boundaries.

```sh
mkdir -p "$HOME/scratch/rwa-redemption-clock"
replay_dir=$(mktemp -d "$HOME/scratch/rwa-redemption-clock/replay.XXXXXXXX")
python -m scripts.redemption_logger scan --db "$replay_dir/replay.sqlite3" \
  --from-block 26477920 --through-block 26478319 --max-chunks 2
python -m scripts.redemption_logger scan --db "$replay_dir/replay.sqlite3" \
  --from-block 26477920 --through-block 26478319
python -m scripts.redemption_logger report --db "$replay_dir/replay.sqlite3" > "$replay_dir/replay.json"
cmp evidence/logger-backfill.json "$replay_dir/replay.json"
python -m scripts.redemption_logger scan --db "$replay_dir/replay.sqlite3" \
  --from-block 26477920 --through-block 26478319 |
  jq -e '.state == "complete" and .committed_chunks == 0'
```

The first scan stops at the batch limit, the second completes the remaining 200 blocks and the third commits zero. The [raw RPC spot checks](SOURCES.md#logger-rpc-and-independent-checks) independently verify selected events.

### Manual year-end capture

Capture **2026-12-01 00:00 UTC inclusive through 2027-01-08 00:00 UTC exclusive**. For a same-method reference, separately capture **November 30 UTC**. The baseline is a one-day operational reference with different calendar composition and traffic. It supplies no causal estimate of year-end stress.

```sh
python -m scripts.redemption_logger scan --db data/prewindow-2026-v2.sqlite3 \
  --from-date 2026-11-30 --before-date 2026-12-01 --chunk-size 100 --max-chunks 64
python -m scripts.redemption_logger scan --db data/year-end-2026-v2.sqlite3 \
  --from-date 2026-12-01 --before-date 2027-01-08 --chunk-size 100 --max-chunks 64
python -m scripts.redemption_logger report --db data/prewindow-2026-v2.sqlite3 > data/prewindow-2026-v2.json
python -m scripts.redemption_logger report --db data/year-end-2026-v2.sqlite3 > data/year-end-2026-v2.json
```

At roughly 12 seconds per block, the load is about 7,200 blocks per day or 273,600 across 38 days. A full 64-chunk batch covers at most 6,400 blocks. At that pace allow two manual batches per day when catching up, about 43 full batches across the whole window at minimum, plus partial batches and retries. At 12 chunks per run the estimate is about 228 full batches. Actual throughput depends on endpoint availability and receipt volume. Use fewer chunks if needed. Resume the same database after `batch_limit`, timeout or error. At **2027-01-08 01:15 UTC**, after finalization of the exclusive boundary, repeat both scans against the existing v2 databases until each report shows `coverage.complete: true`.

```sh
jq -e -s 'length == 2 and all(.[]; .coverage.complete == true)' \
  data/prewindow-2026-v2.json data/year-end-2026-v2.json
```

Publish actual covered intervals and counts if coverage remains partial.

### Closing a capture gap

PublicNode serves range logs only for recent blocks. On December 22, 2026 it refused blocks roughly a day old with HTTP 403, so a timer that misses about a day cannot catch up by itself. Backfill the same database from dRPC and Nodies, then let the normal scan continue.

```sh
python -m scripts.backfill_gap --db data/year-end-2026-v2.sqlite3 --seconds 1700
```

The command reuses the logger's scan, so both readers must still agree on finality, headers and logs, and each chunk must extend the stored checkpoint. dRPC supplies receipts. Nodies reads are at least 0.4 seconds apart. Rate limits and timeouts are retried up to five times; any other error stops the run with earlier chunks kept. Exit code 3 means the time budget ended before finality, so run it again. If the timer commits a chunk at the same moment, one of the two stops with "checkpoint advanced"; rerun it. An earlier script using the same two readers and the same scan closed the December gap on December 22. This command was then tested on a copy cut back to December 10: it refilled 400 blocks (26,596,156–26,596,555) and their stored supply transactions matched the original capture. It has not yet been needed on the live database.

### Manual deployment checks

At manual capture and catch-up checkpoints, compare the active Ethereum entries for both tokens and managers against the [registry commands](SOURCES.md#individual-source-checks). Inspect new entries and deprecation notices. Save dated outputs with the capture. Check code and proxy slots at the finalized head and before reporting at the first and last covered blocks. Repeat at suspected changes and receipt blocks under review.

```sh
# Replace finalized with a decimal block number to check archived state.
python - finalized <<'PY'
import json
import sys
from scripts.kill_test import EVIDENCE, verify_runtime
from scripts.redemption_logger import agreed_header, finalized_header

arg = sys.argv[1]
block = finalized_header() if arg == "finalized" else agreed_header(int(arg))
tag = hex(block["number"])
print(block)
cases = json.loads(EVIDENCE.read_text())
for name in ("ousg", "ustb-routed"):
    for entry in cases[name]["contract_checks"]["code"]:
        verify_runtime(entry, tag)
        print(name, entry.get("proxy", entry["deployed"]), entry["deployed"])
PY
```

Review both USTB proxies’ explorer histories for `Upgraded(address)` events between checks. If an active deployment changes or a check fails, flag the affected block interval, preserve the evidence, and validate the deployment and route semantics before interpreting counts or continuing capture. Periodic checks can miss transient changes. The logger filters the configured addresses and cannot automatically discover a replacement manager.

### Approved unattended capture

Rahil approved the installed timer on November 27. The guard covers **2026-11-30 00:00 UTC through 2027-01-08 00:00 UTC exclusive**. The hourly activation at minute 15 originally ran the baseline first and the year-end scan second, each limited to 12 chunks. The completed November baseline was retired from that schedule on December 1. Persistence is disabled and the timeout is 55 minutes. Registry and deployment checks, January 8 catch-up and coverage reporting remain manual.

On December 15, 2026, capture through Ethereum block 26,636,457 was already stored. BlockPI repeatedly timed out on the next log query. Starting at block 26,636,458, dRPC replaces BlockPI as the second reader for the year-end window. PublicNode still supplies transactions and receipts. Both sources must agree on finality at the common height, the selected headers and the mint and burn logs. A disagreement stops the scan. Earlier observations and historical USDC queries are unchanged.

