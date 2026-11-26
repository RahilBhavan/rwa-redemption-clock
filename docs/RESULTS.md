# Results

## Six-product route comparison as of 2026-11-26

The pinned Ethereum receipts verify OUSG’s direct instant route and USTB’s direct and routed manager payouts. The other four products have documentary coverage in this slice. USDY is a tokenized note included as a comparator.

| Product | Stated primary request, cutoff and payment | Availability and status of terms | Observed payout and public evidence gap |
| --- | --- | --- | --- |
| **BENJI / FOBXX** | App or institutional portal requests can be entered anytime. The prospectus says processing occurs during normal business hours on business days, typically by the next business day after a proper, good-order request. Orders price at the next computed NAV, with a normal 5 p.m. ET final NAV and possible early closes. The prospectus describes sending USD by ACH or Fedwire within seven days of a proper request, subject to exceptions such as recently purchased shares awaiting cleared funds. | Public Aug. 1, 2026 prospectus. Franklin's June 2024 launch describes a separate Zero Hash conversion of USD sale proceeds to USDC for certain institutional wallets. The launch allowed conversion requests anytime. Current wallet-level access and conversion timing are unverified. [BENJI sources](SOURCES.md#benji) | No receipt sample. The transfer agent's blockchain-integrated share records can show token activity. A bank payout requires bank or agent records, and any separate USDC conversion needs a link to the specific redemption. |
| **BUIDL** | Securitize's Mar. 20, 2025 distributor submission describes sending tokens to the transfer agent's redemption wallet and a good-order window of 8 a.m.–3 p.m. ET on a business day. The agent must deem the transfer final and reflect it in the fund's records. Same-day USD wire processing is stated by the cutoff, with payment during the next fund operating day after cutoff and best-efforts intraday processing. The submission states a $250,000 minimum except for a full redemption and summarizes daily redemption via USD or USDC. Its detailed workflow gives the USD wire clock. The submission leaves the processing clock and mechanism for any primary USDC redemption unspecified. Wire processing and bank credit are separate events. | Dated distributor description. Current private placement and signed subscription terms remain unverified. Circle's 2024 USDC purchase facility was described as discretionary in 2025. UniswapX announced eligible bilateral trades in Feb. 2026, subject to quotes. Securitize and Ethena announced a live, capacity-limited stablecoin exchange facility in Nov. 2026. These are documented share exits. Live quotes, balances and current Circle access were outside this check. [BUIDL sources](SOURCES.md#buidl) | No primary receipt sample. A send to the redemption wallet can show token delivery. The transfer agent's acceptance, account-of-record wire and any primary USDC settlement require route-specific evidence. A secondary share sale may show a USDC transfer and continuing share ownership. |
| **USYC** | An onboarded, entitled wallet can request USDC through Circle's Teller around the clock. Circle's product FAQ states one block time below instant capacity and T+0 or T+1 above it. A redemption cutoff or a precise clock for the above-capacity tier was unverified. The support page's 2 p.m. EST cutoff applies to manual subscriptions. | Circle's public product/support descriptions. Access is restricted to eligible non-U.S. investors. Capacity, permissions and network conditions affect execution. The product page directs investors to request fund documentation. [USYC sources](SOURCES.md#usyc) | No receipt sample. The documented Ethereum Teller and token give a starting point for matching USDC. Above-capacity and cross-chain flows need route-specific evidence of entitlement and settlement, and the fund register is a separate record. |
| **USDY** | Eligible registered wallets can call the issuer's InstantManager for an onchain payout. Ondo lists USDC on Ethereum, USDT on BSC and OUSD on Tempo. Larger or unsupported instant requests use individually reviewed routes where supported. The legacy LLC wire option requires non-US bank details. A current standard/manual cutoff or payment window was unverified. | Ondo's Nov. 3, 2026 update describes around-the-clock instant access subject to downtime. Its docs specify live-liquidity and per-user/global limits, manual-only networks and Aptos/Noble wind-down. For Ondo Global Markets (BVI) Limited, issuer policy excludes U.S. persons and other prohibited jurisdictions from subscribing, acquiring or redeeming USDY, applies professional or qualified investor criteria for issuance in specified jurisdictions, and also applies KYC and contractual eligibility. Applicable USDY-specific offering and legacy agreement terms remain unverified. [USDY sources](SOURCES.md#usdy) | No receipt sample. The documented Ethereum InstantManager gives a candidate payout route. A manual or wire payout would require a claim-to-payment link. Burns of wrapped or bridged representations need their own classification. |
| **OUSG** | Onboarded investors can submit the instant USDC redemption on Ethereum. Ondo describes atomic settlement around the clock, subject to individual and global limits and liquidity. The documented redemption minimums are $5,000 instant and $50,000 non-instant, with the guide mentioning a small initial test by arrangement. For non-instant redemptions, tokens sent before 4 p.m. ET typically pay the next business day. Later submissions typically roll the request to the next business day, with payout the day after that. Ondo defines a business day by NYSE opening. The timing FAQ calls the non-instant payout funds without specifying a rail there. | Public guides and disclosures limit access to accredited investors who are also qualified purchasers. Ondo links an offering-document folder. The folder returned a sign-in page to the unauthenticated request, and the underlying terms remain unverified. [OUSG sources](SOURCES.md#ousg) | One selected atomic Ethereum receipt, with burn preceding payout. That same receipt is the OUSG match in the 400-block backfill. Standard requests, payments and other deployments were unmeasured. |
| **USTB** | Invesco's fund uses Superstate's portal for redemption instructions and payout destination. For the regular route, Superstate prices the redemption at NAV when shares are received. It describes immediate USDC, including on non-business days subject to liquidity, and same-day USD to a bank account for requests received before 1 p.m. ET. The Ethereum Protocol Redeem pays USDC in one transaction. The separate redemption address or `offchainRedeem` initiates the regular workflow. The public fund guide gives no after-cutoff USD timetable. | Public transfer-agent guide and risk summary. Protocol Redeem depends on available liquidity and dynamic limits. Superstate points to investor-portal fund documents. Applicable offering terms remain unverified. [USTB sources](SOURCES.md#ustb) | The selected 1,850-block window has five direct matches, ten routed manager payouts and one standalone burn without USDC in its receipt. The 400-block backfill contains one additional direct match. Later settlement, its destination and other networks were unmeasured. |

**Interpretation.** Access hours, order acceptance/NAV, burn, transfer to the investor, bank credit and liquidation of assets measure different events. The FEDS Note by Du, Sonawane and Watsky reports that USDC depegged during the March 2023 weekend suspension of Circle's primary market, recovered sharply after the government announced protection for SVB depositors, and fully recovered when Circle began processing redemptions on Monday. That stablecoin episode motivates examining primary redemption and secondary liquidity separately for these products. It supplies no delay estimate for them. [Federal Reserve context](SOURCES.md#framing)

## Historical kill test passed for two distinct funds

Four of seven named Ethereum receipts match a manager-level payout, three direct and one routed. The classifier requires both legs in one successful transaction, so **0 blocks and 0 seconds at block-timestamp resolution** follows mechanically from the rule. The sample gives no elapsed-time distribution outside that rule. USTB’s payout log precedes the burn, and OUSG’s burn precedes the payout.

| Fund and receipt | Ethereum block and UTC time | Shares burned | USDC paid | Burn → payout log indices |
| --- | --- | ---: | ---: | --- |
| [OUSG](https://eth.blockscout.com/tx/0xb82b8289d42addc5144afb834548fa7e1f5c16cce9cc420624fe5ef87a26ce76) | 26,477,930 · 2026-11-23 12:47:23 | 8,522.243054371910686893 | 999,978.967104 | 358 → 364 |
| [USTB, explicit recipient](https://eth.blockscout.com/tx/0x0f8f4b01b6bffe7d106631a53b5eae815dc1a6abab5647fd16498cdfeb3477a0) | 26,500,020 · 2026-11-26 14:37:59 | 500.000000 | 5,646.697000 | 478 → 477 |
| [USTB, caller as recipient](https://eth.blockscout.com/tx/0xef7c896bad69a9f30baab40513ec4e61530058492f99bdcad50f25656dba0f1a) | 26,500,961 · 2026-11-26 17:47:59 | 44,273.074197 | 500,000.044278 | 332 → 331 |
| [USTB, routed](https://eth.blockscout.com/tx/0x042441f7569313764e6aaaab76319552a11a71d6580da8b37b43621a91629e26) | 26,499,700 · 2026-11-26 13:33:59 | 10.236033 | 115.599031 | 277 → 276 |

**Onchain fact.** OUSG log 365 names the redeemer `0x44cea07ff231a66cf3689cf4e4e1cf9f831e3988` and exact net USDC. Log 364 settles that amount from the manager to the redeemer. Two equal amounts in logs 360 and 362 are funding hops. USTB log 480 names the payout recipient `0xcf25fedb1a51edc27dba47c87c28be1c983168fb` and net USDC, corroborated by calldata and log 477. The second USTB receipt has the corresponding event at 334 and payout at 331. In the routed receipt, USTB goes from `0x569d7dccbf6923350521ecbc28a555a500c4f0ec` to RedemptionIdle at log 275. The manager sends USDC back to that address at log 276, burns at 277, and emits `RedeemV2` at 279. The transaction sender and top-level target are different addresses. The receipt also records onward USDC transfers at 280 and 282 for 115.599024 USDC. The match stops at log 276, with ultimate entitlement and attribution beyond the manager leg unresolved. [Pinned receipts and live commands](METHOD.md#reproduce)

**Arithmetic.** Divide integer share amounts by 10^18 for OUSG and 10^6 for USTB. Divide integer USDC amounts by 10^6. The same mined transaction and block timestamp contain each pair of matched logs. Log indices show ordering, with no sub-block timestamp.

**Issuer statement.** Ondo describes its OUSG instant redemption as atomic, subject to route limits. Superstate describes the Ethereum USTB Protocol Redeem as one transaction with USDC drawn from available liquidity. These specific successful receipts follow the stated instant mechanics. See the issuer docs in [Sources](SOURCES.md).

**Legal and offering terms.** This slice uses public issuer documentation and USTB's public risk summary. The executed or governing documents for these investors were outside the check. A public timing description gives the route's stated operation.

**Interpretation.** The direct receipts clear a two-fund existence gate for publicly observable primary redemptions. Successful atomic cases do not estimate request-to-payment delays, success rates, liquidity availability, legal timing compliance, or underlying asset settlement. The sample was selected for evidence of the instant routes.

## False matches

| Receipt | Why it is excluded |
| --- | --- |
| [USTB standalone offchain redeem](https://eth.blockscout.com/tx/0xaf4940317416a362d490f96c0d350aa1b1c80395e3ab5d8506fbde91b841856a), block 26,501,128 | Share burn of 5,391.263686 USTB and `OffchainRedeem` at logs 504–505. The full receipt contains no USDC payout. It could settle later, to a destination identified by the portal. |
| [USTB liquidity sweep](https://eth.blockscout.com/tx/0x4a22c486cc31669251eecfb6865a765225fc29722f3609309930e9c94c3c92c3), block 26,493,455 | The same manager paid 486,562.930000 USDC at log 715 via a treasury withdrawal with no redemption event or burn. |
| [OUSG subscription](https://eth.blockscout.com/tx/0x0aa389a7b780e61c173c53d6d030ed554086f0d0c556444ff057cff7abd5250f), block 26,493,013 | Same manager, share token, USDC and caller as the OUSG positive case. USDC moves in and OUSG is minted at log 272. |
| [Circle's BUIDL facility](https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors) | Circle describes buying BUIDL on the secondary market. This classification concerns the described facility. BUIDL primary receipts were beyond the slice. |

The matcher rejects the three pinned transaction controls. Mutation tests also reject a missing OUSG payout despite the two equal funding hops, an incorrect payer, recipient, asset or burn amount, an ambiguous duplicate payout, and failed transaction status. The explicit USTB case onchain sends to its caller. A synthetic test verifies the distinct-recipient branch separately.

## Search limits

The named live check covers seven receipts and two 21-block event windows in [Method](METHOD.md). Three positive USTB receipts and one USTB control also appear in the selected USTB burn window below. Standard and non-Ethereum routes and the other named candidates (BUIDL primary, BENJI, USDY, USYC) were outside the receipt search once the two-fund gate passed. Their table rows use route documents. Matchability remains unknown for each uncovered route.

## Selected USTB burn window

**Onchain fact.** Across inclusive Ethereum blocks **26,499,600–26,501,449** (1,850 blocks, November 26, 2026 from 13:13:47 to 19:25:47 UTC), dRPC and BlockPI agreed on the 16 USTB token `Transfer` logs with zero recipient. Each came from a different successful transaction. PublicNode supplied the full transactions, receipts and block headers. The pinned USTB manager and token implementation addresses and runtime hashes also matched at both interval endpoints. Exact manager-event and transfer checks divided the burns as follows.

| USTB burn bucket | Burn logs | Evidence |
| --- | ---: | --- |
| Matched direct | 5 | Direct RedemptionIdle call and exact burn plus USDC payout. |
| Matched routed | 10 | Authenticated RedemptionIdle event and exact legs. Each manager payout was to the same intermediary, `0x569d7dccbf6923350521ecbc28a555a500c4f0ec`. |
| Standalone offchain redeem | 1 | Token burn and `OffchainRedeem` with no USDC transfer in the receipt. |

This denominator includes every USTB burn returned by the agreed filters within the selected range. Mint logs, other tokens, other chains and other blocks are outside it. No zero-to-zero records were returned, and no matched receipt was counted twice. The selected first and last blocks bracket a cluster of routed activity. The ratio describes these burn logs and their manager-level payouts. The selection, unresolved settlement on the standalone burn and possible non-redemption burns in other intervals prevent inference of a fund-wide redemption success rate. The [row-level audit pin](../evidence/ustb-selected-burns.json) stores the block hash, transaction hash, log index, bucket and any exact manager payout. [Independent replay](METHOD.md#reproduce-the-selected-ustb-window)

## Manual logger spot checks

The 50-block finalized scan of **26,501,100–26,501,149** found one USTB burn, zero OUSG burns and zero mints across both tokens. It retained the standalone USTB burn at block 26,501,128, log 504, as one unmatched USTB burn. Its receipt and 5,391.263686-share amount appear in [False matches](#false-matches). The v2 matcher labels this `standalone_offchain_redeem`; the same burn is included in the larger selected USTB window.

```sh
python -m scripts.redemption_logger scan --db data/logger-offchain-replay.sqlite3 \
  --from-block 26501100 --through-block 26501149
python -m scripts.redemption_logger report --db data/logger-offchain-replay.sqlite3
```

The UTC date parser and finalized boundary search were exercised live with `--from-date 2026-11-23 --before-date 2026-11-24 --chunk-size 1 --max-chunks 1`. The first eligible block was 26,474,106 and the exclusive stop was 26,481,282. A live run of the actual year-end bounds on November 26 found the start still ahead of finality and committed zero chunks.

The separate 30-block scan of **26,500,150–26,500,179** found one USTB mint at block 26,500,165, log 1337, and zero burns across either token. Replay with `--from-block 26500150 --through-block 26500179` and a fresh database.

## Pinned contiguous backfill

**Onchain fact.** The pinned sample covers **400 consecutive finalized Ethereum blocks**, 26,477,920–26,478,319 inclusive, from **2026-11-23 12:45:23 to 14:05:47 UTC**. The range begins ten blocks before the previously selected OUSG example. dRPC and BlockPI agreed on the supply logs for all four chunks, three of which were empty. The final pin is the completed prefix of an initial 1,200-block scan request. See [replay commands](METHOD.md#replay-the-pinned-historical-backfill) and the [JSON pin](../evidence/logger-backfill.json).

| Fund | Blocks scanned | Mint logs | Burn logs | Matched burns | Unmatched burns |
| --- | ---: | ---: | ---: | ---: | ---: |
| OUSG | 400 | 0 | 1 | 1 | 0 |
| USTB | 400 | 0 | 1 | 1 | 0 |

The OUSG burn is the case above. The [additional USTB receipt](https://eth.blockscout.com/tx/0xf9d94e0e303e793faab0a82764ae93444e583f6d6b52ee5af7b6d441afb7e233) at block **26,477,933**, 12:47:59 UTC, burned **53,145.062815 USTB** at log **847**. USDC log **846** paid **600,000.212582 USDC** from RedemptionIdle to the entitled recipient `0xb677a382df95060fcf0f4fe6e43736f86c23d045`. Flashbots returned both burns on a per-fund transfer scan of the first 50 blocks. PublicNode independently returned the burn and payout log payloads in both receipts. See [independent checks](SOURCES.md#logger-rpc-and-independent-checks).

**Arithmetic.** The match denominator is the two burn logs in the shared 400-block window. Both matched payouts differ from their burns by zero blocks and zero seconds at block-timestamp resolution. The OUSG payout is six log indices after its burn. The USTB payout precedes its burn by one log index.

**Issuer statements and offering terms.** The instant mechanics are the same issuer-documented routes described above. Governing terms for the specific investors remain outside this slice.

**Interpretation.** This is a seeded engineering sample with two burn events. Its coverage verifies this interval's filtered ledger evidence. A population match rate, redemption delay distribution, and year-end performance remain unmeasured.

## Year-end baseline and limits

The planned prewindow baseline is **November 30, 2026 UTC**, using the same matcher, filters, evidence of completeness and deployment checks as the December 1 through January 7 capture. Neither has observations yet. The earlier 400-block replay and 1,850-block USTB audit are seeded engineering samples. Report covered block counts, UTC dates and burn buckets, and compare matched manager payouts per covered block alongside the absolute counts. Keep unmatched burns, including potential bridge, book-entry and administrative activity, outside redemption-delay inference. A one-day reference has different calendar and traffic composition from the year-end window. A difference in counts alone cannot isolate year-end stress, liquidity or requests that failed or were delayed. [Capture and baseline commands](METHOD.md#manual-year-end-capture)
