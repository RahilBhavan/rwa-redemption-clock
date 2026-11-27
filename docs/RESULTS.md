# Results

**Editorial hold.** The same-transaction counts reproduce. A later review found recurring exact-value credits to a different wallet. The same-wallet search missed these and its seven-hour candidate is superseded. Wallet ownership and legal settlement remain unverified. Hold the drafts pending correction. [Round-two evidence](QUALITY.md)

## Reviewer-window payout share

In **Ethereum blocks 26,485,000–26,492,199 inclusive** (November 24, 2026, 12:24:35 to November 25, 12:28:59 UTC), **11 of 22 USTB burn logs** had an attributable same-transaction USDC payment from the manager. They account for **127,956.338433 of 2,400,975.616970 burned shares, or 5.329%**. One payment was direct and ten went to an intermediary. The purpose and settlement of the remaining burns can differ by bucket.

```sh
python -m scripts.verify_ustb_range --window all --offline
```

The independent round-one reviewer used these 7,200 consecutive blocks as a comparator outside the builder’s selected examples. This repair retains the reviewer’s exact bounds and checks every zero-recipient USTB Transfer within them. The chosen sample is roughly one day of block timestamps. It is neither a calendar-day slice nor a random sample. See the [review selection](QUALITY.md#red-team-the-denominator), [raw range and receipt inputs](../evidence/ustb-neutral-inputs.json) and [derived rows](../evidence/ustb-neutral-burns.json).

### Burn counts and shares by window

The selected column covers **26,499,600–26,501,449 inclusive** (November 26, 2026, 13:13:47–19:25:47 UTC). That interval was chosen to bracket a cluster of routed activity. Shares are rounded to two decimals below. Percentages divide each bucket’s exact raw shares by the window’s exact total.

| Burn bucket | Reviewer window logs | Reviewer window USTB | Share of USTB burned | Selected window logs | Selected window USTB | Share of USTB burned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct USDC payout | 1 | 35,425.11 | 1.475% | 5 | 89,047.52 | 93.777% |
| Manager paid an intermediary | 10 | 92,531.23 | 3.854% | 10 | 517.45 | 0.545% |
| Standalone offchain redeem | 5 | 55,048.45 | 2.293% | 1 | 5,391.26 | 5.678% |
| Book entry | 4 | 306,719.83 | 12.775% | 0 | 0.00 | 0% |
| Offchain redeem or book entry | 2 | 1,911,251.00 | 79.603% | 0 | 0.00 | 0% |
| **All burns** | **22** | **2,400,975.62** | **100%** | **16** | **94,956.24** | **100%** |

**Interpretation.** The selected interval has a manager payout for 94.322% of burned shares and 15 of 16 burn logs. In the reviewer’s interval those figures are 5.329% and 11 of 22. These are shares and events with a proven same-transaction manager payment in each window. A burn can move the position to book entry, and a redemption can pay later, in USD or to another wallet or network. The evidence supplies no share of redemptions completed, percentage of value paid offchain, or fund-wide probability of settlement.

### The largest unresolved burn

One burn of **1,911,241 USTB** at block **26,491,715**, log **769**, accounts for **79.6% of the reviewer-window burned shares**. The token’s marker is consistent with regular redemption initiation or book entry, and the receipt leaves the purpose unresolved. [Public receipt](https://eth.blockscout.com/tx/0xfe64c2d07bf02f0f63b261977ada008149ae97dcc45cd27cbcee1de50cf5f70c) [Raw inputs](../evidence/ustb-neutral-inputs.json) · [Derived rows](../evidence/ustb-neutral-burns.json)

```sh
jq '.burns[] | select(.block == 26491715 and .log_index == 769)' evidence/ustb-neutral-burns.json
```

## Prior art and what this adds

- **RWA.xyz Treasury Funds** charts market-level fund flows, holders and transfer volume. The view does not pair the individual USTB burn and manager cash leg needed for this timing question. [Treasury tracker](https://app.rwa.xyz/treasuries)
- **Superstate USTB** publishes NAV, AUM and a network breakdown that includes book entry. Those balances give context for burn activity. Attribution needs the exact burn and corresponding USDC receipt. [USTB asset dashboard](https://superstate.com/assets/ustb)
- **Ondo OUSG** publishes TVL, constituent holdings and links to administrator attestations. Those disclosures describe portfolio exposure. The exact OUSG USDC credit is evidenced by its manager transaction. [OUSG portfolio dashboard](https://ondo.finance/ousg)

For an analyst reconciling flows, the new evidence is the event-level payout attribution and the count and share denominators across two disclosed windows. Treating every burn as an exit would include burns with unresolved purpose.


## Six-product route comparison as of 2026-11-26

The pinned Ethereum receipts verify OUSG’s direct instant route and USTB’s direct and routed manager payouts. The other four products have documentary coverage in this slice. USDY is a tokenized note included as a comparator.

| Product | Stated primary request, cutoff and payment | Availability and status of terms | Observed payout and public evidence gap |
| --- | --- | --- | --- |
| **BENJI / FOBXX** | App or institutional portal requests can be entered anytime. The prospectus says processing occurs during normal business hours on business days, typically by the next business day after a proper, good-order request. Orders price at the next computed NAV, with a normal 5 p.m. ET final NAV and possible early closes. The prospectus describes sending USD by ACH or Fedwire within seven days of a proper request, subject to exceptions such as recently purchased shares awaiting cleared funds. | Public Aug. 1, 2026 prospectus. Franklin's June 2024 launch describes a separate Zero Hash conversion of USD sale proceeds to USDC for certain institutional wallets. The launch allowed conversion requests anytime. Current wallet-level access and conversion timing are unverified. [BENJI sources](SOURCES.md#benji) | No receipt sample. The transfer agent's blockchain-integrated share records can show token activity. A bank payout requires bank or agent records, and any separate USDC conversion needs a link to the specific redemption. |
| **BUIDL** | Securitize's Mar. 20, 2025 distributor submission describes sending tokens to the transfer agent's redemption wallet and a good-order window of 8 a.m.–3 p.m. ET on a business day. The agent must deem the transfer final and reflect it in the fund's records. Same-day USD wire processing is stated by the cutoff, with payment during the next fund operating day after cutoff and best-efforts intraday processing. The submission states a $250,000 minimum except for a full redemption and summarizes daily redemption via USD or USDC. Its detailed workflow gives the USD wire clock. The submission leaves the processing clock and mechanism for any primary USDC redemption unspecified. Wire processing and bank credit are separate events. | Dated distributor description. Current private placement and signed subscription terms remain unverified. Circle's 2024 USDC purchase facility was described as discretionary in 2025. UniswapX announced eligible bilateral trades in Feb. 2026, subject to quotes. Securitize and Ethena announced a live, capacity-limited stablecoin exchange facility in Nov. 2026. These are documented share exits. Live quotes, balances and current Circle access were outside this check. [BUIDL sources](SOURCES.md#buidl) | No primary receipt sample. A send to the redemption wallet can show token delivery. The transfer agent's acceptance, account-of-record wire and any primary USDC settlement require route-specific evidence. A secondary share sale may show a USDC transfer and continuing share ownership. |
| **USYC** | An onboarded, entitled wallet can request USDC through Circle's Teller around the clock. Circle's integration guidance describes approximately one block time below instant capacity and T+0 or T+1 above it. A redemption cutoff or a precise clock for the above-capacity tier was unverified. The support page's 2 p.m. EST cutoff applies to manual subscriptions. | Circle's public product/support descriptions. Access is restricted to eligible non-U.S. investors. Capacity, permissions and network conditions affect execution. [USYC sources](SOURCES.md#usyc) | No receipt sample. The documented Ethereum Teller and token give a starting point for matching USDC. Above-capacity and cross-chain flows need route-specific evidence of entitlement and settlement, and the fund register is a separate record. |
| **USDY** | Eligible registered wallets can call the issuer's InstantManager for an onchain payout. Ondo lists USDC on Ethereum, USDT on BSC and OUSD on Tempo. Larger or unsupported instant requests use individually reviewed routes where supported. The legacy LLC wire option requires non-US bank details. A current standard/manual cutoff or payment window was unverified. | Ondo's Nov. 3, 2026 update describes around-the-clock instant access subject to downtime. Its docs specify live-liquidity and per-user/global limits, manual-only networks and Aptos/Noble wind-down. For Ondo Global Markets (BVI) Limited, issuer policy excludes U.S. persons and other prohibited jurisdictions from subscribing, acquiring or redeeming USDY, applies professional or qualified investor criteria for issuance in specified jurisdictions, and also applies KYC and contractual eligibility. Applicable USDY-specific offering and legacy agreement terms remain unverified. [USDY sources](SOURCES.md#usdy) | No receipt sample. The documented Ethereum InstantManager gives a candidate payout route. A manual or wire payout would require a claim-to-payment link. Burns of wrapped or bridged representations need their own classification. |
| **OUSG** | Onboarded investors can submit the instant USDC redemption on Ethereum. Ondo describes atomic settlement around the clock, subject to individual and global limits and liquidity. The documented redemption minimums are $5,000 instant and $50,000 non-instant, with the guide mentioning a small initial test by arrangement. For non-instant redemptions, tokens sent before 4 p.m. ET typically pay the next business day. Later submissions typically roll the request to the next business day, with payout the day after that. Ondo defines a business day by NYSE opening. The timing FAQ calls the non-instant payout funds without specifying a rail there. | Public guides and disclosures limit access to accredited investors who are also qualified purchasers. Ondo links an offering-document folder. The folder returned a sign-in page to the unauthenticated request, and the underlying terms remain unverified. [OUSG sources](SOURCES.md#ousg) | One selected atomic Ethereum receipt, with burn preceding payout. That same receipt is the OUSG match in the 400-block backfill. Standard requests, payments and other deployments were unmeasured. |
| **USTB** | Invesco's fund uses Superstate's portal for redemption instructions and payout destination. For the regular route, Superstate prices the redemption at NAV when shares are received. It describes immediate USDC, including on non-business days subject to liquidity, and same-day USD to a bank account for requests received before 1 p.m. ET. The Ethereum Protocol Redeem pays USDC in one transaction. The separate redemption address or `offchainRedeem` initiates the regular workflow. The public fund guide gives no after-cutoff USD timetable. | Public transfer-agent guide and risk summary. Protocol Redeem depends on available liquidity and dynamic limits. Superstate points to investor-portal fund documents. Applicable offering terms remain unverified. [USTB sources](SOURCES.md#ustb) | The selected 1,850-block window has five direct matches, ten routed manager payouts and one standalone burn without USDC in its receipt. The 400-block backfill contains one additional direct match. The reviewer window and later-credit screen quantify what can be linked publicly. Regular-route settlement and its destination remain unresolved. [Later credits](#later-usdc-credits) |

**Interpretation.** Access hours, order acceptance/NAV, burn, transfer to the investor, bank credit and liquidation of assets measure different events. The FEDS Note by Du, Sonawane and Watsky reports that USDC depegged during the March 2023 weekend suspension of Circle's primary market, recovered sharply after the government announced protection for SVB depositors, and fully recovered when Circle began processing redemptions on Monday. That stablecoin episode motivates examining primary redemption and secondary liquidity separately for these products. It supplies no delay estimate for them. [Federal Reserve context](SOURCES.md#framing)

### BUIDL wire cutoff

On March 20, 2025, Securitize described **3 p.m. New York time** as the end of the good-order window for same-day USD wire processing. Bank credit has a separate clock. [Distributor submission](https://forum.arbitrum.foundation/t/securitize-markets-buidl-step-application/23652/3)

```sh
curl -fsSL https://forum.arbitrum.foundation/t/securitize-markets-buidl-step-application/23652.json |
  jq -r '.post_stream.posts[] | select(.post_number == 3) | .cooked' |
  rg -oi '8:00 a\.m\. and 3:00 p\.m\. New York time|same day processing of the wire payment'
```

## Historical kill test passed for two distinct funds

Four of seven named Ethereum receipts match a manager-level payout, three direct and one routed. The classifier requires both legs in one successful transaction. The transaction has a single block timestamp, with log indices showing order. The sample gives no elapsed-time distribution. USTB’s payout log precedes the burn, and OUSG’s burn precedes the payout.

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

**Interpretation.** The direct receipts clear a two-fund existence gate for publicly observable primary redemptions. Successful atomic cases do not estimate request-to-payment delays, success rates, liquidity availability, legal timing compliance, or underlying asset settlement. The sample was selected for evidence of the instant routes. The [historical receipt figure](../evidence/receipt-matches.png) depicts those seven selected cases.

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

For each of the two USTB windows, dRPC and BlockPI agreed on the zero-recipient Transfer logs. PublicNode supplied complete receipts, transaction inputs and block timestamps. The endpoint proxy implementations and their runtime hashes match the historical code pins. The selected window has 16 burns in 16 transactions and the reviewer window has 22 burns in 22 transactions. Neither returned zero-to-zero logs.

The [selected-window row pin](../evidence/ustb-selected-burns.json) and [selected inputs](../evidence/ustb-selected-inputs.json) identify each burn by block hash, transaction hash and log index. Every routed payout in the selected interval went to the same manager-designated intermediary, `0x569d7dccbf6923350521ecbc28a555a500c4f0ec`. [Independent replay](METHOD.md#reproduce-both-ustb-windows) · [Denominators and comparison](#burn-counts-and-shares-by-window)

## Later USDC credits

We searched **every standalone regular-route burn** in the two pinned windows. All six used the same Ethereum burning address. For each burn we searched later transactions to that address for USDC credits through the inclusive end below. The five reviewer-window burns get the full 7,200-block follow-up. The selected-window burn gets 2,735 later blocks before the finalized **November 27, 2026, 03:30 UTC** cutoff. The first block at or after the cutoff is **26,503,864 at 03:30:11 UTC**. [Search method and limitations](METHOD.md#search-for-later-ustb-credits) · [Pinned credits and candidate receipt](../evidence/ustb-delayed-usdc.json)

| Burn block and log | Burn time (UTC) | Last searched block and time (UTC) | Gross USDC proxy | Credits to burner | Credits within 1% of proxy |
| --- | --- | --- | ---: | ---: | ---: |
| 26,485,985 · 664 | Nov. 24 15:42:23 | 26,493,185 · Nov. 25 15:46:47 | 250,000.00 | 4 | 0 |
| 26,486,114 · 479 | Nov. 24 16:08:23 | 26,493,314 · Nov. 25 16:12:35 | 60,300.21 | 4 | 0 |
| 26,486,536 · 452 | Nov. 24 17:32:59 | 26,493,736 · Nov. 25 17:37:35 | 60,665.00 | 2 | 0 |
| 26,486,685 · 828 | Nov. 24 18:02:47 | 26,493,885 · Nov. 25 18:07:23 | 50,599.19 | 2 | 1 |
| 26,487,220 · 429 | Nov. 24 19:50:23 | 26,494,420 · Nov. 25 19:54:59 | 200,000.02 | 2 | 0 |
| 26,501,128 · 504 | Nov. 26 18:21:35 | 26,503,863 · Nov. 27 03:29:59 | 60,886.63 | 8 | 0 |

The counts overlap. There are **12 distinct credits** across the six searches. None came from the documented instant-redemption manager. The command reports exact USDC amounts and timestamp differences by sender, including transfers outside the amount band.

```sh
python -m scripts.verify_ustb_delayed
jq '[.burns[].credits[]] | unique_by(.tx, .log_index) | group_by(.sender) |
    map({sender: .[0].sender, distinct_credits: length})' evidence/ustb-delayed-usdc.json
```

### The amount-screen candidate

**Onchain fact.** The transfer at block **26,488,894**, log **248**, sent **50,164.74 USDC** to the burning address. It was a direct USDC transfer from `0x0fc356edfbe4248b5dc8dbb84355da39de391034`. The receipt contains that one Transfer and supplies no USTB redemption identifier. [Public receipt](https://eth.blockscout.com/tx/0xa18f8fbba887f2d4859e9588c0ba38d16076ce79d8377198a27319af2d0fe031)

**Arithmetic.** It arrived **26,556 seconds (7 h 22 m 36 s)** after the standalone burn at block 26,486,685, based on block timestamps. Its amount is **0.859% below** the gross proxy for that burn, which uses the protocol’s historical oracle price. The regular route’s accepted NAV, fees and destination remain unknown.

```sh
python -m scripts.verify_ustb_delayed |
  jq '.[].credits_by_sender[][] | select(.within_one_percent)'
```

**Interpretation.** This is a candidate credit with attribution unproven. The review found no primary source connecting that sender or transaction to the burn. Payments for a different trade or redemption can fall inside both filters. The payout time remains unknown for all six burns. A portal or transfer-agent record linking a burn or redemption ID to the destination and payment transaction could resolve it. [Transfer-agent description of payout destinations](SOURCES.md#ustb)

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

**Arithmetic.** The match denominator is the two burn logs in the shared 400-block window. Each burn and payout pair shares a transaction and block timestamp. The OUSG payout is six log indices after its burn. The USTB payout precedes its burn by one log index.

**Issuer statements and offering terms.** The instant mechanics are the same issuer-documented routes described above. Governing terms for the specific investors remain outside this slice.

**Interpretation.** This is a seeded engineering sample with two burn events. Its coverage verifies this interval's filtered ledger evidence. A population match rate, redemption delay distribution, and year-end performance remain unmeasured.

## Year-end baseline and limits

The planned prewindow baseline is **November 30, 2026 UTC**, using the same matcher, filters, evidence of completeness and deployment checks as the December 1 through January 7 capture. Neither has observations yet. The earlier 400-block replay and 1,850-block USTB audit are seeded engineering samples. The reviewer’s separate window is an additional historical comparator. Report covered block counts, UTC dates and burn buckets, and compare matched manager payouts per covered block alongside the absolute counts. Keep unmatched burns, including potential bridge, book-entry and administrative activity, outside redemption-delay inference. A one-day reference has different calendar and traffic composition from the year-end window. A difference in counts alone cannot isolate year-end stress, liquidity or requests that failed or were delayed. [Capture and baseline commands](METHOD.md#manual-year-end-capture)
