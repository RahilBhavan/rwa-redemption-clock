# Historical quality review

These reviews apply to earlier commits. The expanded analysis and website have not had an independent human review.

## Round 7 (final) · 9cb61a7

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builders were GPT-6.2 Sol and Astra, a different model family.
- Reviewed HEAD: `9cb61a7f744c5113eba8db5ae06acb4424dd6d44` (equal to `origin/main`)
- Reviewed at: 2026-11-28T23:51Z. This is the last round of the review loop.
- Overall: **7/10**, unchanged. Code is lowest. Evidence, documentation and post kit rose.

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 8 | Clear and correctly hedged in the body. The title says "one redeemer's USDC arrived", stating an inferred link as fact, and the answer paragraph is about 200 words. |
| Evidence | 9 | The chain is now stated as linked addresses, with block distances printed from the pin. Layers are kept apart. |
| Reproducibility | 10 | Offline report SHA `51fea4e9…` matches, the range replay and kill test pass, and the card hash matches. |
| Usefulness | 8 | No named prior art for measured burn-to-credit lag by route. One redeemer and one week; stress windows are time-owned. |
| Completeness | 9 | The study is delivered. Baseline, year-end window and vault follow-up are time-owned. |
| Documentation | 9 | Stale items fixed. Nit: `amount_only_unique_burns: 4` is printed undefined next to the README's "20 of 24". |
| Post kit | 9 | Draft 1 split; each post carries one claim and at most three numbers; links and card check pass. Headline approval is Rahil's. |
| Code | 7 | Every round-6 survivor now has a test (41/41), but fresh mutants killed 7 of 13: the logger's reorg and continuity guards are untested. |

### Independent rerun

- `python -m unittest discover -s tests` (uv venv Python 3.14, figure requirements, venv interpreter path): **109 tests OK**.
- `python -m scripts.verify_redemption_study` offline: SHA-256 `51fea4e9…`, equal to the pin. `verify_ustb_range --window all --offline` exits 0. `kill_test` passes on 2 funds.
- `python -m scripts.amount_collisions`: placebo 4/96; 99 in-band = 24 credits + 18 onward + 57 unrelated; 20 clean, 4 collided (33, 2, 10, 12); burner credits 4/4 from `0x0fc356…1034`; nearest onward transfers 253, −1,374, −92 and 322 blocks, as RESULTS states.
- `python -m scripts.figure --check`: passes; PNG hash `b87bb5df…`.
- `scripts/mutation_probe.py`: 41/41 killed.
- Spot checks: median 216 s; range 180–2,568 s; 21 lags ≤ 252 s; 166 = 143 + 23 of 210; 27.108% from raw shares; Midas 79.603%.
- `data/` and the hourly timer were not touched.

### Round-6 gaps

| Gap | Status |
| --- | --- |
| Code: receipt status, removed logs, chain ID, finality, card guards untested | **Closed** for those guards. New survivors found one layer over (below) |
| Documentation: stale HANDOFF/ROADMAP; chain read as a funds trace | **Closed** |
| Post kit: Draft 1 nine numbers | **Closed** |
| Time / Rahil items | Open, not scored |

### Fresh mutants (14, all reverted)

Killed: after-burn `>`→`>=`, search window `<= ahead`→`<`, mint-sender exclusion in `eligible`, corridor tie-break, delayed NAV usability bound, card median label precision, collisions clean-burn count. Survived: the credit block-hash check in `verify_redemption_study`; the logger `zero_to_zero` classification (a zero-to-zero log would be stored as a burn); the logger "finalized header changed", receipt log order and "chunk does not extend checkpoint" guards; the `verify_ustb_delayed` cutoff finality guard. Equivalent on the data: `amount_only_unique == 1`→`<= 1`.

### What remains (loop closed)

Agent, if commissioned later:
1. **Code.** Fixture tests for the six survivors above, added to the probe.
2. **Answer.** Offer an inference-safe title variant ("An exact-value USDC transfer followed each regular-route burn by 3–43 minutes") and shorten the answer paragraph.
3. **Docs nit.** Define or rename `amount_only_unique_burns`.

Rahil: approve the headline (or the variant) and the card; decide on posting before 2027-01-18; decide on a quarter-end capture. Time: the November 30 baseline, the December 1 to January 7 window and the vault follow-up after December 2.

## Round 6 · 7ecc415

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builders were GPT-6.2 Sol and Astra, a different model family.
- Reviewed HEAD: `7ecc4154530d0428a17925dbcfce3821a964c36e` (equal to `origin/main`)
- Reviewed at: 2026-11-28T21:35Z
- Overall: **7/10**, unchanged. Code is lowest. Evidence and reproducibility rose.

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 8 | Clear title and answer paragraph. The one-redeemer reading is hedged correctly. The paragraph is long but readable. |
| Evidence | 8 | The collision framing is now honest (20 clean burns, 4 collided with 57 hits), and the onward count is window-limited. The chain is stated with ownership unassigned. One wording nit: "USDC therefore runs". |
| Reproducibility | 10 | Offline report SHA `51fea4e9…` matches. The card is byte-identical, and the 3.14 install works. |
| Usefulness | 8 | A measured burn-to-credit lag by route has no named prior art. It covers one redeemer and one week, and the stress windows are time-owned. |
| Completeness | 9 | The study is delivered. The baseline, the year-end window and the vault follow-up are time-owned. |
| Documentation | 8 | The 15-burn text is fixed. Small stale items remain in the HANDOFF title and card wording and in the ROADMAP header. |
| Post kit | 8 | Accurate and linked, and the card passes. Draft 1 carries nine numbers. |
| Code | 7 | 27/27 scripted mutants are killed, but fresh ones killed only 6 of 13. Ledger-integrity guards (receipt status, removed logs) are untested. |

