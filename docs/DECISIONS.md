# Decisions

## 2026-11-26

- Count distinct funds only when the burn and specific payout to the entitled recipient can be attributed to the same redemption. A matching amount or timestamp alone cannot establish that link.
- Test the gate before expanding historical coverage. Report the actual search scope even if the gate fails. A failed data request leaves coverage unknown.
- Build the manual capture entry point early as requested. Recurring execution requires a separate timer decision by Rahil.
- Use serial Sol build slices, Astra verification and local commits, then one independent Sonnet review. Keep public drafts local.
- Require agreement between two keyless RPC endpoints for finalized range logs. Store empty chunks alongside event-bearing chunks so a failed read cannot be recorded as zero activity.
- Freeze the logger's test backfill as the first 400 fully checked blocks of the backfill, starting ten blocks before the OUSG kill-test match. The optional extension was deferred. Treat coverage within those bounds as the denominator for each fund.

- Date the comparison to the public sources checked on Nov. 26. Use the BENJI prospectus for the public fund terms, and label the other products' operating descriptions, dated releases and risk summaries by source type. Form D notices and general platform disclosures supply no redemption terms. The BVI Ondo Stocks base prospectus checked during research does not identify USDY, so its generic timing stays out of the USDY row.
- Keep the BUIDL wire workflow distinct from the Circle purchase facility, the UniswapX trade route and the newer Ethena-supported stablecoin exchange. Use the March 2025 distributor submission for the dated wire cutoff. Record launch evidence and leave current wallet access and capacities unmeasured.
- Preserve three kinds of counts. The documentary review has six products. The original purposive receipt gate had six named receipts, with three matches across two products and three controls. Superseded by the 2ce2052 Sonnet repair, which pinned seven named receipts, with four matches and three controls. The finalized backfill has two burn logs across the two scanned products within 400 shared blocks, including the repeated OUSG receipt. Keep the separate logger spot checks outside those denominators.
- Use the FEDS Note's March 2023 USDC case as motivation for distinguishing direct redemption from secondary trading. Keep the verified GENIUS effective date in source context, with no publication rationale tied to redemption terms or year-end timing.

### Sonnet review and single repair at a3c42da

| Finding | Disposition |
| --- | --- |
| Direct-only USTB matching missed real routed payouts. | Authenticate the RedemptionIdle emitter and require a uniquely isolated, ordered set of exact legs. Pin block 26,499,700 and test forged emitters, missing legs, multiple legs and recipient scope. Record only the manager-designated payee. Re-read all 16 burns in the review window using two public log feeds and full receipts, and pin the 5 direct, 10 routed and 1 standalone classifications. |
| Supply burns can reflect bridging, book entry or administration. | Label known USTB markers and keep unresolved burns visible. Mark delayed settlement and payout attribution as unknown. Use a separately scoped November 30 UTC prewindow baseline, with calendar, sample-selection and causality limits. |
| Zero block lag was implicit in the method. | State that same-transaction matching mechanically forces zero lag. Keep log order and request-to-payment delay separate. |
| BUIDL’s dated submission also describes a minimum and USD/USDC exits. | Record $250,000 except on full redemption and daily USD/USDC wording. Keep the detailed USD wire clock and discretionary Circle purchase distinct. Date the draft and leave the primary USDC mechanism and private terms unresolved. |
| Capture interruptions, deployment changes and completion needed operator checks. | Document runtime and manual catch-up capacity, add concrete registry and implementation checks, and derive offline completeness from stored coverage and date boundary evidence. Preserve v1 data and pin the separate v2 replay. |
| OUSG and USDY access claims and draft counts needed tighter sourcing. | Verify $5,000 instant and $50,000 non-instant OUSG redemption minima, disclose the offering-folder sign-in and unverified terms, cite Ondo’s USDY eligibility policy, and use the exact named and contiguous sample counts in the drafts. |

The seven named receipts, 1,850-block USTB audit and 400-block replay are separate views with identified overlaps. The routed receipt and selected burn window extend the study without changing its two-fund existence gate. No additional review round was opened.

