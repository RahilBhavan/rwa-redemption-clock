# Results

Successful USTB instant redemptions paid USDC in the burn transaction, including via Midas and Frax contracts. For one burning address, a USDC transfer reached a different wallet within one cent of the gross oracle value of each of its 24 burns, **3.0–42.8 minutes later** (median 3.6). The pairing is inferred from the exact amount, the timing and a single recurring payee. The sender is a high-volume minter, so its repetition is not evidence. The largest USTB burn was a Midas vault withdrawal followed about five hours later by a same-value candidate credit to a third wallet. Wallet ownership, investor receipt and legal settlement remain unknown for the regular-route cohort and the withdrawal. [How to reproduce](METHOD.md#shared-burn-census-and-cross-wallet-search)

## Reviewer-window payout share

In **26,485,000–26,492,199**, November 24 12:24:35 to November 25 12:28:59 UTC, **11 of 22 USTB burns** had a same-transaction manager payout. They account for **127,956.338433 of 2,400,975.616970 shares (5.329%)**. Five more burns have cross-wallet USDC candidates from the recurring route. Together the same-transaction and inferred links cover **16 of 22 burns (7.622% of burned shares)**. The table keeps the two evidence levels separate. This window came from the [independent review](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/QUALITY.md#red-team-the-denominator), outside the original selected examples. [Original USTB inputs](../evidence/ustb-neutral-inputs.json)

### Burn counts and shares by window

The wider scan covers **53,984 consecutive blocks**, 26,450,000–26,503,983, November 19 15:23:35 to November 27 03:53:59 UTC. The activity-selected interval, 26,499,600–26,501,449, covers November 26 13:13:47–19:25:47 UTC. All dates are in 2026. Each cell gives burn-log counts and shares, rounded to two decimals. `share_source` in the verifier's report preserves each exact ingress source and `burn_from` preserves the actual ERC-20 log sender.

| Bucket | Burn from | Reviewer window logs / USTB | Wider window logs / USTB | Selected window logs / USTB |
| --- | --- | ---: | ---: | ---: |
| Direct manager payment | RedemptionIdle `0x4c21…54cf` | 1 / 35,425.11 | 23 / 635,887.75 | 5 / 89,047.52 |
| Routed manager payment | RedemptionIdle `0x4c21…54cf` | 10 / 92,531.23 | 143 / 364,153.86 | 10 / 517.45 |
| Standalone offchain redeem | Calling wallet `0x6435…09ce` in the cohort | 5 / 55,048.45 | 24 / 333,765.83 | 1 / 5,391.26 |
| Midas treasury withdrawals | Midas vault `0x569d…f0ec` | 2 / 1,911,251.00 | 2 / 1,911,251.00 | 0 / 0 |
| Book entry | Source wallet | 4 / 306,719.83 | 12 / 414,123.13 | 0 / 0 |
| Unclassified | See source rows | 0 / 0 | 6 / 29,913.75 | 0 / 0 |
| **Total** | | **22 / 2,400,975.62** | **210 / 3,689,095.32** | **16 / 94,956.24** |

The instant share of burned USTB was **5.329%, 27.108%, and 94.322%** in the reviewer, wider, and selected windows respectively. The five reviewer-window and one selected-window standalone burns are all among the 24 paired burns. The wider window has **24** standalone burns, and all 24 were searched and paired. These are burn-log denominators. Transfer-agent records would be needed to count requests that never burned or to estimate a fund-wide payout rate.

### OUSG comparison

The same ledger filters found **zero OUSG burns (zero shares)** in the reviewer and selected windows. The wider interval contains **one** OUSG burn of **8,522.243054371910686893 shares**, paired with **999,978.967104 USDC** in the same transaction. It is the same receipt used in the kill test and 400-block replay. The reviewer-window denominator yields no ratio, and the wider-window denominator has a single observation. The public count has no implications for standard-route requests or deposits delivered to a manager without a burn. [Full payer, source and raw share breakdown](METHOD.md#shared-burn-census-and-cross-wallet-search)

### The largest Midas withdrawal

At block **26,491,715**, log **769** burns **1,911,241 USTB** from [Midas’s mTBILL instant redemption vault](SOURCES.md#intermediary-contracts), **79.603%** of the reviewer-window shares. The admin transaction calls `withdrawToken(USTB, 1911241000000, USTB)`. Log 770 records USTB’s `OffchainRedeem` marker and log **771** corroborates the vault withdrawal. The vault used the same method for **10 USTB** at block 26,491,567. The USDC amount search screens the large withdrawal. The USTB token address acts as the redemption destination for this call. Whether the transfer agent accepted either withdrawal as a redemption or moved shares to book entry remains unknown. [Large receipt](https://eth.blockscout.com/tx/0xfe64c2d07bf02f0f63b261977ada008149ae97dcc45cd27cbcee1de50cf5f70c) · [Small receipt](https://eth.blockscout.com/tx/0x40116b5a9a28e7e81a501a0fe1020a77108140f26697ed628be1748dc8d1e303)

In the reviewer window, two Midas instant payouts burned another **88,580.265469 USTB** from the manager after vault ingress. Together with its two withdrawals, **83.292%** of the interval’s burned USTB was sourced from Midas. In the wider interval that share fell to **54.301%**. Treating all those burns as investor exits would mix the vault’s activity with fund-level request and settlement records.

**Later credit.** The bounded scan records **1,104,156 canonical USDC transfers** across **12,268 blocks**, from 26,491,716 through 26,503,983 (November 27 03:53:59 UTC). The search found **one** transfer in the ±0.02 USDC band around the gross proxy of **21,581,859.513906 USDC**. At block **26,493,242**, log **174**, the sender from the 24-burn cohort (a high-volume USDC minter) transferred **21,581,859.51 USDC** to `0x8c89ddb8e8c64325ea2728828e7b1185c89efe9c`, **1,527 blocks or 18,384 seconds (5 h 6 m 24 s)** after the large withdrawal. The destination differs from both the vault and the recurring cohort payee. The receipt records a direct USDC transfer. The candidate was the only substantive credit to the third wallet within the bounded follow-up. Its three other credits were all below one USDC. The vault itself received **12** credits totaling **5,859.215244 USDC** after the withdrawal through the same cutoff, each from RedemptionIdle and accounted for by the 12 separate instant route payouts. [Candidate receipt](https://eth.blockscout.com/tx/0xf44e1a04b212c189ae95025ea5333b5f56a6d5fa4ed8fde72d20a64065a48dcc) · [Reproduction](METHOD.md#shared-burn-census-and-cross-wallet-search)

**Inference.** The exact amount alone is evidence of a possible cash leg after the large withdrawal, to an otherwise unrelated wallet. The sender repeats the regular-route sender, but it is a high-volume USDC minter and adds no linking weight. This is one vault observation. Payout instructions, wallet ownership, whether the transfer agent accepted the withdrawal as a redemption, and legal settlement remain unknown. The pinned search covers about **41 hours** after the burn.

**Seven-day follow-up, run December 22, 2026.** The full seven days cover blocks **26,491,716–26,541,952**, ending before December 2 at 10:51:47 UTC. Across **4,222,233** canonical USDC transfers, the search found the same single in-band transfer and no other. The third wallet received one more credit above one USDC in that period: **8,518.114568 USDC** at block 26,535,908 from a different sender, outside the amount band. dRPC and Nodies agreed on every log read, because BlockPI timed out on these blocks. All 490 full 25-block chunks shared with the pinned scan match it exactly. The longer window does not change the inference or its limits. [Evidence](../evidence/vault-seven-day.json)

### Intermediary route comparison

| Reviewer-window USTB share source and immediate USDC payee | Routed burn logs | USTB shares | USDC to intermediary |
| --- | ---: | ---: | ---: |
| Midas mTBILL vault `0x569d7dccbf6923350521ecbc28a555a500c4f0ec` | 2 | 88,580.265469 | 1,000,199.724734 |
| FraxNet coordinator `0x19d7df1387e7722fccce2aab4b7ffc72e6592934` | 8 | 3,950.966819 | 44,613.644303 |

Across the wider interval, **143 of the 166** same-transaction payouts were routed, **106** through the Frax coordinator, **21** through the Midas vault and **16** to two other payees. The counts come from `comparisons.week.USTB.sources` in the offline report. [Command](METHOD.md#shared-burn-census-and-cross-wallet-search)

```sh
python -m scripts.verify_redemption_study | jq -r '.comparisons.week.USTB.sources[] | select(.bucket=="matched_routed") | [.share_source,.logs] | @tsv'
```

**Midas.** The official registry names the vault. The deployed `RedemptionVaultWithUSTB` calls USTB's instant manager when its USDC balance is insufficient. At block 26,486,484, mTBILL burned at log 273, the manager paid the vault at log 277, and the vault then sent USDC to another contract at log 281. This is evidence of an mTBILL flow drawing on USTB liquidity. It leaves ultimate entitlement unknown. [Midas source and runtime provenance](SOURCES.md#intermediary-contracts)

**Frax.** The coordinator’s verified `redeemRWA` uses an frxUSD custodian and returns USDC. At block 26,489,090, frxUSD moved to the coordinator and burned at logs 255 and 257, USTB came from the Frax USTB custodian at log 259, and USDC came back from RedemptionIdle at log 264. The coordinator transferred that USDC to the top-level contract at log 268, with subsequent swaps visible. Follow the fund-to-coordinator leg separately from any later trade or beneficiary attribution. [Full Frax receipt](https://eth.blockscout.com/tx/0x678fa4d2c9a39d11efbb1249039f1ee643995e9285e2c08d3dce68ec9eb93a2a) · [Frax source and runtime provenance](SOURCES.md#intermediary-contracts)


## Prior art and what this adds

- **RWA.xyz Treasury Funds** charts market-level fund flows, holders and transfer volume. The view does not pair the individual USTB burn and manager cash leg needed for this timing question. [Treasury tracker](https://app.rwa.xyz/treasuries)
- **Superstate USTB** publishes NAV, AUM and a network breakdown that includes book entry. Those balances give context for burn activity. Attribution needs the exact burn and corresponding USDC receipt. [USTB asset dashboard](https://superstate.com/assets/ustb)
- **Ondo OUSG** publishes TVL, constituent holdings and links to administrator attestations. Those disclosures describe portfolio exposure. The exact OUSG USDC credit is evidenced by its manager transaction. [OUSG portfolio dashboard](https://ondo.finance/ousg)

For an investor comparing exits, the relevant clocks are route availability, acceptance and cash receipt. The USTB and OUSG instant receipts measure the manager payment after successful execution. The regular USTB pattern measures burn to credit for one wallet. BUIDL's wire cutoff and BENJI's bank-payment terms describe different stages, and USYC and USDY document capacity-dependent routes.

For a fund or risk team, the Midas and Frax routes put USTB liquidity behind other tokens. Separate direct and delegated liquidity in exposure and reconciliation reports. Carry the request identifier, accepted NAV, payout instructions, fiat or chain payment reference, and immediate versus ultimate beneficiary if available. Burn totals can swing with treasury movements even when redemptions by investors are unmeasured.


## Six-product route comparison as of 2026-11-26

The pinned Ethereum receipts verify OUSG’s direct instant route and USTB’s direct and routed manager payouts. The other four products have documentary coverage in this original slice. The [December follow-up](OPERATIONS.md#additional-product-receipts) separately checks one USYC receipt and one USDY receipt. USDY is a tokenized note included as a comparator.

| Product | Stated primary request, cutoff and payment | Availability and status of terms | Observed payout and public evidence gap |
| --- | --- | --- | --- |
| **BENJI / FOBXX** | App or institutional portal requests can be entered anytime. The prospectus says processing occurs during normal business hours on business days, typically by the next business day after a proper, good-order request. Orders price at the next computed NAV, with a normal 5 p.m. ET final NAV and possible early closes. The prospectus describes sending USD by ACH or Fedwire within seven days of a proper request, subject to exceptions such as recently purchased shares awaiting cleared funds. | Public Aug. 1, 2026 prospectus. Franklin's June 2024 launch describes a separate Zero Hash conversion of USD sale proceeds to USDC for certain institutional wallets. The launch allowed conversion requests anytime. Current wallet-level access and conversion timing are unverified. [BENJI sources](SOURCES.md#benji) | No receipt sample. The transfer agent's blockchain-integrated share records can show token activity. A bank payout requires bank or agent records, and any separate USDC conversion needs a link to the specific redemption. |
| **BUIDL** | Securitize's Mar. 20, 2025 distributor submission describes sending tokens to the transfer agent's redemption wallet and a good-order window of 8 a.m.–3 p.m. ET on a business day. The agent must deem the transfer final and reflect it in the fund's records. Same-day USD wire processing is stated by the cutoff, with payment during the next fund operating day after cutoff and best-efforts intraday processing. The submission states a $250,000 minimum except for a full redemption and summarizes daily redemption via USD or USDC. Its detailed workflow gives the USD wire clock. The submission leaves the processing clock and mechanism for any primary USDC redemption unspecified. Wire processing and bank credit are separate events. | Dated distributor description. Current private placement and signed subscription terms remain unverified. Circle's 2024 USDC purchase facility was described as discretionary in 2025. UniswapX announced eligible bilateral trades in Feb. 2026, subject to quotes. Securitize and Ethena announced a live, capacity-limited stablecoin exchange facility in Nov. 2026. These are documented share exits. Live quotes, balances and current Circle access were outside this check. [BUIDL sources](SOURCES.md#buidl) | No primary receipt sample. A send to the redemption wallet can show token delivery. The transfer agent's acceptance, account-of-record wire and any primary USDC settlement require route-specific evidence. A secondary share sale may show a USDC transfer and continuing share ownership. |
| **USYC** | An onboarded, entitled wallet can request USDC through Circle's Teller around the clock. Circle's integration guidance describes approximately one block time below instant capacity and T+0 or T+1 above it. A redemption cutoff or a precise clock for the above-capacity tier was unverified. The support page's 2 p.m. EST cutoff applies to manual subscriptions. | Circle's public product/support descriptions. Access is restricted to eligible non-U.S. investors. Capacity, permissions and network conditions affect execution. [USYC sources](SOURCES.md#usyc) | No receipt sample. The documented Ethereum Teller and token give a starting point for matching USDC. Above-capacity and cross-chain flows need route-specific evidence of entitlement and settlement, and the fund register is a separate record. |
| **USDY** | Eligible registered wallets can call the issuer's InstantManager for an onchain payout. Ondo lists USDC on Ethereum, USDT on BSC and OUSD on Tempo. Larger or unsupported instant requests use individually reviewed routes where supported. The legacy LLC wire option requires non-US bank details. A current standard/manual cutoff or payment window was unverified. | Ondo's Nov. 3, 2026 update describes around-the-clock instant access subject to downtime. Its docs specify live-liquidity and per-user/global limits, manual-only networks and Aptos/Noble wind-down. For Ondo Global Markets (BVI) Limited, issuer policy excludes U.S. persons and other prohibited jurisdictions from subscribing, acquiring or redeeming USDY, applies professional or qualified investor criteria for issuance in specified jurisdictions, and also applies KYC and contractual eligibility. Applicable USDY-specific offering and legacy agreement terms remain unverified. [USDY sources](SOURCES.md#usdy) | No receipt sample. The documented Ethereum InstantManager gives a candidate payout route. A manual or wire payout would require a claim-to-payment link. Burns of wrapped or bridged representations need their own classification. |
| **OUSG** | Onboarded investors can submit the instant USDC redemption on Ethereum. Ondo describes atomic settlement around the clock, subject to individual and global limits and liquidity. The documented redemption minimums are $5,000 instant and $50,000 non-instant, with the guide mentioning a small initial test by arrangement. For non-instant redemptions, tokens sent before 4 p.m. ET typically pay the next business day. Later submissions typically roll the request to the next business day, with payout the day after that. Ondo defines a business day by NYSE opening. The timing FAQ calls the non-instant payout funds without specifying a rail there. | Public guides and disclosures limit access to accredited investors who are also qualified purchasers. Ondo links an offering-document folder. The folder returned a sign-in page to the unauthenticated request, and the underlying terms remain unverified. [OUSG sources](SOURCES.md#ousg) | One atomic Ethereum burn and USDC payout in the wider census, also the selected case and 400-block match. Zero burns in the reviewer window. Standard requests, payments and other deployments were unmeasured. |
| **USTB** | Invesco's fund uses Superstate's portal for redemption instructions and payout destination. For the regular route, Superstate prices the redemption at NAV when shares are received. It describes immediate USDC, including on non-business days subject to liquidity, and same-day USD to a bank account for requests received before 1 p.m. ET. The Ethereum Protocol Redeem pays USDC in one transaction. The separate redemption address or `offchainRedeem` initiates the regular workflow. The public fund guide gives no after-cutoff USD timetable. | Public transfer-agent guide and risk summary. Protocol Redeem depends on available liquidity and dynamic limits. Superstate points to investor-portal fund documents. Applicable offering terms remain unverified. [USTB sources](SOURCES.md#ustb) | The selected 1,850-block window has five direct matches, ten routed manager payouts and one standalone burn without USDC in its receipt. The 400-block backfill contains one additional direct match. The standalone cohort is one redeemer's 24 burns in the shared window, each with a later exact-value credit to a separate wallet 3.0–42.8 minutes after the burn, inferred by amount, timing and a single recurring payee. Private payout instructions and legal settlement remain unresolved. [Later credits](#later-usdc-credits) |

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

**Onchain fact.** OUSG log 365 names the redeemer `0x44cea07ff231a66cf3689cf4e4e1cf9f831e3988` and exact net USDC. Log 364 transfers that amount from the manager to the redeemer. Two equal amounts in logs 360 and 362 are funding hops. USTB log 480 names the payout recipient `0xcf25fedb1a51edc27dba47c87c28be1c983168fb` and net USDC, corroborated by calldata and log 477. The second USTB receipt has the corresponding event at 334 and payout at 331. In the routed receipt, USTB goes from `0x569d7dccbf6923350521ecbc28a555a500c4f0ec` to RedemptionIdle at log 275. The manager sends USDC back to that address at log 276, burns at 277, and emits `RedeemV2` at 279. The transaction sender and top-level target are different addresses. The receipt also records onward USDC transfers at 280 and 282 for 115.599024 USDC. The match stops at log 276, with ultimate entitlement and attribution beyond the manager leg unresolved. [Pinned receipts and live commands](METHOD.md#reproduce)

**Arithmetic.** Divide integer share amounts by 10^18 for OUSG and 10^6 for USTB. Divide integer USDC amounts by 10^6. The same mined transaction and block timestamp contain each pair of matched logs. Log indices show ordering, with no sub-block timestamp.

**Issuer statement.** Ondo describes its OUSG instant redemption as atomic, subject to route limits. Superstate describes the Ethereum USTB Protocol Redeem as one transaction with USDC drawn from available liquidity. These specific successful receipts follow the stated instant mechanics. See the issuer docs in [Sources](SOURCES.md).

**Legal and offering terms.** This slice uses public issuer documentation and USTB's public risk summary. The executed or governing documents for these investors were outside the check. A public timing description gives the route's stated operation.

**Interpretation.** The direct receipts clear a two-fund existence gate for publicly observable primary redemptions. Successful atomic cases do not estimate request-to-payment delays, success rates, liquidity availability, legal timing compliance, or underlying asset settlement. The sample was selected for evidence of the instant routes. The [historical receipt figure](../evidence/receipt-matches.png) depicts those seven selected cases.

## False matches

| Receipt | Why it is excluded |
| --- | --- |
| [USTB standalone offchain redeem](https://eth.blockscout.com/tx/0xaf4940317416a362d490f96c0d350aa1b1c80395e3ab5d8506fbde91b841856a), block 26,501,128 | Share burn of 5,391.263686 USTB and `OffchainRedeem` at logs 504–505. The full receipt contains no USDC payout. The later cross-wallet search finds a separate credit matching the gross oracle value. |
| [USTB liquidity sweep](https://eth.blockscout.com/tx/0x4a22c486cc31669251eecfb6865a765225fc29722f3609309930e9c94c3c92c3), block 26,493,455 | The same manager paid 486,562.930000 USDC at log 715 via a treasury withdrawal with no redemption event or burn. |
| [OUSG subscription](https://eth.blockscout.com/tx/0x0aa389a7b780e61c173c53d6d030ed554086f0d0c556444ff057cff7abd5250f), block 26,493,013 | Same manager, share token, USDC and caller as the OUSG positive case. USDC moves in and OUSG is minted at log 272. |
| [Circle's BUIDL facility](https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors) | Circle describes buying BUIDL on the secondary market. This classification concerns the described facility. BUIDL primary receipts were beyond the slice. |

The matcher rejects the three pinned transaction controls. Mutation tests also reject a missing OUSG payout despite the two equal funding hops, an incorrect payer, recipient, asset or burn amount, an ambiguous duplicate payout, and failed transaction status. The explicit USTB case onchain sends to its caller. A synthetic test verifies the distinct-recipient branch separately.

## Search limits

The named live check covers seven receipts and two 21-block event windows in [Method](METHOD.md). Three positive USTB receipts and one USTB control also appear in the selected USTB burn window below. The shared Ethereum USTB/OUSG census and later USTB search extend that receipt gate. Non-Ethereum routes and BUIDL primary, BENJI, USDY and USYC were outside the ledger search. Their table rows use route documents. Matchability remains unknown for each uncovered route.

## Selected USTB burn window

For each of the two USTB windows, dRPC and BlockPI agreed on the zero-recipient Transfer logs. PublicNode supplied complete receipts, transaction inputs and block timestamps. The endpoint proxy implementations and their runtime hashes match the historical code pins. The selected window has 16 burns in 16 transactions and the reviewer window has 22 burns in 22 transactions. Neither returned zero-to-zero logs.

The [selected-window row pin](../evidence/ustb-selected-burns.json) and [selected inputs](../evidence/ustb-selected-inputs.json) identify each burn by block hash, transaction hash and log index. Every routed payout in the selected interval went to the same manager-designated intermediary, `0x569d7dccbf6923350521ecbc28a555a500c4f0ec`. [Independent replay](METHOD.md#reproduce-both-ustb-windows) · [Denominators and comparison](#burn-counts-and-shares-by-window)

## Later USDC credits

The regular-route cohort is **every** standalone USTB `offchainRedeem` burn in the shared census, blocks **26,450,000–26,503,983** (November 19 15:23:35 to November 27 03:53:59 UTC). That is **24 burns, all by `0x6435f5ec3c6184816b974811eaab539940dd09ce`**, so every statement below describes one redeemer. Earlier revisions searched only the last 15 (from block 26,478,000) and reported them as the regular route. The nine earlier burns were added after the round-4 review and show the same pattern. The route is USDC sender `0x55fe002aeff02f77364de339a1292923a15844b8` to payee `0x101f59e773a4f839443a7c91a3a0461e382ef1cc`. The live search starts with **every** canonical USDC Transfer in the candidate blocks, across all recipients. [Exact search and public commands](METHOD.md#shared-burn-census-and-cross-wallet-search)

```sh
python -m scripts.verify_redemption_study |
  jq '{standalone, midas, pairs: [.pairs[] | {burn_block, burn_tx, credit, seconds}]}'
```

**Search window.** The window is a parameter, pinned in the evidence file: **50 blocks before and 300 blocks (about an hour) after** each burn. Earlier revisions used 50 blocks (about 10 minutes) after the burn, which capped every observable lag. The search covers **785,440 USDC transfers across 7,116 blocks**. The longest lag found is 214 blocks, inside the window, and every burn paired. A credit later than 300 blocks would still be missed.

**Ledger observation.** All 24 burns have one exact-value credit on the route, **15–214 blocks, or 180–2,568 seconds (3.0–42.8 minutes)**, after the burn. The median is **216 seconds (3.6 minutes)**. Twenty-one lags are 15–21 blocks (180–252 seconds). The other three are 36 blocks (432 seconds), 45 blocks (540 seconds) and 214 blocks (2,568 seconds). Size does not explain the slow ones: a 502,994.22 USDC burn was credited in 17 blocks, while the 214-block lag followed a 587,000.00 USDC burn. For example, **50,599.19 USDC** followed block **26,486,685** by **17 blocks (204 seconds)**. Each credit is within one cent of the gross proxy. The destination audit over the same 53,984 blocks finds 29 credits to the payee. Twenty-four are the paired credits. Five are dust of 0.000111–0.000608 USDC from `0x0fc387865e04d9141ca399f166f6f7bb391f1034`. None is above 1,000 USDC. The historical USDC contract reports the sender as an authorized minter at all 24 credit blocks. [USDC role evidence](SOURCES.md#intermediary-contracts)

**What links a burn to a credit.** The inference rests on three things: the exact amount (within ±0.02 USDC at full oracle precision), the timing after the burn, and a single recurring payee that received only these 24 substantive credits. The repetition of the sender is not evidence. `0x55fe…44b8` is an authorized USDC minter with high volume. In the same 53,984 blocks it made **13,730 USDC transfers to 751 distinct recipients**, 4,402 of them above 1,000 USDC to addresses other than the payee. Its most repeated amount to others is 10 USDC (139 times). We describe it as a high-volume mint and redeem operations address and assign no owner.

**Chance and collisions.** Run `python -m scripts.amount_collisions` for every number in this paragraph. Shifting each burn's gross value by ±2% and ±5% and repeating the amount search over each burn's real window (96 burn windows) finds **4 in-band transfers, a mean of 0.042 per window**. That rate describes typical, non-round amounts only. It is not the chance for every burn, because shifting a round amount by a few percent moves it off the round value. The real search returns **99 later in-band transfers for 24 burns**: the 24 route credits, **18** onward transfers of the same amount from the payee to `0x0fc356edfbe4248b5dc8dbb84355da39de391034` (17–281 blocks after the credit), and **57 unrelated transfers**. The 57 sit on four burns: **33** on the 100,000.00 USDC burn, **12** on 200,000.02, **10** on 250,000.00 and **2** on 115,004.26 (about 2.4 unrelated transfers per window across all 24, roughly 57 times the placebo rate).

- **Identified by amount and timing.** For **20 of the 24 burns** no unrelated transfer in the amount band appears in the window. Four of these have no other in-band transfer at all, and 16 also show the payee forwarding the same amount onward after the credit. The credit is the earlier transfer.
- **Rely on the recurring payee.** For the **four collided burns** (100,000.00, 115,004.26, 200,000.02 and 250,000.00 USDC) the amount does not single out the credit. Each is paired because the same sender and payee pair recurs across the cohort (the corridor rule in [Method](METHOD.md#shared-burn-census-and-cross-wallet-search)). Treat those four as inferred from the payee, not the amount.

The onward count covers only the search window: **18 of the 24** credits were forwarded in the same amount to `0x0fc356…1034` within 300 blocks, and a later or split forward would be missed. Two in-band transfers occurred in or before a burn block, none on the route. The recurring sender and payee pair gives one later hit per burn, with no credit reused. Splitting the 24 burns chronologically into two halves recovers the same pair in each half. The onward address has the same leading and trailing hex digits as the dust sender above, which is consistent with address poisoning. Each competing transfer is retained in the pinned output.

**The forwarding address also paid the burning wallet.** In the pinned same-wallet control, the four substantive credits to the burning wallet (581,319.70, 50,164.74, 120,248.22 and 752,244.73 USDC) all came from `0x0fc356…1034`, the same address that received the payee's onward transfers. These are observed transfers between the same addresses (burner ← `0x0fc356…1034` ← payee ← minter), not a traced flow of the same funds: none of the four burner credits equals an amount the payee forwarded, and the nearest of the payee's 18 in-window onward transfers lies 253 blocks after the first credit, 1,374 blocks before the second, 92 blocks before the third and 322 blocks after the fourth. The chain links addresses, not specific funds. It does not say who owns any of them, and the burner credits are not shown to be redemption proceeds. `python -m scripts.amount_collisions` prints these amounts, senders and block distances from the pin.

**Out-of-sample check.** The round-4 reviewer ran a separate search with keyless dRPC reads and found exact-value credits for the nine burns the previous revision had not searched, at 19, 19, 17, 16, 36, 45, 214, 15 and 19 blocks. This revision's pinned search returns the same nine lags.

**Attribution and terms.** The repeated one-to-one amount-and-time pattern is evidence of a likely related cash leg for this wallet's burn activity. The source and destination wallets' owners, final beneficiary, portal instructions, accepted NAV and legal settlement remain unknown. Superstate describes regular USDC availability subject to liquidity and lets the user choose a destination. The observed clock begins at the burn. The time between the private request and the burn could differ from the minutes measured here. The pattern describes one redeemer, so it does not give a clock for the regular route in general. [Issuer timing and conditions](SOURCES.md#ustb)

### Superseded same-wallet candidate

This is the historical same-wallet control, kept to show why a recipient-restricted screen misses the payout. It found **12 distinct canonical USDC credits** across six searches with overlapping follow-up. **Eight were dust** of **0.0001–0.001 USDC** and **four were substantive** under the one-USDC rule. The dust amounts are real transfers from the Circle token contract. Six transfers came from a contract whose implementation Blockscout names `Poisoner`. Two came from a sender with the same opening and closing hex digits. This is consistent with address poisoning. Intent remains unknown. [Sender evidence](SOURCES.md#intermediary-contracts) [Historical negative-control pin](../evidence/ustb-delayed-usdc.json)

One substantive credit of **50,164.74 USDC** from `0x0fc356edfbe4248b5dc8dbb84355da39de391034` reached the burning wallet **26,556 seconds** after block 26,486,685. It was **0.859% below** the oracle estimate and falls outside the cross-wallet amount band. Treat it as a superseded alternate candidate. The same address received the payee's onward transfers described above, and all four substantive credits to the burning wallet came from it. The closer amount arrived at another wallet 17 blocks after the burn. A transfer to the burner also needs a transaction-level link to the redemption. [Alternate receipt](https://eth.blockscout.com/tx/0xa18f8fbba887f2d4859e9588c0ba38d16076ce79d8377198a27319af2d0fe031)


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

The OUSG burn is the case above. The [additional USTB receipt](https://eth.blockscout.com/tx/0xf9d94e0e303e793faab0a82764ae93444e583f6d6b52ee5af7b6d441afb7e233) at block **26,477,933**, 12:47:59 UTC, burned **53,145.062815 USTB** at log **847**. USDC log **846** paid **600,000.212582 USDC** from RedemptionIdle to the contract-designated recipient `0xb677a382df95060fcf0f4fe6e43736f86c23d045`. Flashbots returned both burns on a per-fund transfer scan of the first 50 blocks. PublicNode independently returned the burn and payout log payloads in both receipts. See [independent checks](SOURCES.md#logger-rpc-and-independent-checks).

**Arithmetic.** The match denominator is the two burn logs in the shared 400-block window. Each burn and payout pair shares a transaction and block timestamp. The OUSG payout is six log indices after its burn. The USTB payout precedes its burn by one log index.

**Issuer statements and offering terms.** The instant mechanics are the same issuer-documented routes described above. Governing terms for the specific investors remain outside this slice.

**Interpretation.** This is a seeded engineering sample with two burn events. Its coverage verifies this interval's filtered ledger evidence. A population match rate, redemption delay distribution, and year-end performance remain unmeasured.

## Year-end baseline and limits

The planned prewindow baseline is **November 30, 2026 UTC**, using the same matcher, filters, evidence of completeness and deployment checks as the December 1 through January 7 capture. Neither has observations yet. The earlier 400-block replay and 1,850-block USTB audit are seeded engineering samples. The reviewer’s separate window is an additional historical comparator. Report covered block counts, UTC dates and burn buckets, and compare matched manager payouts per covered block alongside the absolute counts. Keep unmatched burns, including potential bridge, book-entry and administrative activity, outside redemption-delay inference. A one-day reference has different calendar and traffic composition from the year-end window. A difference in counts alone cannot isolate year-end stress, liquidity or requests that failed or were delayed. [Capture and baseline commands](METHOD.md#manual-year-end-capture)
