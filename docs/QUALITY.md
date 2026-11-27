# Quality review · round 1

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

## What I verified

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

## What failed or was not verified

- No verification step failed.
- My neutral-window run (below) used dRPC logs plus PublicNode receipts. It did not use the BlockPI cross-check, so it is reviewer evidence, not a pin. The agent should pin it properly.
- I did not re-read the OUSG offering folder (it is behind sign-in), the USYC FAQ in a browser or the BENJI EDGAR HTML. I relied on the PDF check.
- I did not run the manual deployment-check heredoc in METHOD, and I did not review the proxies' explorer upgrade histories.

## Red team: the denominator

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

## Red team: answer and numbers

- "0 blocks and 0 seconds" is honestly labelled as mechanical everywhere. It is still the headline number, and it carries no information about the brief's question.
- The kill-test gate (two distinct funds with an attributable burn and payout) is sound and robust. Matching is exact on emitter, topics, amount and order, with uniqueness checks. The mutation tests show that funding hops, a wrong payer, recipient or token, duplicates, failed status, forged emitters, extra legs and reversed order all fail closed.
- Routed matches stop correctly at the manager's payee (`0x569d…f0ec`). The onward hops at logs 280 and 282 are not claimed as investor receipt.
- I found no overclaim in RESULTS. Limits sit next to the claims they qualify.

## Usefulness against prior art

The repo names no prior art. Existing public trackers such as rwa.xyz, issuer transparency pages and community Dune dashboards already show supply, mints and burns for BUIDL, OUSG and USTB. What they do not show is which burns have an attributable onchain payout, and what share of burned value settles off-chain. That linkage is this repo's real contribution, and it should lead. Without it, an RWA risk lead learns that the instant routes are atomic, which the issuers already state.

## Gaps and fixes

Every gap in `QUALITY.json` has an owner and a concrete fix. In priority order:

1. **Agent: reframe the answer.** Pin the neutral day (dRPC and BlockPI agreement) and report counts plus share-weighted buckets. Rewrite the README's one-line answer around what the chain can and cannot show.
2. **Agent: cross-transaction delay search.** For standalone `offchainRedeem` burns, scan later USDC transfers to the burner over 1–7 days. Report candidates with their attribution limits, or a bounded null.
3. **Agent: prior art.** Name 3–5 trackers and say what this adds.
4. **Agent: post kit.** Write 3–4 one-point drafts from the neutral-day result. Remove the selected-window ratio from the headline drafts.
5. **Agent: docs.** Record this review's completed 400-block replay and range audit in HANDOFF, STATE and DECISIONS, and remove the timeout caveat. Mark the stale six-receipt DECISIONS bullet as superseded. Add README prerequisites. Hash all issuer pages.
6. **Agent: code.** Compute or rename the constant lag field. Add an offline `summarize()` test against the pin, a non-adjacent-marker test and a live-fetch failure test.
7. **Time (not scored).** November 30 baseline, then the December 1 to January 7 capture and the January 8 completion runs, per METHOD.

## Rahil's decisions (not scored)

- Approve or decline unattended year-end capture.
- After the reframe, approve the headline and decide whether and when to post (target before 2027-01-18).

## History

| Round | Overall | HEAD |
| --- | ---: | --- |
| 1 | 5 | `5fa1400` |
