# Redemption clock: Selected OUSG and USTB burns paired with same-transaction USDC payouts

![Of seven selected Ethereum receipts checked on November 26, 2026, four paired a burn with a USDC payout in the same transaction, across OUSG and USTB. The sample cannot estimate payout rates or delays.](evidence/receipt-matches.png)

How long after a tokenized Treasury product burns shares or notes does the investor receive a payout? This study compares stated redemption routes for six products with pinned Ethereum evidence for two. For routed USTB matches, the visible payout goes to the manager-designated intermediary. The final beneficiary's receipt remains unknown.

## Results

- **Four matches in seven selected receipts.** The November 26, 2026 check found one OUSG match and three USTB matches. It excluded three control receipts. The same-transaction rule fixes the measured block gap at zero. [Receipt evidence](evidence/kill-test.json)
- **Six-product comparison as of November 26, 2026.** BENJI, BUIDL, USYC and USDY have documentary coverage alongside the onchain checks for OUSG and USTB. The comparison distinguishes request acceptance, payment and access to each route. [Route comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26)
- **Two bounded engineering checks.** In a selected 1,850-block USTB window, 5 burns matched direct payouts, 10 matched payments to intermediaries, and 1 standalone burn had no USDC payout in its receipt. A separate 400-block replay checked the logger's coverage and resume behavior. [USTB window](evidence/ustb-selected-burns.json) · [Logger replay](evidence/logger-backfill.json)

## How it works

`scripts/kill_test.py` matches burn and USDC transfer logs using contract addresses, amounts and event order. `scripts/redemption_logger.py` checks two public RPC providers for agreement on finalized mint and burn logs, saves complete chunks to SQLite and exports coverage and classifications. `scripts/verify_ustb_range.py` independently enumerates the selected USTB burns and compares the classifications with the evidence file.

## Run it

Use Python 3.10 or later. The Python tools use the standard library, so there are no packages to install. Live verification needs curl and access to keyless public Ethereum RPC endpoints. The separate issuer-source checks use Bash, curl, jq, ripgrep and Poppler's pdftotext.

From the repository root:

```sh
python -m unittest discover -s tests -v
python scripts/kill_test.py
```

The suite passes 26 tests. The second command replays the pinned receipt evidence offline. To verify the pins against live public sources:

```sh
python scripts/kill_test.py --live
```

See [Method](docs/METHOD.md#manual-finalized-logger) for the bounded logger replay and manual capture commands.

## Repository layout

- `docs/` contains the method, findings, sources, decisions and review.
- `evidence/` contains pinned ledger fields, derived reports and the receipt figure.
- `posts/` contains draft copy.
- `scripts/` contains the receipt matcher, range audit and logger.
- `tests/` contains the offline test suite.

## Documentation

[Public repository](https://github.com/RahilBhavan/rwa-redemption-clock)

- [Documentation index](docs/README.md) lists the research and review records.
- [Method](docs/METHOD.md) explains the matching rules, pinned windows and logger commands.
- [Results](docs/RESULTS.md) reports the findings and evidence limits.
- [Sources](docs/SOURCES.md) gives the issuer and ledger provenance and fetch commands.
- [Decisions](docs/DECISIONS.md) records design choices and their review.
- [Quality review](docs/QUALITY.md) records independent scores, verification and open findings.

## Sources

The study uses issuer and regulator material checked on November 26, 2026, plus public Ethereum receipts and logs. The evidence files pin blocks, transaction hashes, selected ledger fields and derived classifications. The source register records access dates, available SHA-256 hashes and commands to fetch issuer materials and deployed contract sources. [Source register](docs/SOURCES.md)

## Scope and limits

- This is independent research. The author has no affiliation with the issuers or route operators studied.
- The selected receipts establish that these onchain payouts occurred. The sample cannot estimate how often burns lead to payouts.
- Request-to-payment delay, bank credit, final beneficiaries of routed payouts and underlying Treasury settlement remain unmeasured.
- Year-end observations remain pending. Hourly capture is configured for the November 30 baseline and December 1 through January 7 observation window.

## License

The project code is licensed under the [MIT License](LICENSE). Third-party filings, documents and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