### Independent rerun

- `python -m unittest discover -s tests` (fresh clone, uv venv Python 3.14, figure requirements): **96 tests OK**.
- `python -m scripts.verify_redemption_study` offline: SHA-256 `51fea4e9…`, equal to the test pin. `verify_ustb_range --window all --offline` runs.
- `python -m scripts.amount_collisions`: placebo 4 hits in 96 windows (0.042). 99 later in-band transfers = 24 credits + 18 onward + 57 unrelated. 20 burns are clean. 4 collided (33, 2, 10 and 12 hits). The same-wallet control has 4 of 4 substantive credits from `0x0fc356…1034`.
- `python -m scripts.figure --check`: passes. The PNG is byte-identical to `evidence/burn-to-usdc.png` (`b87bb5df…`).
- `scripts/mutation_probe.py`: 27/27 killed.
- Spot checks against the report: median 216 s; range 180–2,568 s; 21 lags ≤ 252 s; 166/210 and 27.108%; 143 routed; 2.375 per window ÷ 0.0417 = 57× the placebo rate.

### The chain-loop claim

I checked the full addresses. The four substantive credits to the burner come from exactly `0x0fc356edfbe4248b5dc8dbb84355da39de391034`. That is the same address that receives the payee's 18 onward transfers. It is not the look-alike `0x0fc387865e04d9141ca399f166f6f7bb391f1034`, which sends dust to the payee. That dust pattern fits address poisoning aimed at the payee's habitual counterparty, and it corroborates the forwarding relationship. So each edge of burner ← 0x0fc356 ← payee ← minter is an observed transfer. The hedging is right: ownership is unassigned, and the burner credits are not shown to be proceeds. One nit: "USDC therefore runs…" reads as a funds trace. The burner-credit amounts (581,319.70, 50,164.74, 120,248.22 and 752,244.73) match no forwarded amount, and their timing relative to the forwards is not given. The README does not use the chain, which is the right call.

### Round-5 gaps

| Gap | Status |
| --- | --- |
| Evidence: the placebo overstated chance for round amounts | **Closed** |
| Documentation: stale 15-burn text and ROADMAP | **Closed** (minor new staleness logged) |
| Evidence: onward transfers window-limited; the loop was underused | **Closed** (wording nit logged) |
| Reproducibility: numpy pin on 3.14 | **Closed** |
| Code: 10 surviving mutants | **Closed** for those 10. Fresh probe: 6 of 13 non-equivalent killed |

### Fresh mutants (14, reverted)

Killed: the collisions quantize step, the collided-burn threshold, the header provider-disagreement guard, the NAV staleness bound, the delayed sender filter and the range provider-disagreement guard. Survived: receipt `status == 1` dropped, `removed is False` loosened, the figure dot-over-text guard, the axis bound `>` to `>=`, the logger chainId guard, the range finality guard and the collisions mean rounding (unprinted). Equivalent on the data: the forward-address pick (one forward recipient).

### Remaining agent gaps

1. **Code.** Add negative tests for a status-0 receipt, a `removed: true` log, a wrong chainId, a finalized head below the range end, a dot under text and a lag at `X_MAX`.
2. **Documentation.** Refresh the HANDOFF title and card wording and the ROADMAP header. Reword the chain sentence to say it links addresses, not specific funds, and give the burner-credit timing.
3. **Post kit.** Split Draft 1, or drop the 57 and the 7.5-day figure from it.

Rahil: approve the headline and card, and decide on posting. Time: the November 30 baseline, the December 1 to January 7 window and the vault follow-up after December 2.

## Round 5 · f1c9cd9

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builders were GPT-6.2 Sol and Astra, a different model family.
- Reviewed HEAD: `f1c9cd9952b77ed687387b682c6b9836f7b0d235` (equal to `origin/main`)
- Reviewed at: 2026-11-28T20:45Z
- Overall: **7/10**, up from 6. Evidence, documentation and code tie for lowest.

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 8 | The answer now says one redeemer, with 24 of 24 burns paired at 3.0–42.8 min (median 3.6) and the window cap stated. The title is long but accurate. |
| Evidence | 7 | Every number reproduces. The placebo sentence calls 0.042 hits per window "the chance" of an unrelated hit, but the real windows hold 57 unrelated hits on four round-value burns. The 18 onward forwards are limited by the window. |
| Reproducibility | 9 | The offline report is byte-identical (`51fea4e9…`), with 77 tests, and the card check passes. On 3.14, `requirements-figure.txt` (numpy 2.2.6) fails to install, although the README says 3.10+. |
| Usefulness | 8 | The full-census redeemer clock and the Midas and Frax routing go beyond RWA.xyz and the issuer dashboards. It covers one redeemer in one week, and more windows are time-owned. |
| Completeness | 9 | Every round-4 agent gap is delivered. The baseline, the year-end capture and the seven-day vault check wait on dates. |
| Documentation | 7 | The RESULTS census section still says "15-pair cohort … 15 of which were screened". ROADMAP still states "15 of 15 … 180–252 s" and a round-3 review. |
| Post kit | 8 | The card has a point title and a log axis and is built and checked by script. Draft 1 matches. |
| Code | 7 | The whole-report SHA pin catches output changes. In a fresh probe, 10 of 15 guard and card-check mutants survive. |

