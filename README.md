# USTB redemption clock: nearly half the matched value took over five minutes

[![tests](https://github.com/RahilBhavan/rwa-redemption-clock/actions/workflows/tests.yml/badge.svg)](https://github.com/RahilBhavan/rwa-redemption-clock/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-142e28)](LICENSE)

**Live:** <a href="https://ustb.rahilbhavan.com">ustb.rahilbhavan.com</a>

[![USTB burns drawn as bands that run until an inferred USDC credit appears. Five minutes after the burn, 20 of 76 credits (26.32%) are still open. They carry $7.13M of $15.03M in estimated gross value (47.44%). Four more burns have no match.](docs/hero.png)](https://ustb.rahilbhavan.com)

When shares of USTB, a tokenized Treasury fund, are burned on Ethereum, how long until a matching USDC transfer appears? In the later sample (November 30 to December 28, 2026, partial), 20 of 76 inferred credits took more than five minutes. They carried $7.13M of $15.03M in estimated gross value, or 47.44%, so a count alone understates what a reconciliation team would still need to check. Pairs are inferred from amount, timing and a recurring route, one address made every standalone burn, and four more burns ($404,831.58) had no match.

| Read it in | Start here |
|---|---|
| 30 seconds | [The research note](https://ustb.rahilbhavan.com), with an interactive figure |
| 3 minutes | [The memo (PDF)](https://www.rahilbhavan.com/research/ustb/memo.pdf) |
| 30 minutes | [The full study](https://www.rahilbhavan.com/research/ustb/study/index.html), its [burn ledger (CSV)](https://www.rahilbhavan.com/research/ustb/study/ledger.csv) and [offline evidence (ZIP)](https://www.rahilbhavan.com/research/ustb/study/evidence.zip) |

## Results

### Later sample, November 30 to December 28, 2026

Inferred credits still open at each checkpoint, from [`evidence/later.json.gz`](evidence/later.json.gz). The four unmatched burns are outside both shares.

| Time since burn | Credits open | Share of 76 | Value open | Share of $15,026,189.39 |
| --- | ---: | ---: | ---: | ---: |
| 5 minutes | 20 | 26.32% | $7,128,888.21 | 47.44% |
| 10 minutes | 3 | 3.95% | $456,779.60 | 3.04% |
| 30 minutes | 1 | 1.32% | $150,000.00 | 1.00% |
| 60 minutes | 0 | 0.00% | $0.00 | 0.00% |

The median was 3.8 minutes and the longest gap 51.6 minutes. This check held the November sender and recipient fixed, so it cannot see transfers elsewhere. [Method and limits](docs/OPERATIONS.md)

### Original sample, November 19 to 27, 2026

![One wallet’s burns preceded inferred credits to another wallet by 3–43 minutes. Dot plot on a log scale of 24 inferred burn-to-credit lags, with a median of 3.6 minutes. 24 of 24 burns paired.](evidence/burn-to-usdc.png)

**Finding.** On one Ethereum route, 21 of 24 USTB burns had a candidate USDC credit to another address within 4.2 minutes. The median was 3.6 minutes. One took 42.8 minutes. A five-minute reconciliation check would leave three cases open. None of these matches establishes who owns either wallet or when a legal obligation ended.

**Clock.** The request time is unknown. Start at the burn block, then find the unique transfer on the most frequent eligible sender–recipient pair within 300 later blocks and ±0.02 USDC of the oracle estimate. An earlier transfer can match the amount. Onward transfers are separate events. Final settlement and investor receipt remain unknown. [Census and window tests](docs/AUDIT.md)

**Match quality.** Of 24 regular burns, only four had exactly one in-band transfer. Twenty had no unrelated transfer, a looser test that allows the recipient to forward the same amount. The other four had competing transfers and depend on the recurring destination. [Reproduce the collision counts](scripts/amount_collisions.py). No wallet ownership or legal finality follows from a match.

| Ethereum observation | Result |
| --- | --- |
| USTB regular route, November 19–27, 2026 | **24 of 24** standalone burns by one wallet had an inferred credit on one recurring route. Median lag **216 seconds**, range **180–2,568 seconds**. Same window as the instant row below. [Pair evidence](docs/RESULTS.md#later-usdc-credits) |
| USTB instant route, November 19–27, 2026 | **166 of 210** burns had a same-transaction manager payment, covering **27.108%** of burned shares. [Shared burn census](docs/RESULTS.md#burn-counts-and-shares-by-window) |
| Midas vault, November 24–25, 2026 | One vault withdrawal accounted for **79.6%** of USTB burned in the reviewer window. A **21.58 million USDC** candidate reached a third wallet about five hours later. [Vault and calldata](docs/RESULTS.md#the-largest-midas-withdrawal) |
| OUSG, November 19–27, 2026 | One burn, with USDC paid in the same transaction. The narrower November 24–25 comparison had zero OUSG burns. [OUSG coverage](docs/RESULTS.md#ousg-comparison) |

The [six-product comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) covers request access, pricing or cutoff, payment rails and what the chain can show for BENJI, BUIDL, USYC, USDY, OUSG and USTB.

## How it works

`scripts/kill_test.py` checks manager events, share burns and payouts inside receipts. `scripts/verify_redemption_study.py` reclassifies the shared burn census and searches all canonical Ethereum USDC transfers around each regular-route burn using the historical oracle value. `scripts/redemption_logger.py` records bounded finalized windows in SQLite. `scripts/research.py` and `scripts/build.py` replay the pinned inputs and build the study site, ledger and memo. [Prior art and reconciliation implications](docs/RESULTS.md#prior-art-and-what-this-adds)

## Run it

Run from the repository root. The verifiers and the offline tests use only the standard library and were run on Python 3.10, 3.12 and 3.14. The card script needs Python 3.11 or later and `requirements-figure.txt` (matplotlib 3.11.2, numpy 2.3.5); it was run on 3.12 and 3.14. Live checks use curl and keyless public Ethereum RPC endpoints. The issuer-source checks also use Bash, jq, ripgrep, sha256sum and Poppler’s pdftotext.

```sh
python -m unittest discover -s tests -v
python -m scripts.kill_test
python -m scripts.verify_redemption_study
python -m scripts.amount_collisions
python -m scripts.route_audit
```

All 140 tests pass with the figure dependencies (`pip install -r requirements-figure.txt`). Without them, 129 run and the 11 card tests skip. The [tests workflow](.github/workflows/tests.yml) runs the suite and the offline replays on Python 3.12 and 3.14. `python -m scripts.amount_collisions` prints the collision numbers quoted above. `python scripts/mutation_probe.py` applies 47 one-line mutants to the guards and counting rules and reports whether the tests catch each. The card script is `python -m scripts.figure --check` (needs `requirements-figure.txt`). See [Method](docs/METHOD.md#reproduce) for live comparisons, the historical replay, baseline and year-end capture. Start with the [separately runnable live checks](docs/METHOD.md#shared-burn-census-and-cross-wallet-search) to re-fetch the burn census, USDC evidence and contract sources.

## Repository layout

- `docs/` contains the study, reproduction commands, sources, review history and the README figure.
- `evidence/` contains pinned public ledger inputs and source fingerprints.
- `posts/` contains text drafts with evidence links.
- `scripts/` contains the matcher, live and offline verifiers, the logger, the collision counts (`amount_collisions.py`), the mutation probe and the card renderer (`figure.py`).
- `assets/fonts/` holds the OFL card fonts with their hashes.
- `tests/` contains the offline test suite.
- `web/` contains the study site, memo and browser checks.

## Documentation

- [Documentation index](docs/README.md) lists the study records.
- [Audit](docs/AUDIT.md) sets out the matching rule, its controls and one worked case.
- [Operations](docs/OPERATIONS.md) explains the later sample, the site build and the refresh commands.
- [Method](docs/METHOD.md) specifies the evidence and capture procedures.
- [Results](docs/RESULTS.md) reports the route comparison, burn census and credit search.
- [Sources](docs/SOURCES.md) records dated issuer, regulator and contract provenance.
- [Decisions](docs/DECISIONS.md) records the search choices and superseded findings.
- [Quality review](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/QUALITY.md) preserves the independent scores for earlier commits.

## Sources

Issuer and regulator material was checked on November 26–27, 2026. The corrected Ethereum verifier uses dRPC and BlockPI logs and headers, dRPC and Nodies historical oracle calls, and dRPC receipts (PublicNode supplied them on the original run). The source register records the original sourcing and its correction. Evidence files pin block and transaction hashes, receipt projections and compact search fingerprints. [Source register](docs/SOURCES.md)

## Scope and limits

- This is independent research unaffiliated with the issuers, regulators, and protocol operators discussed.
- The cross-wallet pattern identifies ledger credits. Wallet ownership, payout instructions, investor entitlement, legal settlement and request-to-burn delays remain unknown.
- Instant matches track the immediate manager payment. For routed payments that recipient can be an intermediary. Bank settlement and the fund register require separate evidence.
- All 104 standalone burns came from one address, so the timing does not describe other holders or a fund-wide deadline.
- The expanded matcher and site have had no independent human or practitioner review.
- The November 30 reference is complete. The year-end window is partial. [Capture schedule](docs/METHOD.md#manual-year-end-capture) · [Next steps](ROADMAP.md)

## License

Project code is licensed under [MIT](LICENSE). Third-party filings, documents and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
