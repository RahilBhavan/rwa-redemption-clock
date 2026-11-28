# Roadmap: Redemption clock

Updated 2026-11-28 after the round-six repair. Planning document. Effort: S up to 3 days, M 1–2 weeks, L 3+ weeks.

**Current state.** In a 7.5-day Ethereum window, USTB instant redemptions paid USDC inside the burn transaction (166 of 210 burns), mostly through intermediaries such as Midas and Frax. On the regular route, one redeemer made all 24 standalone burns, and each was followed 3.0-42.8 minutes later (median 3.6) by an exact-value USDC transfer to one other wallet. That link is inferred, with no primary source naming the wallets. For 20 of the 24 burns no unrelated transfer of that amount appears in the 300-block window. Four burns with colliding amounts (57 unrelated transfers) rest on the recurring payee. The latest recorded independent review is **round 6 at 7/10**, on head `7ecc415`. The round-six gaps owned by the agent are repaired; round 7 is the last review. A `redemption_logger.py` already exists and runs hourly.

**The bar.** Issuer dashboards (Superstate, Ondo) and RWA.xyz show supply, AUM and holders ([RWA.xyz](https://app.rwa.xyz/platform-overview), accessed 2026-11-28). The round-2 review notes a risk lead would cite those instead of this repo. Neither publishes **measured burn-to-cash lag by route**, and that is what treasury and risk teams need for reconciliation.

## Single change that most raises the ceiling

First get the repaired claims through the round-7 independent review, the last in the loop. Then turn the study into a **continuous redemption-settlement monitor**: lag by route, issuer and size, plus visible-payout share, re-measured over weeks that include a month-end and a quarter-end. That matters because stress periods are what a risk team asks about, and one week of data can't speak to them.

## Ranked features

| # | Feature | Impact | Effort | Needs |
|---|---|---|---|---|
| 1 | Round-7 independent review of the repaired head | 5 | S | An independent reviewer |
| 2 | Extend the collision screen to credits to any wallet, including the largest burn | 4 | S–M | No |
| 3 | Run the existing logger over a month-end and quarter-end window | 5 | M | Rahil approves a scheduled or long-running capture |
| 4 | Issuer coverage: OUSG, BUIDL, BENJI redemption routes | 4 | M | Some routes settle offchain (no chain evidence): state this; paid RPC flag |
| 5 | Wallet confirmation from the issuer (right of reply) | 4 | S | Rahil sends any message |
| 6 | Lag dataset and static chart page | 3 | S–M | Rahil approves publishing |

1. **Re-review (final round).** *Proof:* a QUALITY.json record on the current head at 8 or better, or a written list of remaining gaps. No new claims before then.
2. **Screen.** *Proof:* the screen searches credits to any wallet, not only the burner. It finds the known 24 pairs, reports the largest Midas withdrawal's candidate, and reports the unrelated-transfer rate separately for burns with and without colliding amounts, which `scripts/amount_collisions.py` does for the 24 burns today.
3. **Stress windows.** *Proof:* lag distributions per route for a normal week, a month-end and a quarter-end, with counts. If no stress effect appears, say so.
4. **Coverage.** For each issuer, give the route, what the chain can show and what it can't.
5. **Confirmation.** Ask Superstate whether the inferred payout wallets are portal-selected destinations. Record the answer verbatim, and keep "inferred" until it arrives.
6. **Dataset.** Values equal the CSV, with no third-party requests.

## Non-goals

No statement about any issuer's solvency or redemption reliability beyond measured lags. Do not identify end investors behind wallets.
