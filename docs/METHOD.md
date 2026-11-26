# Method

## Dated route comparison

The [six-product table](RESULTS.md#six-product-route-comparison-as-of-2026-11-26) uses primary issuer, operator and regulator materials checked on 2026-11-26. Each [source row](SOURCES.md#six-product-source-mapping) lists the document version or access date, its role, the operative section and any material gap. A public prospectus supplies BENJI fund terms. Operating guides and dated announcements supply the public route descriptions for the other products. Current eligibility, agreement versions, balances, account acceptance and third-party capacity were outside the observation. A contract registry identifies a deployment without showing activity.

Compare the request or token-delivery time against any official cutoff or NAV cycle. Track the fund or agent's acceptance, the token burn and investor-facing payout as separate events. A stated wire-processing day measures the stated operator action. A receipt proves a stablecoin credit only when the asset, payer, recipient and redemption are linked. A counterparty's purchase of shares measures the liquidity trade even if the buyer later redeems those shares separately. Treasury sales, liquidity-provider reimbursement and bank credits use separate records.

Only OUSG and USTB Ethereum addresses enter the existing receipt classifier and logger below. BENJI's issuer registry, Circle's USYC Teller registry and Ondo's USDY InstantManager registry give documentary leads for unmeasured routes. BUIDL's described redemption-wallet transfer and primary wire would require agent or bank records for settlement attribution. All four unmeasured products lack a receipt denominator here.

Keep the selected kill-test receipts, narrow discovery windows, finalized backfill and separate logger spot checks scoped to their own denominators. The OUSG positive example repeats in the 400-block backfill. The offchain USTB control repeats in the 50-block spot check. Neither pair counts twice as independent evidence. See [Results](RESULTS.md) for the counts and bounds.

## Historical kill test

The gate asks whether two distinct funds have an identifiable primary redemption in which the investor's shares are burned and the corresponding payout reaches the entitled onchain recipient. This slice tests direct USDC redemptions on Ethereum mainnet (chain ID 1).

| Fund | Share token | Issuer-documented route | Accepted call |
| --- | --- | --- | --- |
| OUSG | `0x1b19c19393e2d034d8ff31ff34c81252fcbbee92` | Ondo InstantManager `0x93358db73b6cd4b98d89c8f5f230e81a95c2643a` | `redeem(uint256,address,uint256)` with Ethereum USDC |
| USTB | `0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e` | Superstate RedemptionIdle proxy `0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf` | `redeem(uint256)` or `redeem(address,uint256)` |

Ethereum USDC is `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`. The [issuer address lists and contract source](SOURCES.md) identify these contracts. Historical reads confirmed 18 token decimals for OUSG, 6 for USTB, and 6 for USDC at both funds' pins.

## Receipt and entitlement rules

1. Require a successful transaction addressed directly to the documented manager, with exact supported calldata and one redemption event emitted by that manager. Check the event's redeemer against the transaction sender and the event's share amount against calldata.
2. Require the share token's `Transfer` from the caller to the manager and its `Transfer` from the manager to the zero address for the same share amount. Require a separate USDC `Transfer` from the manager to the entitled recipient for the exact net payout in the redemption event. Each match must be unique within the receipt.
3. **OUSG.** Verified source for `redeem` takes in and burns OUSG. `_processRedemption` draws the receiving token via the router, pays `_msgSender()` and emits `Redemption` with the receiving token and amount. Require both calldata and event to name USDC. Require ingress, burn, payout, event in that log order. The router's USDC funding hops can have the exact payout amount.
4. **USTB.** Verified source for `RedemptionIdle._redeem` takes in USTB, pays USDC to `to`, then calls `offchainRedeem` to burn the USTB held by the manager. The `RedeemV2` event records the redeemer, recipient, shares, net USDC and gross USDC. Require the event recipient to agree with the explicit calldata recipient or the caller on the one-argument path. Require ingress, payout, burn, the share token's `OffchainRedeem` from the manager, and `RedeemV2` in that order. The standalone `offchainRedeem` path can initiate a later settlement, using the investor's configured payout destination.
5. Compute log order using block-wide log indices. Compute payout minus burn in whole blocks and block timestamps. Same-transaction payout has a difference of zero blocks and zero seconds at block-timestamp resolution. Log order still distinguishes a payout before burn from a payout after burn.

Classify the investor-facing extinction of the fund's shares and associated payout as primary. Contract inventory or other venues can supply the USDC. USTB's public disclosures describe advances from an affiliated liquidity facility. A sale to Circle for USDC on the BUIDL secondary route is a share transfer to a buyer. It provides an exit and remains outside the primary burn-to-payout gate. See [Circle's description and Superstate's disclosures](SOURCES.md).

## Discovery and pins

On 2026-11-26, used one keyless Blockscout transaction-list page for each documented Ethereum manager and the USTB token. Explorer method labels supplied leads. The evidence comes from JSON-RPC transaction input, block and full receipt log payload, plus verified source compared with historical runtime bytecode. Reproduced the route events with exact `eth_getLogs` filters through dRPC on inclusive blocks 26,477,920–26,477,940 for OUSG and 26,500,010–26,500,030 for USTB. Each window returned one expected event. The windows center on the first selected receipts and serve as bounded cross-checks. No route-frequency inference follows from them.

PublicNode served the pinned transaction, block and receipt reads. PublicNode returned HTTP 403 for the attempted historical log/state reads, citing archive access restrictions. dRPC served the bounded event and historical state reads, including the USTB EIP-1967 implementation slots after the receipt blocks. The live check compares archive block hashes with the pins. For OUSG, check the manager's own runtime at its documented address. For USTB, resolve both RedemptionIdle and the share token at the selected blocks before comparing implementation bytes with the Blockscout source records. Blockscout flags the sources as partially verified. Exact bytes from the historical RPC matched the explorer's deployed bytecode for the three compared contracts.

[Evidence](../evidence/kill-test.json) preserves hashes, UTC timestamps as Unix seconds, block-level transaction indices, direct calldata, status and all ordered logs with raw topics and data. It also pins runtime SHA-256 (over decoded bytes) and relevant source SHA-256 (over the exact Blockscout strings). Live reprojection checks transaction, receipt, block and log provenance before comparing. The dated documentation observations and source checks are in [Sources](SOURCES.md).

## Reproduce

From the repository root, use Python 3 and, for live verification, curl.

```sh
python -m unittest discover -s tests -v
python scripts/kill_test.py
python scripts/kill_test.py --live
```

Independent receipt checks, including the real false matches:

```sh
python scripts/kill_test.py --live --case ousg
python scripts/kill_test.py --live --case ustb
python scripts/kill_test.py --live --case ustb-default
python scripts/kill_test.py --live --case ustb-offchain
python scripts/kill_test.py --live --case ustb-sweep
python scripts/kill_test.py --live --case ousg-subscribe
```

This matcher covers successful direct calls on the two observed implementations. Relayed calls, routers as entry points, rebasing wrappers, other assets or chains, standard and batched redemptions, aborted attempts, account-level fiat settlement and upstream funding settlement require separate evidence. A burn or a USDC transfer alone is insufficient.

## Manual finalized logger

The logger queries the two share-token addresses above on Ethereum mainnet. It includes every ERC-20 `Transfer` with a zero sender (mint) or zero recipient (burn) in the scanned interval, independent of the transaction target. A zero-to-zero event, if observed, appears once in its own bucket. Counts use log events, including multiple events in a transaction. Mints describe share issuance. Each burn is tested against the existing direct receipt classifier, and only the specific fund and burn log identified by that classifier receive a matched payout. Other burns carry the classifier's rejection reason or a reason identifying an additional burn in a matched receipt. An unmatched row means the supported rule found no payout for that burn. Cash settlement, deferred USDC, unsupported routes and parser or contract changes can all affect this bucket.

Each invocation snapshots the lower of dRPC's and BlockPI's Ethereum `finalized` heights and verifies the hash there with both. It scans inclusive block chunks of at most 100 blocks. Each provider answers separate mint and burn filters, including for empty chunks. Normalized results must agree. For each discovered transaction, the full receipt and transaction input are checked against an agreed block header and the complete set of share supply logs in that receipt. The logger also verifies that each new chunk's first block extends the preceding checkpoint. See [Sources](SOURCES.md#logger-rpc-and-independent-checks).

A SQLite database binds to one chain, scan window and schema version. A single transaction commits each chunk's coverage (including empty coverage), boundary block hashes and timestamps, receipts, classified events and checkpoint. A failed request, malformed evidence, provider disagreement, or stale concurrent write stops the invocation. Earlier chunks persist, and rerunning the same command resumes from the first uncommitted block. A completed repeat commits zero chunks. Provider agreement is the coverage check. Providers can share infrastructure or both omit the same data, and free historical availability can change. The export is an evidence record based on these reads, with no receipt-trie proof.

`scan` reports its finalized head, committed chunk count and state. `batch_limit` means eligible blocks remain and the same command can continue. `waiting_for_start` and `waiting_for_finality` mean the desired blocks are still ahead of the agreed finalized head. `complete` means the entire specified range is covered. `report` reads the database offline and exports ordered chunk evidence and per-fund mint, burn, match and unmatched counts. The block count and burn counts supply the distinct coverage and classification denominators.

### Replay the pinned historical backfill

The window is inclusive blocks **26,477,920–26,478,319** (400 blocks). It starts ten blocks before the known OUSG case. It is a contiguous, deliberately selected sample for exercising the logger. Use a fresh output database to replay and keep the default chunk size to reproduce the same evidence boundaries.

```sh
python -m scripts.redemption_logger scan --db data/logger-replay.sqlite3 \
  --from-block 26477920 --through-block 26478319 --max-chunks 2
python -m scripts.redemption_logger scan --db data/logger-replay.sqlite3 \
  --from-block 26477920 --through-block 26478319
python -m scripts.redemption_logger report --db data/logger-replay.sqlite3 > data/logger-replay.json
cmp evidence/logger-backfill.json data/logger-replay.json
python -m scripts.redemption_logger scan --db data/logger-replay.sqlite3 \
  --from-block 26477920 --through-block 26478319
python -m unittest discover -s tests -v
```

The first invocation stops at the batch limit after 200 blocks, the second completes the remaining 200 blocks, and the last scan commits zero. The JSON pin includes the initial parent and every chunk's first and last block, plus each observed transaction's full log payload and classification. The [raw RPC spot checks](SOURCES.md#logger-rpc-and-independent-checks) verify selected events independently of the logger.

### Manual year-end capture

Run from the repository root. The boundaries are **2026-12-01 00:00 UTC inclusive** and **2027-01-08 00:00 UTC exclusive**, so all UTC block timestamps on January 7 are eligible. The logger searches block timestamps and checks the resulting boundary header and its predecessor. It can run before the window opens and will wait for finality in subsequent invocations.

```sh
python -m scripts.redemption_logger scan \
  --db data/year-end-2026.sqlite3 --from-date 2026-12-01 --before-date 2027-01-08 \
  --chunk-size 100 --max-chunks 12
python -m scripts.redemption_logger report --db data/year-end-2026.sqlite3 > data/year-end-2026.json
```

Repeat the scan after an error or to catch up from `batch_limit`. Each run handles at most 1,200 blocks. After Jan 8 00:00 UTC, keep running manually until `complete` confirms the last eligible block is finalized and recorded. Keep the same database and bounds for the whole window.

### Optional unattended capture

Unattended execution requires separate owner approval.

