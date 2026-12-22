# Draft X posts

Text drafts for Rahil’s editorial review. The links identify the exact public evidence section for each claim.

## Instant route

Instant USTB redemptions paid USDC inside the burn transaction: 166 of 210 burns in a 7.5-day Ethereum window. Most were routed through intermediaries such as Frax and Midas.

[Burn counts and intermediaries](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#burn-counts-and-shares-by-window)

## Regular route

*Title options for Rahil's approval:* current card/README framing ("One redeemer's USDC arrived 3–43 min after the burn") vs. inference-safe variant ("An exact-value USDC transfer followed each regular-route burn by 3–43 minutes (one redeemer, link inferred)").

One wallet made all 24 regular-route burns in that window. Each was followed by an exact-value USDC transfer to another wallet 3–43 minutes later (median 3.6 minutes). The link is inferred from amount, timing and one recurring payee, with no source naming the wallets.

[Pairing, denominators and timestamps](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#later-usdc-credits)

## The largest burn

One Midas mTBILL vault withdrawal was 79.6% of USTB shares burned on Nov. 24–25, 2026. A same-value USDC transfer to a third wallet followed about five hours later, which fits a cash leg but does not prove one. The match rests on the exact amount alone. Whether the transfer agent treated it as a redemption is unknown.

[Calldata, log indices and denominator](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#the-largest-midas-withdrawal)

## Dust in the wallet history

A USDC search for credits to a USTB burning wallet found 12 distinct credits. Eight were dust of 0.001 USDC or less. The transfer list needs more context before a credit can be linked to a redemption.

[Dust threshold and alternate candidate](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#superseded-same-wallet-candidate)

## BUIDL’s wire cutoff

In March 2025, Securitize stated a 3 p.m. New York cutoff for same-day USD wire processing on BUIDL. The time the bank credited the investor is a separate clock.

[Distributor wording and command](https://github.com/RahilBhavan/rwa-redemption-clock/blob/main/docs/RESULTS.md#buidl-wire-cutoff)
