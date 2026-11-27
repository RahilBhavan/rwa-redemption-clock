# Redemption clock handoff · November 26, 2026

**DONE — historical study, manual logger and local publication drafts.** The dated [six-product comparison](docs/RESULTS.md) and [four X drafts](posts/DRAFTS.md) are ready for Rahil’s editorial decision. Reproduction starts in [METHOD](docs/METHOD.md). The [source register](docs/SOURCES.md) distinguishes public operating descriptions from governing terms.

In the three direct Ethereum receipts used for the kill test, OUSG burned before paying USDC and USTB paid before burning. Both operations appeared in one transaction. Zero elapsed blocks follows from the same-transaction matching rule. Request submission, bank credit and delayed payouts remain unmeasured. BENJI, BUIDL, USYC and USDY have documentary coverage only.

In a selected 1,850-block USTB window, 5 of 16 burns had direct payouts, 10 had USDC paid by the redemption manager to an intermediary, and one standalone burn had no USDC transfer in its receipt. The routed recipient’s ultimate beneficiary is unresolved. Across a separate 400-block window seeded around a known OUSG redemption, both burn events matched. These windows cannot estimate population rates.

## Verification and review

- Sol built each slice. Astra reproduced the original six live receipt checks, historical implementation pins, issuer source checks and the original 400-block database replay. Its export matched the pin byte for byte and repeating it committed zero chunks.
- Sonnet independently reviewed the numbers, code and drafts at a3c42da. Sol completed the single repair round in 2ce2052. The [decision log](docs/DECISIONS.md) records the findings and dispositions.
- After repair, Astra passed all 26 tests, replayed the routed receipt and its one-block v2 capture live, checked all 16 selected receipt hashes, burn indices and matched payout destinations against PublicNode, and checked the revised issuer source commands. Reclassifying the previously live-replayed 400 blocks reproduced every v2 evidence chunk.
- On 2026-11-27 the round-one reviewer completed the fresh two-provider audit (`python -m scripts.verify_ustb_range`) and the 400-block v2 [replay sequence](docs/METHOD.md#replay-the-pinned-historical-backfill) at historical SHA `5fa1400d4b3aa910327a557f7ad51ec53203e3e0`. Both matched their pins. The replay exported byte-identical JSON and the third scan committed zero chunks. The [review](docs/QUALITY.md) lists checks the reviewer skipped, including the OUSG offering documents behind sign-in and the USYC FAQ.

## Year-end capture and Rahil’s decisions

**NOT DONE — future observations.** The November 30 UTC baseline and December 1 through January 7 UTC capture are future work. Use the separate v2 databases and manual deployment checks in [METHOD](docs/METHOD.md#manual-year-end-capture). Even complete coverage records the configured onchain events only.

**November 30, 2026 through January 7, 2027 UTC.** Rahil approved the installed hourly timer. At minute 15 each hour it runs the November 30 baseline scan first, then the year-end scan, each capped at 12 chunks. The guard confines execution to November 30 00:00 through January 8 00:00 UTC (exclusive). The parent thread verified the guard and a throwaway capture. Perform the registry and deployment checks in Method manually throughout the window.

**January 8, 2027, 01:15 UTC.** After finality, run both manual catch-up commands in Method until both exports show `coverage.complete: true`. Check registry entries and implementation history, then report actual UTC/block coverage and burn buckets for each database. Identify any missing intervals in the report.

Rahil selected MIT for the project code. Third-party material retains its own terms.

## Public repository

Published the [public repository](https://github.com/RahilBhavan/rwa-redemption-clock) on November 27, 2026. Astra alone handles repository creation and all pushes. The public branch history was rewritten to remove private operational details and use a public GitHub noreply identity. Review and repair SHAs in this record refer to the original history.

The [quality review](docs/QUALITY.md) records the unchanged round-one score of 5/10 and the open research repairs. Rahil decides whether and when to post the drafts on X.
