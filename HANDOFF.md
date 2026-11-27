# Redemption clock handoff · November 27, 2026 UTC

**DONE · Local round-one repair.** The lead result is that 11 of 22 USTB burn logs in the reviewer’s consecutive Ethereum blocks had an attributable same-transaction USDC payout. The 11 account for 5.329% of all burned shares in the window. Eleven other burns remain outside the same-transaction payout attribution, including a large burn with unresolved purpose. The separately selected window is included by count and shares for comparison. [Results and exact denominators](docs/RESULTS.md#reviewer-window-payout-share)

The follow-up covered all six standalone burns in the pinned windows. It found a single credit within the amount screen, observed 7 h 22 m 36 s after one burn. The sender and transaction could not be linked to that redemption. Payout timing remains unknown for all six regular-route burns. The selected-window search is truncated at the November 27 cutoff. [Bounds, receipts and limits](docs/RESULTS.md#later-usdc-credits)

Selected OUSG and USTB instant-route receipts still clear the two-fund existence gate. The source register identifies primary issuer and legal sources and separately fingerprints the six-product source downloads. BENJI, BUIDL, USYC and USDY have documentary coverage. Private terms, portal-selected payout destinations, bank credits, final routed beneficiaries and underlying asset settlement remain unverified. [Route comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) · [Source register](docs/SOURCES.md)

## Verification and review

- The prepublication builder and independent round-one reviewer completed a fresh `python -m scripts.verify_ustb_range` and the 400-block v2 [replay sequence](docs/METHOD.md#replay-the-pinned-historical-backfill) on November 27 at historical SHA `5fa1400d4b3aa910327a557f7ad51ec53203e3e0`. The selected audit matched its pin. The replay exported byte-identical JSON and the third scan committed zero chunks.
- In this repair, 35 offline tests passed. The suite exercises full offline reconstruction in both windows, missing range or receipt logs, provider disagreement, non-adjacent markers, live receipt fetch errors and delayed candidate evidence. Run `python -m unittest discover -s tests -v`, `python -m scripts.verify_ustb_range --window all --offline` and `python -m scripts.verify_ustb_delayed`.
- The repaired matcher passed `python -m scripts.kill_test --live`. A fresh v2 replay committed two chunks per scan, its export matched `evidence/logger-backfill.json` byte for byte and a third scan committed zero chunks. Both live USTB window audits and the delayed screen matched their pins and the offline output. The BENJI PDF and BUIDL post hashes and the two Ethereum registries also matched. See the [verification commands](docs/METHOD.md#reproduce).
- The [quality review](docs/QUALITY.md) remains the historical 5/10 assessment of the prior artifact. This repair awaits independent review. Four draft posts are ready for Rahil’s editorial decision. Their GitHub evidence anchors apply after Astra publishes the repair. [Drafts](posts/DRAFTS.md)

## Year-end capture and Rahil’s decisions

**NOT DONE · Future observations.** The November 30 UTC baseline and December 1 through January 7 UTC observation window are pending. The approved hourly timer is installed. Its guard covers **November 30 00:00 UTC to January 8 00:00 UTC exclusive**. At minute 15 it runs the baseline first and the year-end scan second, each capped at 12 chunks. Persistence is disabled and the timeout is 55 minutes. Registry and deployment checks remain manual. [Capture commands](docs/METHOD.md#manual-year-end-capture) · [Registry and deployment checks](docs/METHOD.md#manual-deployment-checks)

**January 8, 2027, 01:15 UTC.** After finality, run the two manual catch-up scans against the existing v2 databases until both exports show `coverage.complete: true`. Check active registry entries and implementation history, then report actual UTC and block coverage, gaps and burn buckets for each database. [Catch-up and completeness check](docs/METHOD.md#manual-year-end-capture)

Rahil approved MIT for project code. Third-party filings, documents and data retain their own terms. Astra handles repository publication. Rahil decides whether and when to post. [Public repository](https://github.com/RahilBhavan/rwa-redemption-clock)