### Round-5 verification

- Fresh clone at `f1c9cd9`. On Python 3.14 (stdlib only), 72 tests are OK with 1 skipped. On Python 3.13.15 with `requirements-figure.txt`, **77 tests are OK**.
- `python -m scripts.verify_redemption_study`: exit 0. The report SHA-256 `51fea4e9…` matches HANDOFF.
- `python -m scripts.figure --check`: pass (24 lags, 20 words, 13.20:1). The PNG is unchanged (`b87bb5df…`).
- Spot checks against the report, all matching:
  - 24 targets, 24 unique matches, 1 burner, 1 sender, 1 payee, 0 unpaired.
  - Lags 180–2,568 s with median 216. 21 of 24 fall in 180–252 s. Blocks 15–214, window 50/300.
  - 785,440 transfers over 7,116 blocks.
  - Placebo: 4 hits in 96 windows (−5%: 1, −2%: 3, +2%: 0, +5%: 0).
  - 99 later candidates, 4 burns with a unique amount-only hit.
  - Sender census: 13,730 transfers to 751 recipients.
  - 18 payee forwards to `0x0fc356…1034`.
  - 166 of 210 burns, 27.108% of shares, routed split 106 + 21 + 14 + 2 = 143.
- The timer, its unit and `data/` were not touched. The live verifier was not rerun.

### Round-4 gaps

| Gap | Status |
| --- | --- |
| 15-burn subset presented as the regular route | **Closed.** All 24 searched, 24/24 paired, stated as one redeemer |
| Repeated sender cited as evidence; window cap omitted | **Closed.** A sender census is added, and the 300-block window is stated beside lag claims (longest lag 214 blocks) |
| Card title is a label, with no script or check | **Closed.** `scripts/figure.py --check` and a log axis |
| Eight surviving mutants | **Closed** for those mutants. Fresh guard mutants survive (see below) |
| Year-end capture | Open, time-owned |

### Placebo review

`decoy_count` searches each shifted price (±2%, ±5%) inside that burn's own −50…+300 window. Each log sits in exactly one 25-block chunk, so nothing is double-counted. 96 = 24 burns × 4 shifts. **The computation is correct.** The interpretation is not. Of the 75 in-band transfers other than the route credits, 18 are the payee's own same-amount forwards. The other 57 fall on four round-value burns: 100,000.00 (33), 200,000.01 (12), 250,000.00 (10) and 115,004.26 (2). The other 20 burns had no unrelated in-band transfer, which fits the placebo. A shift of a few percent moves a round amount off its round value, so the placebo measures chance only for non-round amounts. For the round burns the link rests on the single recurring payee. RESULTS says the competitors cluster at round amounts, but it should not call 0.042 "the chance".

### Onward forwards

The payee forwarded 18 of the 24 credits in the same amount to `0x0fc356…1034`, within the search window. The same address sent the superseded 50,164.74 USDC credit to the burning wallet. That suggests a cycle: burner ← `0x0fc356` ← payee ← minter. It supports the one-redeemer reading. It is now reported only as a competitor count, without the window limit.

### Mutation probe

15 fresh single-line mutants, 5 killed. The survivors:
- `figure --check`: the word limit, the contrast threshold and the dot-overlap distance.
- `kill_test`: the payout-below-minimum guard, the log-sequence guard and the receipt `transactionIndex` check.
- The logger: the date-boundary timestamp check and the stored date-stop check.
- The placebo window upper bound (`<=` changed to `<`).
- The nonpositive-lag guard, which is near-equivalent.

All mutants were reverted and the trees are clean.

### Remaining agent fixes

1. Reword the placebo sentence (non-round only; round burns rely on the payee).
2. Fix the stale "15-pair cohort / 15 screened" RESULTS sentence and refresh ROADMAP.
3. State the window limit on the 18 onward forwards and note the burner ← `0x0fc356` ← payee cycle.
4. Bump numpy in `requirements-figure.txt` for 3.14, or state the supported range for the card.
5. Add negative tests for the card-check, `kill_test` and logger guards and for the placebo window edge.

Owner items: approve the headline and card, and decide on posting. Time items: the November 30 baseline, the December 1 to January 7 capture and the seven-day vault check after 2026-12-02 10:51:47 UTC.

## Round 4 · 71af420

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builders were GPT-6.2 Sol and Astra, a different model family. This assessment was written fresh on this exact SHA. The round 3 attempts on `fd11b26` stopped at a provider rate limit before scoring.
- Reviewed HEAD: `71af420c0dc9758b0c118231ba44052d89a4dab3` (equal to `origin/main`)
- Reviewed at: 2026-11-28T19:21Z
- Overall: **6/10**, up from 4. Answer, evidence, post kit and code tie for lowest.

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 6 | The two-route answer is clear and the regular link is hedged as inferred. "15 of 15, 180–252 s" is a 15-burn subset of 24 standalone burns by the same wallet, and the title generalizes one redeemer to the regular route. |
| Evidence | 6 | Every number reproduces. Lag claims omit the ±50-block search cap. "Repeated sender" is cited as evidence although the sender is a high-volume USDC minter. |
| Reproducibility | 8 | 54 tests pass and the offline report is byte-identical (SHA-256 `42383c64…`). The README card has no generator or automated check. |
| Usefulness | 7 | The stacked-fund routing (Midas, Frax) and a measured regular-route lag go beyond RWA.xyz and the issuer dashboards. The lag covers a single redeemer. |
| Completeness | 7 | Round 2's screen design is fixed. The cohort was not extended to the full census, a cheap holdout (see below). Year-end capture is time-owned. |
| Documentation | 8 | STATE, HANDOFF, DECISIONS and METHOD agree, and the gap-closure map is clear. |
| Post kit | 6 | The drafts are honest and anchored. The card title is a label, it has no chart script or check, and Draft 1 and the card carry the window-specific range. |
| Code | 6 | 7 of 15 mutants killed. The census bucket and source layer, which produces the 143/166 split, is untested. |