Repair verification re-read the routed receipt, its historical runtime and explorer source pins, both window endpoints’ deployment state and the selected window’s 16 receipts. A fresh one-block v2 scan completed with the expected routed payee. Reclassifying the preserved local 400-block receipts produced a byte-identical v2 report. The offline receipt gate and targeted tests passed. The prepublication build and round-one review completed fresh v2 verification, as recorded below.

## 2026-11-27

- The prepublication builder and independent round-one reviewer completed `python -m scripts.verify_ustb_range` and the 400-block v2 [replay sequence](METHOD.md#replay-the-pinned-historical-backfill) at historical SHA `5fa1400d4b3aa910327a557f7ad51ec53203e3e0`. The two providers agreed on the 16 selected burns, and the replay matched the pinned JSON byte for byte with zero chunks committed on the third scan.
- Keep the original SHAs in the historical review record. The public-history rewrite changed commit identities. Separate the public packaging from the findings and repairs tracked in [Quality review](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/QUALITY.md).

## 2026-11-27 · Round-one gap repair

- Keep the independent reviewer’s exact consecutive-block comparison, and report each burn category by logs and shares alongside the activity-selected interval. Include all burns in the denominator. Preserve uncertainty about bookkeeping, later payment and ultimate beneficiaries. See [comparison and exact pins](RESULTS.md#reviewer-window-payout-share).
- Historical recipient-restricted control. Screen every standalone burn to the burning address through burn block + 7,200 or the last finalized block before the fixed historical cutoff. The short selected-window follow-up is explicitly right-censored. Retain all credits and distinguish the single amount-screen candidate from a linked payout. See [later-credit results](RESULTS.md#later-usdc-credits).
- Retire the selected-receipt figure from the README and use the window comparison table. Keep the historical file for existing links. Use public evidence links in the revised drafts.
- Return the same-transaction predicate from the classifier. Preserve the v2 logger wire format and verify the legacy replay byte for byte. Pin both windows’ public logs and receipts for offline replay, and fail if logs or providers disagree. Record publisher fingerprints and preserve the original round-one review files.

## 2026-11-27 · Capture and licensing

Rahil approved MIT for project code and confirmed that the parent thread installed the hourly capture timer. The guarded interval starts November 30 UTC to include the baseline. Each activation runs at minute 15 UTC with one-second accuracy, persistence disabled and a 55-minute timeout. The January 8 catch-up, verification and report remain manual.

## 2026-11-27 · Quality loop stop

Round 2 scored 4/10 on ab2314f after round 1 scored 5/10. The rubric loop stops when the overall score fails to rise. This decline triggers that plateau rule. Round two logged seven agent-owned gaps and one time-owned gap. The [round-two review](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/QUALITY.md) records the state at that stop. Rahil subsequently reopened the loop.


## 2026-11-27 · Reopened repair

- Preserve the earlier review records. Publish updated findings only after the new evidence reproduces. A new score requires a fresh independent assessment of the delivered head.
- Derive the regular-route candidate universe from every canonical USDC transfer near each burn. Use recipients and senders only after the amount screen. Retain the same-wallet scan as a control and supersede the seven-hour candidate.
- Extend the burn denominator to a shared USTB and OUSG interval of more than seven days. The comparative OUSG result is sparse. Preserve the original logger v2 classifications and add receipt-backed source and withdrawal labels in the research report.
- Use primary registry and deployed-code evidence to identify the Midas vault and Frax coordinator. Distinguish the permissioned withdrawal from evidence of a fund-level cash leg. Follow the seven-day elapsed-time bound after finality.
- Replace the selected-receipt figure with the observed lag distribution. Proofline 1.0.0, 20 words, a shared linear seconds axis, and distinct marks for the same-transaction reference and 15 inferred pairs. Dataviz text contrast checks passed at 13.20:1 on paper and 12.82:1 on the accent. The 1,200 × 490 export and its 342-pixel reduction were visually inspected. The PNG SHA-256 is `842b0bcd4673fc9b037181d76b416c31f16fabd9e655a018243c7a5254165196`. The figure brief passes. The chart title names the measure and its marks and labels carry the result. Readability was self-checked at feed width. Visual approval remains with Rahil.

## 2026-11-27 · Public RPC sourcing correction

- Restore the original brief’s explicit Tenderly prohibition. The first historical study build used Tenderly after the publication scrub omitted the restriction. Preserve the sourcing record, replace the operational reads, and use fresh permitted feeds to verify the affected evidence before publication.
- Keep only projections needed for the findings in the new pins. Exclude unrelated router calldata and log payloads. Retain the log positions needed to check ordering, the two intermediary token legs and the full normalized scan digests used for live comparison.

## 2026-11-28 · Round-two gap closure

Each agent-owned gap in `QUALITY.json` (round 2, 4/10 on `ab2314f`) maps to a repository location. The counts in this table describe the 15-burn cohort and are superseded by the [round-four repair](#2026-11-28--round-four-repair). The score is unchanged until a fresh independent review of the delivered head.

| Gap | Where it is closed |
| --- | --- |
| Pin the 15 burn-credit pairs | `evidence/ustb-cross-wallet.json` holds two-provider logs, headers, the oracle reads and receipts. `tests/test_verify_redemption_study.py` replays it offline and `python -m scripts.verify_redemption_study` re-reads it live. |
| Two-route headline | [README](../README.md) answer and "What this shows". |
| Seven-hour candidate | Relabeled [superseded same-wallet candidate](RESULTS.md#superseded-same-wallet-candidate). |
| Dust and substantive credits | Reported separately there, and the `dust_below_one_usdc` field in `verify_ustb_delayed`. |
| 0x569d and 0x19d7 | Midas `RedemptionVaultWithUSTB` and the Frax coordinator, [Intermediary route comparison](RESULTS.md#intermediary-route-comparison). |
| Recipient-agnostic exact-value search | Implemented in `verify_redemption_study` (191,284 transfers, 1,515 blocks, band of shares times oracle price plus or minus 0.02 USDC) and the 7-day vault follow-up. `verify_ustb_delayed` stays as the recipient-restricted control. |
| Mutation and band-edge tests | `tests/test_verify_ustb_delayed.py` and `tests/test_verify_redemption_study.py`. Fetch errors name the endpoint and retry once on 5xx in `tests/test_public_reads.py`. |
| Post drafts | Rewritten in `posts/DRAFTS.md` from these findings. |

Open: the independent re-review, Rahil's headline and design approval, the vault seven-day follow-up after December 2 10:51:47 UTC, and the year-end capture (time-owned).

## 2026-11-28 · Round-four repair

Round 4 scored 6/10 at `71af420`. The agent-owned gaps and their repairs:

- **Cohort.** Search all 24 standalone burns in the shared census (`REGULAR = WEEK`), not the 15 from a reviewer-chosen start. The nine earlier burns replicate the pattern (24 of 24 paired). Restate the title, answer, card and Draft 1 as one redeemer, with the full 3.0–42.8 minute range and the 3.6 minute median.
- **Window.** The 50-block (about 10 minute) cap hid lags. `BEFORE = 50` and `AFTER = 300` are parameters, pinned in the evidence (`search.window`) and re-pinned with `--repin-credits --after-blocks N`. The longest lag, 214 blocks, is inside the window, and the 300-block cap is stated beside every lag claim.
- **Repeated sender.** Stop treating it as evidence. A pinned census shows `0x55fe…44b8` made 13,730 USDC transfers to 751 recipients in the study window. The link rests on the exact amount, the timing and a single recurring payee. The Midas candidate rests on the exact amount alone.
- **Chance hits.** Placebo prices (gross shifted by ±2% and ±5%) quantify unrelated in-band transfers: 4 in 96 burn windows. Round five corrected how this is read, see the [round-five repair](#2026-11-28--round-five-repair).
- **Receipts.** PublicNode no longer serves receipts older than about a week. Candidate receipts fall back to dRPC and Nodies in a fixed order. The live burn, kill-test and delayed-credit checks read pinned receipts from dRPC (December 22, 2026).
- **Card.** `scripts/figure.py` renders the card from the verifier report and `--check` validates plotted lags, title and subtitle against the report, text bounds, 20 words and contrast. The card title states the point and a log axis shows the tail.
- **Mutants.** `tests/test_census_and_payees.py` pins the routed split by share source, the Midas selector, pattern shares in the percentage, the burner-as-payee exclusion, tied corridors, same-block credits, the payout-above-gross guard and the one-USDC dust boundary, plus a SHA-256 of the whole replay report. All eight surviving mutants and four more edits were killed.
- **Left open.** The November 30 baseline and the December 1 to January 7 capture (time), the seven-day vault follow-up after 2026-12-02 10:51:47 UTC (time), and Rahil's headline, card and posting decisions. The hourly capture timer, its unit and `data/` files were not touched.


## 2026-11-28 · Round-five repair

Round 5 scored 7/10 at `f1c9cd9`. The agent-owned gaps and their repairs:

- **Placebo framing.** The shifted-price placebo (4 in 96 windows, 0.042 per window) is a rate for typical amounts, not the chance for every burn. The real windows hold 57 unrelated in-band transfers, all on four burns (100,000.00: 33; 200,000.02: 12; 250,000.00: 10; 115,004.26: 2). `python -m scripts.amount_collisions` prints these from the pin and `tests/test_amount_collisions.py` pins them. README, RESULTS and Draft 1 now say 20 of 24 burns have no unrelated same-amount transfer and four rest on the recurring payee.
- **Stale cohort text.** RESULTS no longer says 15-pair cohort; ROADMAP states the 24-burn state.
- **Forwarding address.** The 18 onward transfers to `0x0fc356…1034` are counted only inside the 300-block window, and RESULTS says so. All four substantive same-wallet credits to the burning wallet came from that address (pinned in `evidence/ustb-delayed-usdc.json`), which gives an onchain loop burner ← `0x0fc356…1034` ← payee ← minter with ownership unassigned. No new reads were needed.
- **Python and card.** Stdlib scripts and tests were run on 3.10, 3.12 and 3.14. The card needs 3.11 or later and `requirements-figure.txt` (numpy 2.3.5 from `a744230`), run on 3.12 and 3.14.
- **Mutants.** `scripts/mutation_probe.py` applies 27 one-line mutants (the ten surviving input checks from round 5 plus further guards and the collision rules) and kills all 27. One mutant, `order[-1] < event index` to `<=`, is equivalent because those are distinct logs, and is excluded. New negative tests cover the card word limit, contrast and dot distance, the payout minimum and zero payout, the manager-leg order, the receipt transaction index, the date-boundary timestamp and parent, the stored date stop, the placebo window ends and the non-positive lag guards.
- **Left open.** Time-owned captures (baseline, year-end, seven-day vault follow-up after 2026-12-02 10:51:47 UTC) and Rahil's headline, card and posting decisions. The hourly capture timer, its unit and `data/` were not touched.


## 2026-11-28 · Round-six repair

Round 6 scored 7/10 at `7ecc415`. The agent-owned gaps and their repairs:

- **Untested input checks.** New tests fail if the check is deleted: a status-0 receipt and a `removed: true` log in the logger and in the range verifier, a wrong chain ID in the logger (`finalized_header`) and in both range reads, a finalized head one block below the range end, a dot placed under text, and lags exactly at `X_MIN` and `X_MAX`. `scripts/mutation_probe.py` group `r6` applies 14 mutants for these and for the two collision-rule survivors (the unprinted mean rounding and the forward-address pick, now tested with two recipients). All 41 mutants are killed. With the dot-over-text test disabled the probe reports that mutant as a survivor.
- **Chain sentence.** RESULTS now says the chain links observed transfers between the same addresses, not a traced flow of the same funds. `python -m scripts.amount_collisions` prints the new `blocks_to_nearest_onward` for the four burner credits (253, -1,374, -92 and 322 blocks; positive when the payee's nearest in-window onward transfer is later).
- **Documentation.** The HANDOFF title and card wording, the ROADMAP header and current state, and STATE are refreshed.
- **Post kit.** Draft 1 is split into an instant-route post and a regular-route post. The regular-route post carries 24, 3–43 minutes and 3.6 minutes. The 7.5-day figure stays with the instant post, and the 20/24, four collided burns and 57 stay in RESULTS.
- **Left open.** Round 7 is the last review. Not agent-owned: Rahil's headline, card and posting decisions, and the time-owned baseline, year-end and seven-day vault captures. The hourly timer, its unit, `data/` and the logger's CLI were not touched.
