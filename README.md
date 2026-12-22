# Redemption clock: USTB instant redemptions pay in the burn transaction, and one regular-route redeemer's USDC arrived 3–43 minutes after the burn

[![Code license: MIT](https://img.shields.io/badge/code%20license-MIT-blue.svg)](LICENSE)

![One redeemer's USDC arrived 3–43 min after the burn. Dot plot on a log scale of 24 inferred burn-to-credit lags, with a median of 3.6 minutes. 24 of 24 burns paired.](evidence/burn-to-usdc.png)

**Answer.** Instant USTB redemptions paid USDC inside the burn transaction (166 of 210 burns across 53,984 blocks, about 7.5 days), mostly through intermediary contracts such as Midas's mTBILL vault and Frax's coordinator. The regular route is one redeemer: all 24 standalone `offchainRedeem` burns in the same window came from one wallet, and each was followed by an exact-value USDC transfer to one other wallet, a median 3.6 minutes later and 3.0–42.8 minutes across the 24 (21 of 24 within 3–4.2 minutes). The link is inferred from the exact amount, the timing and a single recurring payee; no primary source names the wallets.

This study asks when cash or stablecoins arrive after tokenized Treasury shares burn. The largest burn was a Midas vault withdrawal (79.6% of burned USTB in the November 24–25 window) followed about five hours later by a same-value candidate to a third wallet. That candidate rests on the exact amount alone. [Evidence and limits](docs/RESULTS.md)

### What this shows

- **Instant route.** Payment lands in the burn transaction, and 143 of the 166 matched payouts went to an intermediary contract first (106 Frax, 21 Midas, 16 other), so the immediate payee is often not the end investor.
- **Regular route.** For this one redeemer the chain shows a cash leg 3.0–42.8 minutes after the burn (median 3.6), to a separate wallet. A risk team can use it as a reconciliation lag, not as a settlement time or a rule for other redeemers. For 20 of the 24 burns no unrelated transfer of that amount appears in the search window, so amount and timing alone single out the credit. For the other four (burns of 100,000.00, 115,004.26, 200,000.02 and 250,000.00 USDC) the window holds 57 unrelated transfers in the same amount band, so those four links rest on the recurring payee, not on the amount. The sending address is a high-volume USDC minter that paid 751 distinct recipients in the same window, so its repetition is not evidence. The search window reaches 300 blocks (about an hour) after each burn and the longest lag was 214 blocks, so the window did not clip a lag. A later credit would be missed.
- **Unseen.** One 1,911,241-share Midas vault withdrawal dominates burn totals on a given day, and whether it was a redemption or a book-entry move is unproven. Burn totals alone overstate investor exits and understate visible payouts.

## Results

| Ethereum observation | Result |
| --- | --- |
| USTB regular route, November 19–27, 2026 | **24 of 24** standalone burns by one wallet had an exact-value credit on one recurring route. Median lag **216 seconds**, range **180–2,568 seconds**. Same window as the instant row below. [Pair evidence](docs/RESULTS.md#later-usdc-credits) |
| USTB instant route, November 19–27, 2026 | **166 of 210** burns had a same-transaction manager payment, covering **27.108%** of burned shares. [Shared burn census](docs/RESULTS.md#burn-counts-and-shares-by-window) |
| Midas vault, November 24–25, 2026 | One vault withdrawal accounted for **79.6%** of USTB burned in the reviewer window. A **21.58 million USDC** candidate reached a third wallet about five hours later. [Vault and calldata](docs/RESULTS.md#the-largest-midas-withdrawal) |
| OUSG, November 19–27, 2026 | One burn, with USDC paid in the same transaction. The narrower November 24–25 comparison had zero OUSG burns. [OUSG coverage](docs/RESULTS.md#ousg-comparison) |

The [six-product comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) covers request access, pricing or cutoff, payment rails and what the chain can show for BENJI, BUIDL, USYC, USDY, OUSG and USTB.

## How it works

`scripts/kill_test.py` checks manager events, share burns and payouts inside receipts. `scripts/verify_redemption_study.py` reclassifies the shared burn census and searches all canonical Ethereum USDC transfers around each regular-route burn using the historical oracle value. `scripts/redemption_logger.py` records bounded finalized windows in SQLite. [Prior art and reconciliation implications](docs/RESULTS.md#prior-art-and-what-this-adds)

## Run it

Run from the repository root. The verifiers and the offline tests use only the standard library and were run on Python 3.10, 3.12 and 3.14. The card script needs Python 3.11 or later and `requirements-figure.txt` (matplotlib 3.11.2, numpy 2.3.5); it was run on 3.12 and 3.14. Live checks use curl and keyless public Ethereum RPC endpoints. The issuer-source checks also use Bash, jq, ripgrep, sha256sum and Poppler’s pdftotext.

```sh
python -m unittest discover -s tests -v
python -m scripts.kill_test
python -m scripts.verify_redemption_study
python -m scripts.amount_collisions
```

All 109 tests pass (`python -m unittest discover -s tests`; 98 run and the 11 card tests skip when matplotlib is absent). `python -m scripts.amount_collisions` prints the collision numbers quoted above. `python scripts/mutation_probe.py` applies 27 one-line mutants to the guards and counting rules and reports whether the tests catch each. The card script is `python -m scripts.figure --check` (needs `requirements-figure.txt`). See [Method](docs/METHOD.md#reproduce) for live comparisons, the historical replay, baseline and year-end capture. Start with the [separately runnable live checks](docs/METHOD.md#shared-burn-census-and-cross-wallet-search) to re-fetch the burn census, USDC evidence and contract sources.

## Repository layout

- `docs/` contains the study, reproduction commands, sources and review history.
- `evidence/` contains pinned public ledger inputs and source fingerprints.
- `posts/` contains text drafts with evidence links.
- `scripts/` contains the matcher, live and offline verifiers, the logger, the collision counts (`amount_collisions.py`), the mutation probe and the card renderer (`figure.py`).
- `assets/fonts/` holds the OFL card fonts with their hashes.
- `tests/` contains the offline test suite.

## Documentation

- [Documentation index](docs/README.md) lists the study records.
- [Method](docs/METHOD.md) specifies the evidence and capture procedures.
- [Results](docs/RESULTS.md) reports the route comparison, burn census and credit search.
- [Sources](docs/SOURCES.md) records dated issuer, regulator and contract provenance.
- [Decisions](docs/DECISIONS.md) records the search choices and superseded findings.
- [Quality review](docs/QUALITY.md) preserves the independent scores for earlier commits.

## Sources

Issuer and regulator material was checked on November 26–27, 2026. The corrected Ethereum verifier uses dRPC and BlockPI logs and headers, dRPC and Nodies historical oracle calls, and dRPC receipts (PublicNode supplied them on the original run). The source register records the original sourcing and its correction. Evidence files pin block and transaction hashes, receipt projections and compact search fingerprints. [Source register](docs/SOURCES.md)

## Scope and limits

- This is independent research unaffiliated with the issuers, regulators, and protocol operators discussed.
- The cross-wallet pattern identifies ledger credits. Wallet ownership, payout instructions, investor entitlement, legal settlement and request-to-burn delays remain unknown.
- Instant matches track the immediate manager payment. For routed payments that recipient can be an intermediary. Bank settlement and the fund register require separate evidence.
- The baseline and year-end windows are future observations. [Capture schedule](docs/METHOD.md#manual-year-end-capture)

## License

Project code is licensed under [MIT](LICENSE). Third-party filings, documents and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).

## Roadmap

Where this study goes next and what each step needs: [ROADMAP.md](ROADMAP.md).