### Round-4 verification

- `python -m unittest discover -s tests`: **54 OK** on a fresh local clone.
- `python -m scripts.verify_redemption_study`: exit 0. The report SHA-256 `42383c64…` matches HANDOFF.
- The **143 of 166** split reproduces from `comparisons.week.USTB.sources`: Frax 106, Midas 21, `0x0000…78bd5` 14 and `0x5a68…4119` 2.
- Spot checks: 166/210 burns and 27.108% of shares; 11/22, 5.329% and 7.622%; Midas 79.603%; lags 180–252 s with median 216; vault candidate 21,581,859.51 USDC at +18,384 s. All match.
- Not rerun: the full live verifier, including the 1.1M-transfer vault scan. The capture timer and `data/` were not touched.

### Red team: is the regular-route inference supported?

The inference is supported, more strongly than the repository claims. The stated range is narrower than the data.

**Holdout.** The census has 24 standalone `offchainRedeem` burns, all by `0x6435…09ce`. `REGULAR` starts at block 26,478,000, so 9 were never searched. The reviewer ran keyless dRPC reads for those 9: NAV from RedemptionIdle at the burn block, then USDC logs filtered to `0x55fe…44b8 → 0x101f…f1cc`.

| Burn block | Gross USDC | Credit lag (blocks) |
|---:|---:|---:|
| 26,452,356 | 200,004.00 | 19 |
| 26,452,484 | 100,000.00 | 19 |
| 26,456,428 | 119,435.00 | 17 |
| 26,456,754 | 101,270.00 | 16 |
| 26,456,883 | 115,004.26 | 36 |
| 26,457,898 | 285,646.72 | 45 |
| 26,458,122 | 587,000.00 | 214 |
| 26,458,445 | 71,597.50 | 15 |
| 26,459,467 | 70,180.97 | 19 |

All 9 burns pair exactly, so the census gives 24/24. The median stays at about 18 blocks (about 3.6 min), but the range is roughly 3 to 43 minutes. The 214-block credit is outside the verifier's ±50-block search, so the method cannot see lags beyond about 10 minutes. Many gross values are round USDC amounts, consistent with redemptions sized in dollars.

**Hedging.** "Inferred from amount, sender and timing" and the unknowns list (ownership, entitlement, settlement, request-to-burn) are appropriate. Two corrections are needed:
- `0x55fe` is an authorized USDC minter with heavy unrelated activity: multi-million burns to the zero address and repeated transfers to other wallets. Sender repetition adds little. The single recurring payee and the exact amounts carry the inference, and for the Midas candidate only the exact amount does.
- The README title's "regular ones" should be "one regular-route redeemer".

### Round 2 gaps at this HEAD

| Round 2 gap | Status |
|---|---|
| Answer says regular payout timing unknown | **Closed.** The two-route answer leads |
| Wrong candidate pairing, dust, Midas identification | **Closed.** The candidate is relabelled superseded, dust is split out, and the Midas vault and Frax coordinator are identified from registry and code |
| Stacked-fund and regular-lag findings missing | **Closed** |
| Recipient-restricted screen; OUSG denominator | Screen **closed**. OUSG is **partly** closed: the wider window has 1 burn, which is data-limited |
| Draft 3 wrong credit; retired card in README | **Closed** |
| STATE and HANDOFF stale | **Closed** |
| Delayed-screen failure paths and band edges untested | **Closed** for band edges and fetch errors. The census layer is a new gap |
| Year-end capture | Open, time-owned |

### Path to 8+

1. Extend the cohort to all 24 burns and widen or state the search cap.
2. Restate the title, answer, card and Draft 1.
3. Describe the minter sender honestly.
4. Add a chart script with a check.
5. Pin the census buckets and sources in tests.

### Rahil's decisions (not scored)

Approve the headline and replacement card after the fixes, and decide on posting (target before 2027-01-18).

## Round 2 · ab2314f

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builder and orchestrator were GPT-6.2 Sol and Astra, a different model family. I wrote this assessment fresh on this exact SHA, without carrying forward the round-1 scores.
- Reviewed HEAD: `ab2314f558515d011c34589456c8e5841bdb250d` (equal to `origin/main` at review time)
- Reviewed at: 2026-11-27T04:40Z
- Overall: **4/10**, the lowest dimension score (answer).

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 4 | The headline says payout timing is unknown for regular-route burns. Keyless logs show an exact-value USDC credit 180–252 s after each of 15 of 15 standalone burns, sent to a separate wallet. The strongest answer the evidence supports is not given. |
| Evidence | 5 | Numbers reproduce exactly and the layers are kept apart. The featured "candidate" credit is the wrong pairing. 8 of 12 counted credits are address-poisoning dust. The burn that is 79.6% of the denominator is a decodable Midas vault withdrawal, yet RESULTS calls its purpose unresolved. |
| Reproducibility | 8 | 35/35 tests, both offline replays, the live two-provider range audit, the live delayed screen and a byte-identical v2 replay all pass on a clean clone. One live kill-test run failed on a transient HTTP 500, and the error did not name the endpoint. |
| Usefulness | 5 | Prior art is now named (three trackers). The new 5.3% figure is fragile, because one treasury operation dominates it. The findings a risk lead would cite (a measured regular-route lag and a stacked tokenized fund) are missing. |
| Completeness | 6 | The later-credit screen looked only at the burner's own address, even though the portal chooses the payout destination, and it skipped the largest burn. OUSG has no neutral-window denominator. The year-end window is pending (time-owned, not scored). |
| Documentation | 7 | The docs are current and consistent with the code. STATE and HANDOFF still describe publication as pending. The README embeds the receipt figure that DECISIONS says was retired. |
| Post kit | 5 | Each draft now makes one point and links to its anchor. Draft 3 features the wrong credit. Draft 1's "rest unresolved" is false for the standalone bucket. The README's "4 of 7 receipts" card leads with the selected sample. |
| Code | 7 | Good mutation and failure-path tests for the matcher, range verifier and logger. The delayed screen's live failure paths and band edges are untested, and kill_test fetch errors omit the URL. |

