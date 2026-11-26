# Redemption clock

How long after a tokenized Treasury product burns shares or notes does the investor receive a payout? In the verified direct Ethereum cases for OUSG and USTB, USDC and the burn appear in the same transaction. The other four products have documented routes and no receipt sample in this study.

The [six-product comparison as of November 26, 2026](docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26) covers BENJI, BUIDL, USYC, USDY, OUSG and USTB. Route access, request acceptance and payout are separately timed. The receipts establish the log ordering and the recipient's USDC credit. Bank receipt, request-to-payment delay and underlying Treasury settlement remain outside those observations.

## Reproduce

```sh
python scripts/kill_test.py
python scripts/kill_test.py --live
```

The first command checks the pinned evidence offline. The second checks it against public Ethereum RPC and contract-source reads. See the [direct checks for all six rows](docs/SOURCES.md#six-product-source-checks) and the [400-block replay and manual logger](docs/METHOD.md#manual-finalized-logger). The logger covers OUSG and USTB on Ethereum. See [local post drafts](posts/DRAFTS.md) for four ways to share the findings.
