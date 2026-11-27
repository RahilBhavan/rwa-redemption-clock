# Method

## Dated route comparison

The [six-product table](RESULTS.md#six-product-route-comparison-as-of-2026-11-26) uses primary issuer, operator and regulator materials checked on 2026-11-26. The [source mapping](SOURCES.md#six-product-source-mapping) records each document’s date or access date, its role and where to find the relevant passage. A public prospectus supplies BENJI fund terms. The other rows rely on operating guides, public disclosures and dated announcements. Current private agreements, account acceptance, balances and third-party capacity remain unverified.

Track the request or token delivery, cutoff and NAV cycle, order acceptance, burn and investor-facing credit separately. A documented wire-processing day measures the operator’s stated action. A receipt can prove a stablecoin credit when the asset, payer, recipient and redemption are linked. A liquidity provider’s purchase of shares measures the trade. A later redemption by the buyer, liquidity-provider reimbursement, Treasury liquidation or bank credit each requires separate evidence.

The matcher and logger cover OUSG and USTB Ethereum deployments. The other four products have documentary coverage. BENJI’s registry, Circle’s USYC Teller registry and Ondo’s USDY InstantManager registry supply leads for future receipt work. BUIDL’s described primary wire would require agent or bank records for settlement attribution. The distributor also mentions daily USD or USDC redemption, with no verified primary USDC matching rule.

Keep the named receipts, narrow discovery windows, 1,850-block USTB audit, 400-block backfill and logger spot checks scoped to their own denominators. The OUSG positive example repeats in the backfill. Three named USTB positives and the standalone control repeat in the USTB audit. The control also repeats in the 50-block spot check.

## Historical kill test

The gate asks whether two distinct funds have an identifiable primary redemption where shares are burned and payment reaches an entitled onchain address. The direct examples on Ethereum mainnet establish the gate. Routed USTB extends manager-payout coverage.

| Fund | Share token | Issuer-documented manager | Supported invocation |
| --- | --- | --- | --- |
| OUSG | `0x1b19c19393e2d034d8ff31ff34c81252fcbbee92` | Ondo InstantManager `0x93358db73b6cd4b98d89c8f5f230e81a95c2643a` | Direct `redeem(uint256,address,uint256)` with USDC |
| USTB | `0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e` | Superstate RedemptionIdle proxy `0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf` | Direct `redeem(uint256)` or `redeem(address,uint256)`, or an authenticated, isolated manager leg in a routed transaction |

Ethereum USDC is `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`. Historical reads verified 18 decimals for OUSG and 6 for USTB and USDC. See [issuer registries and contract sources](SOURCES.md#code-and-chain).

### Receipt and entitlement rules

1. Require a successful transaction, ordered unique log indices and a single redemption event from the documented manager. On direct calls, require exact supported calldata and check its share amount and the transaction sender against the event. On routed USTB calls, the manager’s `RedeemV2` identifies its redeemer and payee. Outer calldata and sender do not identify the manager’s counterparties.
2. Require the share token’s exact `Transfer` from the event redeemer to the manager and exact `Transfer` from the manager to zero. Require a distinct USDC `Transfer` from the manager to its designated recipient for the exact net payout. Check uniqueness within the receipt.
3. For OUSG, require USDC in calldata and event, payout at or above the calldata minimum, and the order ingress, burn, payout, `Redemption`. The two router funding hops can have the exact payout amount.
4. For USTB, enforce the direct calldata recipient or caller default where applicable. Require positive net payout at or below gross and the order ingress, USDC payout, burn, the share token’s matching manager `OffchainRedeem`, then `RedeemV2`. Reject multiple candidate manager events and extra USTB transfers involving the manager, manager-associated `OffchainRedeem` markers or manager USDC outflows, even at different amounts. A routed match records the recipient of the manager transfer, with ultimate entitlement unresolved.
5. Both matched legs must be in the same receipt. The payout difference is mechanically zero blocks and zero seconds at block-timestamp resolution. Block-wide log indices supply ordering. The method cannot estimate delays across transactions.

Classify the paired token extinction and payment as primary at the manager leg. Contract inventory or other venues can fund the USDC. Superstate’s public disclosures describe an affiliated liquidity facility. Circle’s BUIDL purchase facility moves shares to a buyer and sits outside the primary burn-to-payout gate. [Issuer and operator descriptions](SOURCES.md#issuers-and-route-operators)

### Discovery and pins

On 2026-11-26, used one keyless Blockscout transaction-list page for each documented Ethereum manager and the USTB token. Method labels supplied leads. dRPC exact manager event filters corroborated one expected receipt each in blocks 26,477,920–26,477,940 for OUSG and 26,500,010–26,500,030 for USTB. These selected windows establish bounded cross-checks of the first examples.

PublicNode supplied transaction, block and receipt reads. PublicNode returned HTTP 403 for attempted historical range/state reads. dRPC supplied historical logs and state. Live verification compares block hashes before checking the OUSG manager runtime and resolving the USTB manager and token EIP-1967 slots at the pinned blocks. Historical implementation runtime bytes matched Blockscout’s deployed bytecode. The explorer flagged the sources as partially verified. The [fixture](../evidence/kill-test.json) preserves the full receipt projections, block timestamps, code hashes and source hashes.

## Reproduce

From the repository root, use Python 3.10 or later and curl. Use your local resource controls for long pulls.

```sh
python -m unittest discover -s tests -v
python scripts/kill_test.py
python scripts/kill_test.py --live
python scripts/kill_test.py --live --case ustb-routed
```

The single-case command verifies the routed receipt at block 26,499,700 and compares its historical manager and token implementations with the runtime and source pins. Use [Sources](SOURCES.md#logger-rpc-and-independent-checks) for an independent raw log check.

### Reproduce the selected USTB window

```sh
python -m scripts.verify_ustb_range
python -m scripts.redemption_logger scan --db data/routed-smoke-v2.sqlite3 \
  --from-block 26499700 --through-block 26499700
python -m scripts.redemption_logger report --db data/routed-smoke-v2.sqlite3 |
  jq -e '.coverage.complete and .funds.USTB.burn_buckets.matched_routed == 1'
```

The verifier bypasses the logger’s SQLite and collection code. It reads the USTB burn filter in 100-block slices from dRPC and BlockPI, compares both providers, cross-checks the complete USTB burn set in each PublicNode receipt and applies the shared matching rules against the [row-level pin](../evidence/ustb-selected-burns.json). To repeat the deployment spot checks, run the [manual check](#manual-deployment-checks) at 26499600 and 26501449. The routed receipt’s historical source check applies at its pinned block.

Routed OUSG, attribution past the USTB manager recipient, other chains or assets, ambiguous batches, aborted attempts, delayed settlement, bank credit and upstream funding settlement require separate evidence.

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

Each invocation snapshots the lower of dRPC’s and BlockPI’s finalized heights, checks the hash on both and scans inclusive chunks of at most 100 blocks. Both providers must agree on the mint and burn logs, including empty chunks. For each observed transaction, the logger cross-checks the full receipt and input against an agreed header and the complete set of its share supply logs. Each new chunk’s first block must extend the preceding checkpoint. Both providers can make the same omission, and there is no receipt-trie proof. See [RPC sources and spot checks](SOURCES.md#logger-rpc-and-independent-checks).

SQLite binds to one chain, window and schema version. Each chunk commits its boundary headers, receipts, events and coverage atomically. On a failed read, malformed evidence, provider disagreement or stale writer, rerun to resume from the first uncommitted block. The v2 format requires a fresh database. Keep v1 files intact and read them with the v1 code in commit `1ff01ad` (subject: “Capture finalized supply events and retain unmatched burns”) or replay their windows into fresh v2 files. Both v2 commands reject v1 files explicitly.

`scan` reports the finalized head, number of chunks committed and its state. `batch_limit` means finalized work remains. `waiting_for_start` and `waiting_for_finality` indicate future coverage. `report` exports a consistent offline snapshot, including burn buckets and `coverage.complete`. For block scans, both requested ends must be covered. For date scans, the stored exclusive-stop header and its predecessor must close the stored contiguous prefix. A partial scan can learn the stop boundary before it reaches it.

### Replay the pinned historical backfill

The selected interval is inclusive blocks **26,477,920–26,478,319** (400 blocks). Use a fresh v2 database and the default chunk size to reproduce the same evidence boundaries.

```sh
mkdir -p data
python -m scripts.redemption_logger scan --db data/logger-replay-v2.sqlite3 \
  --from-block 26477920 --through-block 26478319 --max-chunks 2
python -m scripts.redemption_logger scan --db data/logger-replay-v2.sqlite3 \
  --from-block 26477920 --through-block 26478319
python -m scripts.redemption_logger report --db data/logger-replay-v2.sqlite3 > data/logger-replay-v2.json
cmp evidence/logger-backfill.json data/logger-replay-v2.json
python -m scripts.redemption_logger scan --db data/logger-replay-v2.sqlite3 \
  --from-block 26477920 --through-block 26478319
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

At roughly 12 seconds per block, the load is about 7,200 blocks per day or 273,600 across 38 days. A full 64-chunk batch covers at most 6,400 blocks. At that pace allow two manual batches per day when catching up, about 43 full batches across the whole window at minimum, plus partial batches and retries. At 12 chunks per run the estimate is about 228 full batches. Actual throughput depends on endpoint availability and receipt volume. Use fewer chunks if needed. Resume the same database after `batch_limit`, timeout or error. After finalization of the exclusive boundary, repeat until the offline export shows `coverage.complete: true`. Publish actual covered intervals and counts if coverage remains partial.

### Manual deployment checks

Before each capture batch, compare the active Ethereum entries for both tokens and managers against the [registry commands](SOURCES.md#individual-source-checks). Inspect new entries and deprecation notices. Save dated outputs with the capture. Check code and proxy slots at the finalized head and before reporting at the first and last covered blocks. Repeat at suspected changes and receipt blocks under review.

```sh
# Replace finalized with a decimal block number to check archived state.
python - finalized <<'PY'
import json
import sys
from scripts.kill_test import DRPC, EVIDENCE, IMPLEMENTATION_SLOT, address, digest, require, rpc
from scripts.redemption_logger import agreed_header, finalized_header

arg = sys.argv[1]
block = finalized_header() if arg == "finalized" else agreed_header(int(arg))
tag = hex(block["number"])
print(block)
cases = json.loads(EVIDENCE.read_text())
for name in ("ousg", "ustb-routed"):
    for entry in cases[name]["contract_checks"]["code"]:
        deployed = entry["deployed"]
        if "proxy" in entry:
            slot = rpc(DRPC, "eth_getStorageAt", entry["proxy"], IMPLEMENTATION_SLOT, tag)
            require(address(slot[2:]) == deployed, f"implementation changed for {entry['proxy']}")
        code = rpc(DRPC, "eth_getCode", deployed, tag)
        require(digest(bytes.fromhex(code[2:])) == entry["bytecode_sha256"], f"runtime changed for {deployed}")
        print(name, entry.get("proxy", deployed), deployed)
PY
```

Review both USTB proxies’ explorer histories for `Upgraded(address)` events between checks. If an active deployment changes or a check fails, flag the affected block interval, preserve the evidence, and validate the deployment and route semantics before interpreting counts or continuing capture. Periodic checks can miss transient changes. The logger filters the configured addresses and cannot automatically discover a replacement manager.

### Optional unattended capture

Rahil approved the installed timer on November 27. The hourly activation runs the baseline first and the year-end scan second, each limited to 12 chunks. Registry and deployment checks remain manual. Use the manual commands above to resume bounded batches and verify coverage.