### Round-2 verification

I worked in a clean clone at the reviewed SHA in my own scratch folder, using keyless public reads. Heavy and long-running commands ran under the operator's resource controls.

| Check | Command | Result |
| --- | --- | --- |
| Unit tests | `python -m unittest discover -s tests -v` | **35/35 pass** in 0.09 s (Python 3.14). |
| Offline kill test | `python -m scripts.kill_test` | Pass. 4 matches (OUSG, USTB explicit, USTB default, USTB routed). 3 controls excluded with the pinned reasons. Each match prints "same transaction" with log indices. The round-1 hard-coded lag printout is gone. |
| Offline window replay | `python -m scripts.verify_ustb_range --window all --offline` | Pass. Selected window: 16 burns, 15 matched, 94.322% of shares. Reviewer window: 22 burns, 11 matched, 5.329% of shares. All bucket counts and raw shares equal RESULTS. |
| **Live window audit** | `python -m scripts.verify_ustb_range --window all` | **Pass.** dRPC and BlockPI agreed, PublicNode receipts matched, and the output is byte-identical to the offline run. |
| Offline delayed screen | `python -m scripts.verify_ustb_delayed` | Pass. 6 burns, 12 distinct credits, 1 within 1% (−0.858611%, 26,556 s). Matches RESULTS. |
| **Live delayed screen** | `python -m scripts.verify_ustb_delayed --live` | **Pass.** Matches the pin, and the output is byte-identical to the offline run. |
| **Fresh 400-block v2 replay** | METHOD § Replay sequence on a fresh database | Scan 1 `batch_limit` with 2 chunks. Scan 2 `complete` with 2 chunks. `cmp` against `evidence/logger-backfill.json`: **byte-identical**. Scan 3 `complete` with 0 chunks. |
| Live kill test | `python -m scripts.kill_test --live` | **First run failed** with `Verification failed: curl: (22) … error: 500` after OUSG and the first USTB case passed. The failure was transient and failed closed, but the message does not say which endpoint failed. **The rerun passed**: all pinned receipts, historical runtimes, Blockscout sources and both 21-block discovery windows matched. "Kill test passed: 2 distinct funds." |
| Issuer hashes | `curl … \| sha256sum` for the BENJI PDF, BUIDL post 3, Ondo USDY rate limits and Circle USYC contracts | All 4 match `evidence/issuer-source-hashes.json`. |
| Arithmetic | 127,956.338433 / 2,400,975.616970. Neutral counts per bucket. Candidate lag | 5.329%, 11/22, and 26,556 s = 7 h 22 m 36 s are all correct. The per-burn credit counts (4, 4, 2, 2, 2, 8) and the 12 distinct credits are correct. |

### What failed or was not verified

- The first live kill-test run failed on a transient HTTP 500, as noted above. Blockscout also returned HTTP 524 to some of my explorer reads during the review.
- `docs.midas.app` returned HTTP 403 to curl, so I did not confirm the Midas vault against an issuer registry. The identification below rests on Blockscout's verified source and the vault's mTBILL activity.
- I did not identify the sender `0x55fe…44b8`, the destination `0x101f…f1cc`, or the second routed intermediary `0x19d7…2934` from primary sources. 0x101f receives newly minted 1Money USD (1USD) and forwards it. That is context only and is not used for attribution.
- I did not re-run the 27 six-product passage checks or the manual deployment heredoc. Round 1 ran them at the earlier SHA, and the six-product table is unchanged in substance.

### Red team: the regular-route clock is visible

The repair searched for later USDC credits **only to the burning address**. Superstate's transfer-agent guide says the portal chooses the payout destination. I searched for exact-value credits to any recipient. Command outline (BlockPI logs, dRPC for the oracle read and timestamp cross-check):

```text
1. USTB Transfer(from=0x6435f5ec…09ce, to=0) over blocks 26,478,000–26,503,983 → 15 burns.
2. Gross value = shares × RedemptionIdle 0x3aeef3d3 price at the burn block / 10^6.
3. USDC Transfer(to=0x101f59e7…f1cc) over the same range, amounts > 1,000 USDC → 15 credits.
```

