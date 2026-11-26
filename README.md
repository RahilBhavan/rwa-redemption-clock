# Redemption clock

How long after a tokenized Treasury product burns shares or notes does the investor receive a payout? The selected Ethereum receipts show same-transaction USDC payouts for OUSG and USTB. Routed USTB receipts establish the manager’s payment to an intermediary. The other four products have documentary coverage.

The [six-product comparison as of November 26, 2026](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) covers BENJI, BUIDL, USYC, USDY, OUSG and USTB. Route access, request acceptance and payout are separately timed. The matcher only pairs legs in one successful transaction, so every match mechanically reports **0 blocks and 0 seconds** at block-timestamp resolution. The receipts establish log order and the USDC credit to the manager-designated address. Delayed payouts, the ultimate beneficiary of routed payouts, bank credit, request-to-payment delay and underlying Treasury settlement remain unmeasured.

## Reproduce

```sh
python scripts/kill_test.py
python scripts/kill_test.py --live
```

The first command checks the pinned evidence offline. The second checks it against public Ethereum RPC and contract-source reads. See the [direct checks for all six rows](docs/SOURCES.md#six-product-source-checks), the [selected USTB burn audit](docs/RESULTS.md#selected-ustb-burn-window) and the [400-block replay and manual logger](docs/METHOD.md#manual-finalized-logger). The logger covers OUSG and USTB on Ethereum. See [local post drafts](posts/DRAFTS.md) for four ways to share the findings.
