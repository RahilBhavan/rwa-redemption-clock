# Redemption clock · X drafts

Text-only drafts for Rahil’s RWA audience. The linked evidence can go in replies.

## Same transaction, different log order

In three pinned direct redemptions, one OUSG burn came before its USDC payout and two USTB payouts came before their burns. The matcher requires both legs in one transaction. Zero blocks is a feature of that rule. Request-to-payment time is still unknown.

[Named receipts and sample limits](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#historical-kill-test-passed-for-two-distinct-funds)

## What a USTB burn can show

I checked 16 USTB burns in 1,850 selected Ethereum blocks. Five had direct USDC payouts, ten had manager payouts to an intermediary, and one standalone burn had no USDC transfer in its receipt. Later settlement and the ultimate beneficiary of routed payouts are unknown.

[Window, counts and exclusions](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#selected-ustb-burn-window)

## BUIDL has separate clocks

In March 2025, Securitize described daily BUIDL redemption via USD or USDC and a $250,000 minimum unless redeeming in full. Its 3 p.m. ET cutoff covered same-day USD wire processing. Circle’s separate USDC share purchase was discretionary.

[March 20, 2025 disclosure and documented exit routes](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26)

## What the backfill measures

Across 400 consecutive Ethereum blocks, I found one OUSG burn and one USTB burn. Both matched same-transaction USDC payouts. The scan starts just before a known OUSG redemption and repeats that receipt. That verifies the replay. Fund-wide payout timing is still open.

[Block range, per-fund counts and sample selection](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#pinned-contiguous-backfill)
