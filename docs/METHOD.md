# Method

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