| Burn block | Credit block | Blocks later | Seconds later |
| ---: | ---: | ---: | ---: |
| 26,479,938 | 26,479,955 | 17 | 204 |
| 26,480,104 | 26,480,120 | 16 | 192 |
| 26,481,079 | 26,481,098 | 19 | 228 |
| 26,485,985 | 26,486,006 | 21 | 252 |
| 26,486,114 | 26,486,133 | 19 | 228 |
| 26,486,536 | 26,486,552 | 16 | 192 |
| 26,486,685 | 26,486,702 | 17 | 204 |
| 26,487,220 | 26,487,239 | 19 | 228 |
| 26,492,430 | 26,492,445 | 15 | 180 |
| 26,492,796 | 26,492,814 | 18 | 216 |
| 26,493,242 | 26,493,262 | 20 | 240 |
| 26,494,450 | 26,494,466 | 16 | 192 |
| 26,494,727 | 26,494,744 | 17 | 216 |
| 26,501,128 | 26,501,146 | 18 | 216 |
| 26,503,669 | 26,503,686 | 17 | 204 |

Every credit came from `0x55fe002aeff02f77364de339a1292923a15844b8`. Each amount equals the burn's gross oracle value within $0.01: 113,011.87, 202,000.01, 190,539.01, 250,000.00, 60,300.21, 60,665.00, 50,599.19, 200,000.01, 111,465.20, 51,769.85, 134,555.01, 53,117.24, 76,012.96, 60,886.63 and 502,994.22. Over the whole range the destination received no other USDC credit above $1,000. The pairing is one to one, the lag ranges from 180 to 252 s (median 216 s), and dRPC block timestamps agree with BlockPI for every pair.

**Layers.** *Onchain fact:* each burn, each credit and the timing. *Arithmetic:* exact-value equality and the lag. *Issuer statement:* Superstate describes "immediate USDC" on the regular route to a portal-chosen destination, which fits this pattern. *Interpretation:* these credits are very likely the regular-route payouts for this redeemer. The attribution rests on the amount and timing pattern; no primary source identifies the sender or the destination. This answers the brief's clock question for the regular route, and it makes the repo's "payout timing remains unknown for all six" incorrect.

The repo's featured **"amount-screen candidate"** (50,164.74 USDC from `0x0fc356…1034` seven hours after block 26,486,685) is the wrong pairing. The exact-value credit for that burn, 50,599.19, arrived 17 blocks later at 0x101f. `0x0fc356` is a high-volume wallet (Blockscout counts about 11.7k transactions) that also receives USDC minted from the zero address. **8 of the 12 "distinct credits"** are 0.0001–0.001 USDC dust from lookalike addresses. Blockscout names the implementation behind `0x774a36…8807` "Poisoner".

### Red team: the 79.6% burn is a Midas vault withdrawal

- `0x569d7dccbf6923350521ecbc28a555a500c4f0ec`, the routed "manager-designated intermediary", is a TransparentUpgradeableProxy. Its verified implementation is Midas's **RedemptionVaultWithUSTB**: it imports `MidasAccessControl`, and the vault burns Midas mTBILL (for example at block 26,501,268).
- The 1,911,241-share burn at block 26,491,715 (tx `0xfe64…f70c`) is an admin call `withdrawToken(token=USTB, amount=1911241000000, withdrawTo=USTB token)` on that vault. The transfer to the token address produced the burn at log 769 and `OffchainRedeem` at log 770, and the vault emitted `WithdrawToken` at log 771. It is Midas moving about $21.6M of treasury USTB into Superstate's redemption address. Whether that was a cash redemption or a book-entry move is unproven.
- Through finalized block 26,503,983, about 1.75 days later, the vault received no USDC except 5,859.22 from RedemptionIdle routed payouts.
- The Midas vault accounts for **83.3%** of reviewer-window burned shares: this withdrawal plus two routed instant redemptions. The other eight routed burns came via `0x19d7df1387e7722fccce2aab4b7ffc72e6592934`, which is still unidentified.

**What this does to the answer.** With the five standalone burns added, 16 of 22 logs and 7.6% of shares have a visible USDC payout. Leaving out the Midas treasury withdrawal and the four book-entry burns, every identified redemption-like burn in the reviewer window has a visible USDC payout. Instant ones pay in the burn transaction. Regular ones pay about 3.6 minutes later to a separate wallet. What the chain cannot show is the Midas withdrawal's cash leg and the book-entry moves. That is a stronger and more useful answer than "5.3% visible". The agent should pin it with two providers before anyone relies on it.

### What the round-1 repair fixed

- A neutral comparator is pinned, with counts and shares, two-provider agreement, offline inputs and tests (round-1 answer, evidence and usefulness gaps).
- Prior art is named. README prerequisites were added. The issuer-source hash manifest was added. The completed reruns are recorded. The stale six-receipt DECISIONS bullet is marked superseded.
- The constant lag field was replaced by `same_transaction: true`. Tests were added for offline `summarize()`, removed logs, a wrong block hash, provider disagreement, a non-adjacent marker and a live-fetch failure.
- The drafts were rewritten as one-point posts linked to exact anchors.

### Round-2 gaps and fixes

Every gap in `QUALITY.json` has an owner. In priority order:

1. **Agent: answer.** Pin the 15 exact-value regular-route pairs (two providers), add an offline test and a live verifier, and rewrite the one-line answer for both routes. Replace "timing unknown for all six" everywhere.
2. **Agent: evidence.** Drop or relabel the 7-hour candidate. Label poisoning dust. Identify the Midas vault and the second intermediary. Classify block 26,491,715 from its calldata and the `WithdrawToken` event.
3. **Agent: completeness.** Make the delayed screen recipient-agnostic (an exact-value search over burn+1..burn+50 blocks). Search 7 days for the Midas withdrawal. Add an OUSG reviewer-window denominator. Extend to a full week.
4. **Agent: post kit and docs.** Rewrite drafts 1 and 3 from the repaired findings. Remove or replace the README receipt card. Update STATE ("verify and publish" is done) and HANDOFF ("after Astra publishes").
5. **Agent: code.** Add `collect()` mutation tests and band-edge tests. Put the URL in kill_test fetch errors and add a bounded 5xx retry.
6. **Time (not scored).** November 30 baseline, the December 1 to January 7 capture under the installed timer, and the January 8 01:15 UTC catch-up and checks.

