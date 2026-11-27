# Redemption clock: USDC payouts were visible for 5.3% of USTB shares burned in a one-day sample

**Editorial hold.** The same-transaction counts reproduce. A later review found recurring exact-value credits to a different wallet. The same-wallet search missed these and its seven-hour candidate is superseded. Wallet ownership and legal settlement remain unverified. Hold the drafts pending correction. [Round-two evidence](docs/QUALITY.md)

On November 24–25, 2026, we could link **5.3% of burned USTB shares** on Ethereum to a USDC payout in the burn transaction. The other burns leave payout timing unknown and can include bookkeeping. [Window, denominator and evidence](docs/RESULTS.md#reviewer-window-payout-share)

![Of seven selected Ethereum receipts checked on November 26, 2026, four paired a burn with a USDC payout in the same transaction, across OUSG and USTB. The sample cannot estimate payout rates or delays.](evidence/receipt-matches.png)

The study asks when cash or stablecoins arrive after a token burn. Selected OUSG and USTB receipts show how instant redemptions pay. A routed USTB match shows payment to the manager’s immediate payee. The investor’s receipt remains unknown. The [six-product comparison](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) places these observations alongside public operating descriptions for BENJI, BUIDL, USYC, USDY, OUSG and USTB.

## Results

| Ethereum USTB window | Burns with a linked USDC payout | Share of all burned USTB with a linked USDC payout |
| --- | ---: | ---: |
| November 24–25, reviewer’s consecutive blocks | 11 of 22 | 5.3% |
| November 26, blocks selected around routed activity | 15 of 16 | 94.3% |

The denominator is burned shares or burn logs in each window. Payouts in this table are same-transaction USDC transfers from the documented manager, including to intermediaries. The reviewer’s roughly one-day interval was chosen separately from the builder’s examples. Both windows describe specific intervals, with no fund-wide rate implied. [Full breakdown](docs/RESULTS.md#reviewer-window-payout-share)

The [later-credit search](docs/RESULTS.md#later-usdc-credits) tests what can be learned after a standalone burn. The [400-block logger replay](docs/RESULTS.md#pinned-contiguous-backfill) tests a separate seeded interval.

## How it works

The matcher checks issuer-documented contract events, share burns and USDC transfers against pinned Ethereum receipts. The range audit counts each burn by both event and share amount.

RWA.xyz tracks Treasury fund flows and transfer volume. Superstate publishes USTB share balances by network, including book entry, alongside NAV and AUM. Ondo publishes OUSG portfolio composition, TVL and attestations. Those views describe fund activity, exposures or balances. This study follows individual Ethereum burns to documented manager payouts and shows how much of the burn denominator can be attributed. [Prior-art comparison](docs/RESULTS.md#prior-art-and-what-this-adds)

## Run it

Run from the repository root with Python 3.10 or later. The offline Python checks use the standard library. Live checks need curl and keyless public Ethereum RPC access. Issuer checks also use Bash, jq, ripgrep, sha256sum and Poppler’s pdftotext.

```sh
python -m unittest discover -s tests -v
python -m scripts.kill_test
python -m scripts.verify_ustb_range --window all --offline
python -m scripts.verify_ustb_delayed
```

All 35 offline tests passed. For live checks, use the matching commands in [Method](docs/METHOD.md#reproduce). The [source register](docs/SOURCES.md) links primary documents and records source hashes. [Ledger evidence](evidence/) contains the read-only public inputs and derived pins.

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

This is independent research. The author has no affiliation with the parties studied. The results do not establish request-to-payment delay, bank credit, final beneficiaries of routed payments or underlying Treasury settlement. The November 30 baseline and December 1 through January 7 UTC capture are pending. Registry checks and the January 8 catch-up remain manual. [Capture instructions](docs/METHOD.md#manual-year-end-capture)

See the [documentation index](docs/README.md) and [handoff](HANDOFF.md) for review and operational status.

## License

The project code is licensed under the [MIT License](LICENSE). Third-party filings, documentation and data retain their own terms.

Part of [Rahil Bhavan's projects](https://github.com/RahilBhavan).
