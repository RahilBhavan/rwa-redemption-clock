# Reconciliation research · 28 December 2026

## What a team can decide

Use the checkpoint to estimate how much observed burn activity would still lack a matching transfer at a chosen time. The denominator is restricted to cases that eventually matched in the search. Report the unmatched bucket alongside it. A five-minute check is a sensitivity scenario. No holder, issuer, liquidity guarantee, entitlement, loss or legal settlement can be inferred from it.

| Evidence | What is visible | What still needs confirmation |
|---|---|---|
| Strict manager | One qualifying event and ordered token legs in the receipt | Final beneficiary, especially for intermediaries |
| Additional candidate | Separable USTB batch or routed OUSG event | Call path, effective contract version, transaction-specific terms and independent review |
| Inferred | One transfer on the recurring route in the amount band | Signed instruction, effective price, recipient and register entry |
| Unresolved | No unique qualifying transfer | Other destinations, split payments, netting, wires and pricing differences |
| Book entry or ambiguous event | Destruction of tokenized shares | Whether a payment was expected |

The original sample covers blocks 26,450,000–26,503,983. The later two samples begin at 26,524,359 and 26,531,542 and end at 26,531,541 and 26,726,903. They are disjoint from the original. No interpolation fills gaps. The later scan uses one fixed sender and destination learned from November. It cannot count competitors elsewhere. Only one address made standalone burns. Report the application of an existing matching rule separately from the development sample.

## Audit trail

- [Original analysis](AUDIT.md) defines the zero, units, amount tolerance, controls and large-vault exclusion. The December follow-up uses the same ±0.02 USDC gross-proxy tolerance and blocks +1 to +300 inclusive. USDC parity is an assumption. The raw oracle timestamp does not establish valuation freshness.
- [Later snapshot](../evidence/later.json.gz) contains read-only local capture projections, provider-agreed headers, filtered logs, historical price calls and candidate receipts. The build verifies the burn identity, transfer amount, event order and timestamp. A second pricing check at the nearest transfer's block leaves all four original misses outside tolerance. Effective fund pricing remains unknown. Avoid choosing a wider tolerance after observing those cases.
- [Receipt fingerprints](../evidence/issuers.txt) bind the exceptional USTB batches and later OUSG receipts to projections independently fetched from dRPC and BlockPI. Run `python -m scripts.corroborate` for a live comparison. The providers may share infrastructure. This does not authenticate a legal claim or prove the transaction call path.
- The expanded rule partitions USTB receipts at authenticated manager events and validates each group with the strict classifier. It rejects missing legs, conflicting order, mixed managers, ambiguous uses and trailing legs. Routed OUSG requires one authenticated redemption event, matching token and amount, and unique ordered ingress, burn and payment. The original strict definition remains unchanged. A candidate is not counted twice.
- The original five-minute threshold uses 3 of 24, including one $587,000 observation. The later threshold uses 20 of 76. Four others remain open outside the denominator. Gross value weights differ from count weights. The $100,000 split is descriptive. Same-day clustering and a single burning address preclude an issuer-wide estimate. An outbound transaction is eligible for forwarding only after its candidate credit. Ties remain unresolved.
- The calendar comparison uses Nov 30 as a one-day reference, Dec 1–27, Dec 28–31 and Jan 1–7 UTC. These periods were selected for operational review. They are not matched controls or a causal estimate of holiday stress. Incomplete periods show pending rather than zero. Missing payment instructions and new independent addresses require separate research.
- [Issuer sources](SOURCES.md) retain their original dates. BENJI and BUIDL remain terms-only context. Two separate receipt checks cover USYC and USDY. Neither a vault conversion nor a secondary-market purchase counts as a verified issuer redemption here. No bank-rail observation is available.

## Repeat the build

Use CPython 3.14.8, Node with npm, Chromium, Poppler and a clean environment. Install requirements-figure.txt and run npm ci. Run `bash web/check.sh dist` from the root of a Git checkout. The source ZIP is read from the current commit, so uncommitted changes are not in it, and an extracted ZIP cannot rebuild itself. The Python analysis itself uses the standard library. The browser QA binds an ephemeral loopback port only while checking downloads. Use `ENGINE=firefox` with a compatible installed Playwright Firefox to repeat the browser checks. web/font.py regenerates the licensed Archivo subset using fontTools and woff2_compress. Font notices travel with the site.