### Rahil's decisions (not scored)

- After the repair, approve the reframed headline and decide whether and when to post (target before 2027-01-18).
- Approve any card that replaces the retired receipt figure.

### History

| Round | Overall | HEAD |
| --- | ---: | --- |
| 1 | 5 | `5fa1400` |
| 2 | 4 | `ab2314f` |

## Round 1 record (retained)

- Rubric version: 1
- Reviewer: claude-opus-5-5. The builder was GPT-6.2 Sol and the orchestrator GPT-6.2 Astra, so the reviewer is from a different model family.
- Reviewed HEAD: `5fa1400d4b3aa910327a557f7ad51ec53203e3e0`
- Reviewed at: 2026-11-27T03:35Z
- The reviewed SHA identifies the original commit before the public-history rewrite. Scores and findings describe that review.
- Overall: **5/10**, the lowest dimension score. Answer, usefulness and the post kit each score 5.

| Dimension | Score | One-line reason |
| --- | ---: | --- |
| Answer | 5 | The README leads with selected same-transaction matches. The neutral-day evidence supports a stronger answer the README does not give: ~5% of burned USTB value showed an onchain payout. |
| Evidence | 7 | Primary sources and receipts check out across three RPC providers, and the five layers are kept apart. Bucket ratios come from a selected window only, with no neutral or value-weighted comparator. |
| Reproducibility | 8 | A clean clone reproduces everything, including the fresh 400-block v2 replay (byte-identical). The docs still say that rerun timed out, and the README lists no prerequisites. |
| Usefulness | 5 | No prior art is named. The headline restates issuer docs. The USTB burn taxonomy is new but is not used as the finding. |
| Completeness | 6 | The brief's delay question is answered only as 0 by construction. No cross-transaction payout search was tried for standalone redeems. The year-end window is pending (time) and was not scored. |
| Documentation | 7 | All required files are present and mostly agree. One stale DECISIONS count, the stale timeout caveat and a jargon-heavy README opening. |
| Post kit | 5 | Draft 2 needs the footnote "selected window" to be true. No draft has a single point visible at a glance. Draft 4 is an engineering note. |
| Code | 7 | Strong mutation and failure-path tests for the classifier and logger. The lag field is a hard-coded 0 printed as a measurement. The range verifier has no offline test. |

### What I verified

The reviewer used a clean clone at the historical reviewed SHA and keyless public reads.

| Check | Command | Result |
| --- | --- | --- |
| Unit tests | `python -m unittest discover -s tests -v` | **26/26 pass** (0.02 s). |
| Offline kill test | `python scripts/kill_test.py` | Pass: 4 matches (OUSG, USTB explicit, USTB default, USTB routed) and 3 controls excluded with the pinned reasons. |
| Live kill test | `python scripts/kill_test.py --live` | Pass. PublicNode receipts, transactions and blocks match the pins. dRPC historical runtime hashes, EIP-1967 slots and decimals match. Blockscout sources match the hashes. Both 21-block discovery windows hold exactly one event. |
| **Fresh selected-range audit** (previously timed out) | `python -m scripts.verify_ustb_range` | **Pass.** dRPC and BlockPI agree, and the result equals `evidence/ustb-selected-burns.json`: 16 burns (5 direct, 10 routed, 1 standalone), 0 zero-to-zero. |
| Third-provider enumeration (mine) | Flashbots `eth_getLogs` of USTB `Transfer(*, 0)` in 100-block slices over 26,499,600–26,501,449 | 16 burns in 16 transactions. The `(block, log_index, tx)` set **equals the pin**. |
| **Fresh 400-block v2 replay** (previously timed out) | The METHOD §Replay sequence on a fresh `data/logger-replay-v2.sqlite3` | Scan 1 `batch_limit`, 2 chunks. Scan 2 `complete`, 2 chunks. `cmp` against `evidence/logger-backfill.json`: **byte-identical**. Scan 3 `complete`, 0 chunks. |
| Routed smoke | One-block scan at 26,499,700, then `jq -e` | `true`. |
| Logger spot checks | 50-block scan (26,501,100–149) and 30-block scan (26,500,150–179) | 1 USTB `standalone_offchain_redeem` and 0 mints, then 1 USTB mint and 0 burns. Both match RESULTS. |
| Date logic | Year-end bounds, and 2026-11-23 → 11-24 with chunk size 1 | `waiting_for_start` with 0 chunks. The first block is 26,474,106 and the exclusive stop is 26,481,282, matching RESULTS. |
| SOURCES raw checks | The Flashbots 50-block spot check and the routed raw-log check | Both pass. They print OUSG [358, 364] and USTB [846, 847]. The routed logs 275–282 match the RESULTS narrative (onward 115.599024 USDC at 280 and 282). |
| Six-product source checks | All 27 commands in SOURCES §Six-product source checks, with `pipefail` | **27/27 exit 0** with the expected markers: BENJI prospectus dates and seven-day wording, BUIDL post-3 cutoffs, the $250,000 minimum and "sole discretion of Circle", USYC timing tiers, USDY eligibility, OUSG $5K/$50K and 4pm ET, USTB "before 1pm ET" and immediate USDC, the FEDS Note date and wording, and the OCC Jan 18, 2027 effective date. |
| FEDS Note context | Read the surrounding text | Supports "recovered sharply after the backstop announcement on Sunday and fully recovered once Circle began processing redemptions on Monday, March 13". |
| Arithmetic | Implied NAVs | OUSG ≈ $117.34/share. USTB ≈ $11.29 across all four USTB receipts, consistent within NAV accrual. The batch counts in METHOD (≈43 at 64 chunks, 228 at 12 chunks, 912 hourly slots) are correct. |

