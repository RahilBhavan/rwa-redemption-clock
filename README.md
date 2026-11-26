# Redemption clock

How long does onchain payout take after a tokenized Treasury fund burns shares? In the verified direct Ethereum cases for OUSG and USTB, the USDC payout and burn share one transaction and block timestamp. The bounded logger records share mints and burns, including burns whose payouts fall outside the supported receipt rules.

Run the [pinned backfill and manual logger](docs/METHOD.md#manual-finalized-logger) or inspect the [results and limits](docs/RESULTS.md). A burn establishes share destruction. Settlement by another route requires its own evidence.
