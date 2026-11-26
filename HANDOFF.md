# Redemption clock handoff · November 26, 2026

**DONE — historical study, manual logger and local publication drafts.** The dated [six-product comparison](docs/RESULTS.md) and [four X drafts](posts/DRAFTS.md) are ready for Rahil’s editorial decision. Reproduction starts in [METHOD](docs/METHOD.md). The [source register](docs/SOURCES.md) distinguishes public operating descriptions from governing terms.

In the three direct Ethereum receipts used for the kill test, OUSG burned before paying USDC and USTB paid before burning. Both operations appeared in one transaction. Zero elapsed blocks follows from the same-transaction matching rule. Request submission, bank credit and delayed payouts remain unmeasured. BENJI, BUIDL, USYC and USDY have documentary coverage only.

In a selected 1,850-block USTB window, 5 of 16 burns had direct payouts, 10 had USDC paid by the redemption manager to an intermediary, and one standalone burn had no USDC transfer in its receipt. The routed recipient’s ultimate beneficiary is unresolved. Across a separate 400-block window seeded around a known OUSG redemption, both burn events matched. These windows cannot estimate population rates.

## Verification and review

- Sol built each slice. Astra reproduced the original six live receipt checks, historical implementation pins, issuer source checks and the original 400-block database replay. Its export matched the pin byte for byte and repeating it committed zero chunks.
- Sonnet independently reviewed the numbers, code and drafts at a3c42da. Sol completed the single repair round in 2ce2052. The [decision log](docs/DECISIONS.md) records the findings and dispositions.
- After repair, Astra passed all 26 tests, replayed the routed receipt and its one-block v2 capture live, checked all 16 selected receipt hashes, burn indices and matched payout destinations against PublicNode, and checked the revised issuer source commands. Reclassifying the previously live-replayed 400 blocks reproduced every v2 evidence chunk.
- The initial live rerun timed out before a fresh post-repair two-provider range audit and 400-block end-to-end replay. The 16-receipt check corroborates the individual observations. It does not independently re-enumerate the full range after repair. Some linked pages were inaccessible during independent review, including the USYC FAQ. OUSG offering documents behind sign-in and investor-specific private terms remain unverified.

## Year-end capture and Rahil’s decisions

**NOT DONE — future observations.** The November 30 UTC baseline and December 1 through January 7 UTC capture are future work. Use the separate v2 databases and manual deployment checks in [METHOD](docs/METHOD.md#manual-year-end-capture). Even complete coverage records the configured onchain events only.

**Unattended capture requires separate owner approval.** Until then, use manual batches and complete the coverage checks in Method.

**Publication decision:** Rahil chooses whether and when to post the local drafts. No timer was installed, content published or repository pushed.