The builder stages a release before replacing the current symlink. Its relative links also work in an extracted folder. The directory includes the PDF, CSV, JSON, source ZIP and checksums. Data revision identifies the measured output. SHA256SUMS identifies exact artifacts, including the timestamped PDF. MIT covers project code.

## Manual coverage and refresh

Run these read-only commands from the repository root with the existing local capture directory. Do not modify a running database or change service providers during review.

```sh
python -m scripts.redemption_logger report --summary --db "$CAPTURE/year-end-2026-v2.sqlite3"
python -m scripts.monitor "$CAPTURE" --live-tip
python -m scripts.fixed_route "$CAPTURE" "$NEW_PINS" "$FINALIZED_BLOCK"
python -m scripts.periods "$CAPTURE" "$NEW_PINS" "$FINALIZED_BLOCK"
```

Supply an empty dedicated pin folder for each new study, then resume the same folder only for that study. Use a finalized upper bound that covers the final 300-block search horizon. Follow-up reads merge overlapping ranges before scanning. Missing provider data is a failed read. Incomplete horizons and new addresses have separate counts. After January 8, verify the exclusive parent and finalization first. The calendar report is a research preview. Review new addresses, receipts and exceptions before freezing another revision. Never silently refresh a historical release.

The historical archive can be reconstructed with `python -m scripts.snapshot "$CAPTURE" "$NEW_PINS" 26726903 fresh.json.gz` for the recorded blocks. Compare decoded records, never overwrite the pinned file. The original historical production used a per-burn scan. The new collector merges overlapping requests. Match output by normalized transaction/log identity. RPC rate limits or unavailable archives must leave prior evidence intact.

## Shifted windows and inventory

Keep the original 24 gross amounts. Move the burn anchors back 50,400 blocks, roughly a week, and inspect blocks +1 through +300. In 600,462 transfers, three windows had an amount hit. Zero had a unique hit on the fixed pair. Zero paired when looking for a unique leading pair recurring in at least two windows. Block spacing varies. Activity and wall-clock times can differ. This exploratory check cannot calibrate false positives. The first 120 ranges used dRPC and BlockPI. After a timeout the final nine, starting at 26,450,879, used dRPC and Nodies.

The daily series starts at the first strict manager payout block of each active UTC day in the later capture. The second series samples the same manager at each standalone burn block. Both use end-of-block USDC balanceOf calls checked against block hashes by dRPC and Nodies. These point observations omit intrablock changes, commitments and alternative facilities. The regular route may use different resources. The comparison is descriptive.

For separate live rechecks, supply three different empty cache directories and new output paths. Keep prior evidence intact.

```sh
python -m scripts.controls "$CONTROL_CACHE" controls-recheck.json
python -m scripts.liquidity "$DAY_CACHE" daily-recheck.json
python -m scripts.liquidity "$BURN_CACHE" burn-recheck.json --standalone
```

## Additional product receipts

On December 28, the analysis checked the Ethereum entries in [Circle’s registry](https://developers.circle.com/tokenized/usyc/smart-contracts.md) and [Ondo’s registry](https://docs.ondo.finance/addresses.md) against the token and contract addresses in [the case verifier](../scripts/comparators.py). The registry response hashes were 84b0a8bdc4fe82f931f0e3117af53ac8a9edb17e9c3227db619d6cad8ddd490f and bbe94ad2a26e8c4247125a8b87a43f6bd7779e971e82657ffe251553165fd0eb, respectively. The current Circle page bytes differ from the November fingerprint. The relevant Ethereum entries still agree.

A BlockPI discovery query for each token’s transfers to zero in blocks 26,524,359–26,529,358 returned one burn apiece. dRPC rejected the range request. Both providers independently returned the same complete projected receipts, transaction inputs and block references for the selected examples. Run `python -m scripts.comparators` to repeat the receipt checks. Keep these individual examples outside the main census. No second provider confirmed discovery completeness.

- USYC block 26,524,665. The direct Teller call specifies shares, receiver and holding address. Logs 6–8 show the burn, a transfer of 4,991.143506 USDC to the receiver and the corresponding withdrawal event. The USDC source differs from the Teller.
- USDY block 26,528,853. The manager received shares, burned them, transferred 9.854564 USDC to the calling contract and emitted a matching event at logs 34, 35, 40 and 41. The contract recipient leaves the final beneficiary unresolved. USDY is a note.

The [two receipts](../evidence/comparators.json) carry transaction identifiers. These observations support neither a ranking nor an inference about service availability, investor receipt or the timing of legal discharge.
