# Redemption clock · X drafts

Text-only drafts for Rahil's RWA audience. Sources under each draft can go in a reply. Independent editorial review is pending.

## Same transaction, different log order

In the sampled direct Ethereum redemptions, OUSG burned shares before paying USDC. USTB paid USDC before burning shares. Both fit inside one transaction. A matcher that requires payout after burn would miss those USTB redemptions.

[Receipt amounts, ordering and contract checks](../docs/RESULTS.md#historical-kill-test-passed-for-two-distinct-funds)

## One burn and an unknown payout

One USTB receipt shows 5,391.263686 shares burned and no USDC payout in that transaction. Superstate lets investors choose a bank account or a supported wallet for regular redemption. The burn alone leaves both the payout destination and timing unknown.

[Control receipt and limits](../docs/RESULTS.md#false-matches)

## BUIDL has separate clocks

For BUIDL, Securitize describes a 3 p.m. ET cutoff for same-day processing of a fund redemption by wire. Circle's USDC facility buys the shares from the investor. Both are ways out. Only the wire route in this comparison asks the fund to redeem the shares.

[2025 cutoff disclosure and stablecoin routes](../docs/RESULTS.md#six-product-route-comparison-as-of-2026-11-26)

## What the backfill measures

Across 400 consecutive Ethereum blocks, the logger found one OUSG burn and one USTB burn. Both had a same-transaction USDC payout. The scan starts just before a known OUSG redemption, so this is a replay check. Fund-wide payout odds are still unknown.

[Block range, per-fund counts and sample selection](../docs/RESULTS.md#pinned-contiguous-backfill)
