# Results

## Historical kill test passed for two distinct funds

Three Ethereum receipts show an issuer-documented primary redemption with an attributable USDC payout in the same transaction. Each has a burn-to-payout difference of **0 blocks and 0 seconds at block-timestamp resolution**. USTB's payout log precedes the burn, as its contract source specifies. OUSG's burn precedes the payout.

| Fund and receipt | Ethereum block and UTC time | Shares burned | USDC paid | Burn → payout log indices |
| --- | --- | ---: | ---: | --- |
| [OUSG](https://eth.blockscout.com/tx/0xb82b8289d42addc5144afb834548fa7e1f5c16cce9cc420624fe5ef87a26ce76) | 26,477,930 · 2026-11-23 12:47:23 | 8,522.243054371910686893 | 999,978.967104 | 358 → 364 |
| [USTB, explicit recipient](https://eth.blockscout.com/tx/0x0f8f4b01b6bffe7d106631a53b5eae815dc1a6abab5647fd16498cdfeb3477a0) | 26,500,020 · 2026-11-26 14:37:59 | 500.000000 | 5,646.697000 | 478 → 477 |
| [USTB, caller as recipient](https://eth.blockscout.com/tx/0xef7c896bad69a9f30baab40513ec4e61530058492f99bdcad50f25656dba0f1a) | 26,500,961 · 2026-11-26 17:47:59 | 44,273.074197 | 500,000.044278 | 332 → 331 |

**Onchain fact.** OUSG log 365 names the redeemer `0x44cea07ff231a66cf3689cf4e4e1cf9f831e3988` and exact net USDC. Log 364 settles that amount from the manager to the redeemer. Two equal amounts in logs 360 and 362 are funding hops. USTB log 480 names the payout recipient `0xcf25fedb1a51edc27dba47c87c28be1c983168fb` and net USDC, corroborated by calldata and log 477. The second USTB receipt has the corresponding event at 334 and payout at 331. The three receipts and exact quantities can be rerun with `python scripts/kill_test.py --live`.

**Arithmetic.** Divide integer share amounts by 10^18 for OUSG and 10^6 for USTB. Divide integer USDC amounts by 10^6. The same mined transaction and block timestamp contain each pair of matched logs. Log indices show ordering, with no sub-block timestamp.

**Issuer statement.** Ondo describes its OUSG instant redemption as atomic, subject to route limits. Superstate describes the Ethereum USTB Protocol Redeem as one transaction with USDC drawn from available liquidity. These specific successful receipts follow the stated instant mechanics. See the issuer docs in [Sources](SOURCES.md).

**Legal and offering terms.** This slice uses public issuer documentation and USTB's public risk summary. The executed or governing documents for these investors were outside the check. A public timing description gives the route's stated operation.

**Interpretation.** The two matches clear an existence gate for publicly observable primary redemptions. Successful atomic cases do not estimate request-to-payment delays, success rates, liquidity availability, legal timing compliance, or underlying asset settlement. The sample was selected for evidence of the instant routes.

## False matches

| Receipt | Why it is excluded |
| --- | --- |
| [USTB standalone offchain redeem](https://eth.blockscout.com/tx/0xaf4940317416a362d490f96c0d350aa1b1c80395e3ab5d8506fbde91b841856a), block 26,501,128 | Share burn of 5,391.263686 USTB and `OffchainRedeem` at logs 504–505. The full receipt contains no USDC payout. It could settle later, to a destination identified by the portal. |
| [USTB liquidity sweep](https://eth.blockscout.com/tx/0x4a22c486cc31669251eecfb6865a765225fc29722f3609309930e9c94c3c92c3), block 26,493,455 | The same manager paid 486,562.930000 USDC at log 715 via a treasury withdrawal with no redemption event or burn. |
| [OUSG subscription](https://eth.blockscout.com/tx/0x0aa389a7b780e61c173c53d6d030ed554086f0d0c556444ff057cff7abd5250f), block 26,493,013 | Same manager, share token, USDC and caller as the OUSG positive case. USDC moves in and OUSG is minted at log 272. |
| [Circle's BUIDL facility](https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors) | Circle describes buying BUIDL on the secondary market. This classification concerns the described facility. BUIDL primary receipts were beyond the slice. |

The matcher rejects the three pinned transaction controls. Mutation tests also reject a missing OUSG payout despite the two equal funding hops, an incorrect payer, recipient, asset or burn amount, an ambiguous duplicate payout, and failed transaction status. The explicit USTB case onchain sends to its caller. A synthetic test verifies the distinct-recipient branch separately.

## Search limits

The live check covers the six named receipts, plus the two 21-block event windows in [Method](METHOD.md). USTB's second receipt checks the other supported call and counts toward the same fund. Standard and non-Ethereum routes and the other named candidates (BUIDL primary, BENJI, USDY, USYC) were outside the search once the two-fund gate passed. The evidence supports no conclusion about whether their primary payouts can be matched.

## Manual logger spot checks

The 50-block finalized scan of **26,501,100–26,501,149** found one USTB burn, zero OUSG burns and zero mints across both tokens. It retained the standalone USTB burn at block 26,501,128, log 504, as one unmatched USTB burn. Its receipt and 5,391.263686-share amount appear in [False matches](#false-matches). The logger records the reason as `outside the two direct instant routes`.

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
