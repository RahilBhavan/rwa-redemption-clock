# Audit of USTB burn timing

Historical observations through November 2026. Extension checked December 28, 2026. Inputs are fixed. This is a research snapshot with no live update or freshness promise.

## Reconcile one case

The [burn receipts](../evidence/study-burns.json.gz) cover Ethereum blocks 26,450,000–26,503,983 inclusive. Filter to USTB. Count each transaction hash and log index once. There are 210 burns. One address accounts for all 24 standalone offchainRedeem events, so no second standalone address qualified in this census. Do not generalize timing to another address.

On November 20 at 14:24:11 UTC, block 26,456,883 recorded a burn with gross oracle value of approximately $115,004.26. Compare the historical price and transfer logs in the [original search](../evidence/ustb-cross-wallet.json). Each row uses a block timestamp. The first two alternatives are outside the recurring sender–recipient pair.

| Stage | UTC | Gap |
|---|---|---:|
| Private request | Unknown | Unknown |
| Burn | 14:24:11 | 0 s |
| First in-band transfer | 14:28:11 | 240 s |
| Second in-band transfer | 14:30:59 | 408 s |
| Recurring route candidate | 14:31:23 | 432 s |
| Onward transfer | Unknown within this case | Unknown |
| Legal settlement | Unknown | Unknown |

No authenticated instruction connects those wallets. A payment record naming another destination would overturn the match. Request the transfer agent's instruction, register entry and transaction reference before closing the exception.

## What counts as a match

Use shares and oracle price in millionths. Multiply the integers, divide by one trillion for estimated gross USD and compare against USDC at assumed dollar parity. Keep full precision through the ±0.02 USDC test. Exclude the burn block and pre-burn observations from assignments. Among eligible pairs, count distinct burns supported by each pair. Require a unique leader supporting at least two burns, exactly one transfer on that route per paired burn and no reuse. The addresses are learned in sample. Neither common sender nor matched value proves entitlement.

At 300 blocks there are 99 in-band observations. The 24 selected transfers leave 18 same-amount transfers from the recipient to its most frequent forwarding destination and 57 competing transfers. Forwarding is a pattern, not proof the same funds moved. Only four burns have just one in-band transfer. Twenty have no competitor after allowing forwards. Four have competitors. The middle two lags are 216 seconds each. The maximum is 2,568 seconds at block 26,458,122. Divide seconds by 60 for minutes.

## Window sensitivity

| Later blocks | Linked | Missing vs 300 | Reassigned | In-band transfers | Burns with only one transfer |
|---:|---:|---:|---:|---:|---:|
| 15 | 2 | 22 | 0 | 2 | 2 |
| 25 | 21 | 3 | 0 | 22 | 22 |
| 50 | 23 | 1 | 0 | 30 | 18 |
| 100 | 23 | 1 | 0 | 46 | 10 |
| 214 | 24 | 0 | 0 | 79 | 7 |
| 300 | 24 | 0 | 0 | 99 | 4 |
| 600 | 24 | 0 | 0 | 135 | 3 |

At 25 blocks one burn has a sole candidate off the learned route. At 600 blocks four burns have 91 competitors. Counting a sole transfer and assigning a route answer different questions. The broader search cannot rule out later transfers or a different economic explanation.

The extension reads blocks +301 through +600 per burn, including beyond the census boundary. Across 129 merged and split ranges covering 6,302 distinct blocks, dRPC and BlockPI agreed on 774,681 normalized USDC transfer records. Compact pins retain range fingerprints, band hits and shifted counts. The combined search deduplicates overlap by transaction and log. Shift gross estimates by −5%, −2%, +2%, +5%. Count transfer-window hits from 50 blocks before through the chosen horizon inclusive, following the original control. The original counts (1, 3, 0, 0) and new totals (1, 3, 0, 4) give 4 and 8 hits per 96 windows respectively. These are hits, not distinct windows or error probabilities. Shifted amounts need not be as round as actual amounts.

## Value by route

| Route or subtotal | Burns | Estimated USD | Weight | Burns ex large | USD ex large | Weight ex large |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 23 | 7,179,358.64 | 17.24% | 23 | 7,179,358.64 | 35.77% |
| Routed | 143 | 4,110,622.29 | 9.87% | 143 | 4,110,622.29 | 20.48% |
| **Same transaction** | 166 | 11,289,980.93 | 27.10% | 166 | 11,289,980.93 | 56.25% |
| **Standalone inferred** | 24 | 3,768,054.91 | 9.05% | 24 | 3,768,054.91 | 18.77% |
| Book entries | 12 | 4,675,985.11 | 11.23% | 12 | 4,675,985.11 | 23.30% |
| Unclassified | 6 | 337,617.13 | 0.81% | 6 | 337,617.13 | 1.68% |
| Midas withdrawals | 2 | 21,581,972.43 | 51.81% | 1 | 112.92 | 0.00% |
| **Unresolved** | 20 | 26,595,574.67 | 63.85% | 19 | 5,013,715.15 | 24.98% |
| **All** | 210 | 41,653,610.51 | 100.00% | 209 | 20,071,750.99 | 100.00% |

Bold status rows partition the total. Other rows break down those subtotals. The proxy timestamp equaled the block timestamp on every row. This does not establish the age of the underlying valuation.

The [row ledger](../evidence/census.csv) separates gross oracle value, manager USDC and inferred transfer identifiers. Empty fields mean unavailable or inapplicable. Manager payment in the same transaction does not show a final beneficiary. Unresolved means neither a matched manager payment nor a standalone inferred credit. It includes book entries, which need not involve an expected payment. The exclusion removes only the 1,911,241-share withdrawal at block 26,491,715. Its possible transfer to a third address remains unassigned.

## Reproduce

From the repository root on CPython 3.14.8, run the following commands. Only figure production and its tests need the pinned dependencies.

```sh
sha256sum -c evidence/audit.sha256
python -m scripts.verify_redemption_study
python -m scripts.amount_collisions
python -m scripts.route_audit
python -m unittest discover -s tests -v
python -m scripts.figure --check
```

[Extension pins](../evidence/extension.json) add dRPC and Nodies historical price and scale calls at the remaining burn blocks and the two-provider USDC extension. [Audit results](../evidence/audit.json) are derived. Archive calls use the manager's price and scale selectors at the burn block. The ledger exposes proxy timestamp age in seconds. A stale oracle can distort the proxy. Bad flags, future updates, missing inputs and coverage gaps stop verification. No substitution of current prices. Recheck archive availability separately with `python -m scripts.check_extension`. A failed RPC read means unavailable, never zero hits. Compact hashes cannot independently reconstruct discarded logs. Use [original live checks](METHOD.md#shared-burn-census-and-cross-wallet-search) for the original scan.

Rahil Bhavan commissioned the study. AI assistance covered the code, analysis, writing and layout of this revision. Independent practitioner and design review are pending. The MIT license covers project code. Third-party data retains its own terms.