### What failed or was not verified

- No verification step failed.
- My neutral-window run (below) used dRPC logs plus PublicNode receipts. It did not use the BlockPI cross-check, so it is reviewer evidence, not a pin. The agent should pin it properly.
- I did not re-read the OUSG offering folder (it is behind sign-in), the USYC FAQ in a browser or the BENJI EDGAR HTML. I relied on the PDF check.
- I did not run the manual deployment-check heredoc in METHOD, and I did not review the proxies' explorer upgrade histories.

### Red team: the denominator

The selected 1,850-block window (15/16 burns matched, 93.8% of burned shares in direct matches) is disclosed as non-representative. I ran the repo's own `verify_ustb_range.summarize` on a neutral 24-hour window the builder did not choose:

```sh
# From the repository root
python - <<'PY'
import json, scripts.verify_ustb_range as v
from scripts.kill_test import DRPC
v.FIRST, v.LAST = 26485000, 26492199   # 2026-11-24 12:24:35 → 11-25 12:28:59 UTC
logs = v.burn_logs(DRPC)
print(json.dumps(v.summarize(logs, v.read_receipts(logs))["burn_buckets"]))
PY
```

| Bucket | Burns | USTB shares | Share of burned shares |
| --- | ---: | ---: | ---: |
| matched (1 direct + 10 routed) | 11 | 127,956.34 | 5.3% |
| standalone_offchain_redeem | 5 | 55,048.45 | 2.3% |
| book_entry | 4 | 306,719.83 | 12.8% |
| offchain_redeem_or_book_entry | 2 | 1,911,251.00 | 79.6% |
| **Total** | **22** | **2,400,975.62** | 100% |

On this day, half the burns and about 95% of burned USTB had no payout the chain can show. A single 1,911,241-share burn at block 26,491,715 (log 769) dominates. Its purpose is unresolved, and it may be book entry rather than a redemption. The project's existing claims stay literally true and correctly hedged. But a reader of the README or draft 2 would come away believing the opposite of what the neutral day shows. **The brief's kill-test fallback, "what the chain cannot show", is the stronger and more useful finding, and the repo already has the classifier to prove it.** This drives the answer, usefulness, evidence and post-kit scores.

### Red team: answer and numbers

- "0 blocks and 0 seconds" is honestly labelled as mechanical everywhere. It is still the headline number, and it carries no information about the brief's question.
- The kill-test gate (two distinct funds with an attributable burn and payout) is sound and robust. Matching is exact on emitter, topics, amount and order, with uniqueness checks. The mutation tests show that funding hops, a wrong payer, recipient or token, duplicates, failed status, forged emitters, extra legs and reversed order all fail closed.
- Routed matches stop correctly at the manager's payee (`0x569d…f0ec`). The onward hops at logs 280 and 282 are not claimed as investor receipt.
- I found no overclaim in RESULTS. Limits sit next to the claims they qualify.

### Usefulness against prior art

The repo names no prior art. Existing public trackers such as rwa.xyz, issuer transparency pages and community Dune dashboards already show supply, mints and burns for BUIDL, OUSG and USTB. What they do not show is which burns have an attributable onchain payout, and what share of burned value settles off-chain. That linkage is this repo's real contribution, and it should lead. Without it, an RWA risk lead learns that the instant routes are atomic, which the issuers already state.

### Gaps and fixes

Every gap in `QUALITY.json` has an owner and a concrete fix. In priority order:

1. **Agent: reframe the answer.** Pin the neutral day (dRPC and BlockPI agreement) and report counts plus share-weighted buckets. Rewrite the README's one-line answer around what the chain can and cannot show.
2. **Agent: cross-transaction delay search.** For standalone `offchainRedeem` burns, scan later USDC transfers to the burner over 1–7 days. Report candidates with their attribution limits, or a bounded null.
3. **Agent: prior art.** Name 3–5 trackers and say what this adds.
4. **Agent: post kit.** Write 3–4 one-point drafts from the neutral-day result. Remove the selected-window ratio from the headline drafts.
5. **Agent: docs.** Record this review's completed 400-block replay and range audit in HANDOFF, STATE and DECISIONS, and remove the timeout caveat. Mark the stale six-receipt DECISIONS bullet as superseded. Add README prerequisites. Hash all issuer pages.
6. **Agent: code.** Compute or rename the constant lag field. Add an offline `summarize()` test against the pin, a non-adjacent-marker test and a live-fetch failure test.
7. **Time (not scored).** November 30 baseline, then the December 1 to January 7 capture and the January 8 completion runs, per METHOD.

### Rahil's decisions (not scored)

- Approve or decline unattended year-end capture.
- After the reframe, approve the headline and decide whether and when to post (target before 2027-01-18).

### History

| Round | Overall | HEAD |
| --- | ---: | --- |
| 1 | 5 | `5fa1400` |
