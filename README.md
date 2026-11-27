# Redemption clock: USTB instant payouts were atomic and 15 regular-route burns had later USDC matches

[![Code license: MIT](https://img.shields.io/badge/code%20license-MIT-blue.svg)](LICENSE)

![USTB burn to USDC on Ethereum, November 23–27, 2026. Instant USDC was paid in the burn transaction. Fifteen inferred regular-route pairs span 180–252 seconds from burn to credit.](evidence/burn-to-usdc.png)

This study asks when cash or stablecoins arrive after tokenized Treasury shares burn. USTB instant payments share the burn transaction. In one regular-route cohort, 15 burns were each followed by a USDC credit to a separate wallet after **180–252 seconds**, with pairing inferred from amount and timing. The largest burn was a Midas vault withdrawal followed about five hours later by a same-value USDC candidate to a third wallet. [Evidence and limits](docs/RESULTS.md)

## Results

| Ethereum observation | Result |
| --- | --- |
| USTB regular route, November 23–27, 2026 | **15 of 15** standalone burns by one wallet had a recurring cross-wallet amount match. Median lag **216 seconds**. [Pair evidence](docs/RESULTS.md#later-usdc-credits) |
| USTB instant route, November 19–27, 2026 | **166 of 210** burns had a same-transaction manager payment, covering **27.108%** of burned shares. [Shared burn census](docs/RESULTS.md#burn-counts-and-shares-by-window) |
| Midas vault, November 24–25, 2026 | One vault withdrawal accounted for **79.6%** of USTB burned in the reviewer window. A **21.58 million USDC** candidate reached a third wallet about five hours later. [Vault and calldata](docs/RESULTS.md#the-largest-midas-withdrawal) |
| OUSG, November 19–27, 2026 | One burn, with USDC paid in the same transaction. The narrower November 24–25 comparison had zero OUSG burns. [OUSG coverage](docs/RESULTS.md#ousg-comparison) |

The [six-product comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) covers request access, pricing or cutoff, payment rails and what the chain can show for BENJI, BUIDL, USYC, USDY, OUSG and USTB.

## How it works

`scripts/kill_test.py` checks manager events, share burns and payouts inside receipts. `scripts/verify_redemption_study.py` reclassifies the shared burn census and searches all canonical Ethereum USDC transfers around each regular-route burn using the historical oracle value. `scripts/redemption_logger.py` records bounded finalized windows in SQLite. [Prior art and reconciliation implications](docs/RESULTS.md#prior-art-and-what-this-adds)

## Run it

Run from the repository root with Python 3.10 or later. Offline checks use the standard library. Live checks use curl and keyless public Ethereum RPC endpoints. The issuer-source checks also use Bash, jq, ripgrep, sha256sum and Poppler’s pdftotext.

```sh
python -m unittest discover -s tests -v
python -m scripts.kill_test
python -m scripts.verify_redemption_study
```

All 54 offline tests passed. See [Method](docs/METHOD.md#reproduce) for live comparisons, the historical replay, baseline and year-end capture. Start with the [separately runnable live checks](docs/METHOD.md#shared-burn-census-and-cross-wallet-search) to re-fetch the burn census, USDC evidence and contract sources.

## Repository layout

- `docs/` contains the study, reproduction commands, sources and review history.
- `evidence/` contains pinned public ledger inputs and source fingerprints.
- `posts/` contains text drafts with evidence links.
- `scripts/` contains the matcher, live and offline verifiers, and logger.
- `tests/` contains the offline test suite.

## Documentation

- [Documentation index](docs/README.md) lists the study records.
- [Method](docs/METHOD.md) specifies the evidence and capture procedures.
- [Results](docs/RESULTS.md) reports the route comparison, burn census and credit search.
- [Sources](docs/SOURCES.md) records dated issuer, regulator and contract provenance.
- [Decisions](docs/DECISIONS.md) records the search choices and superseded findings.
- [Quality review](docs/QUALITY.md) preserves the independent scores for earlier commits.

## Sources

Issuer and regulator material was checked on November 26–27, 2026. The corrected Ethereum verifier uses dRPC and BlockPI logs and headers, dRPC and Nodies historical oracle calls, and PublicNode receipts. The source register records the original sourcing and its correction. Evidence files pin block and transaction hashes, receipt projections and compact search fingerprints. [Source register](docs/SOURCES.md)

## Scope and limits

- This is independent research unaffiliated with the issuers, regulators, and protocol operators discussed.
- The cross-wallet pattern identifies ledger credits. Wallet ownership, payout instructions, investor entitlement, legal settlement and request-to-burn delays remain unknown.
- Instant matches track the immediate manager payment. For routed payments that recipient can be an intermediary. Bank settlement and the fund register require separate evidence.
- The baseline and year-end windows are future observations. [Capture schedule](docs/METHOD.md#manual-year-end-capture)

## License

Project code is licensed under [MIT](LICENSE). Third-party filings, documents and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
