# Roadmap: Redemption clock

Draft, 2026-11-28. Planning only; no repo edits. Effort: S up to 3 days, M 1–2 weeks, L 3+ weeks.

**Current state.** In a 7.5-day Ethereum window, USTB instant redemptions paid USDC inside the burn transaction (166 of 210 burns), mostly through intermediaries such as Midas and Frax. On the regular route, 15 of 15 burns by one redeemer were followed 180–252 s later by an exact-value USDC transfer to a different wallet. That link is inferred, with no primary source naming the wallets. The latest recorded independent review is **round 2 at 4/10**, on head `ab2314f`. The repo has since been repaired to lead with the two-route answer, but those repairs have not been re-reviewed. A `redemption_logger.py` already exists.

**The bar.** Issuer dashboards (Superstate, Ondo) and RWA.xyz show supply, AUM and holders ([RWA.xyz](https://app.rwa.xyz/platform-overview), accessed 2026-11-28). The round-2 review notes a risk lead would cite those instead of this repo. Neither publishes **measured burn-to-cash lag by route**, and that is what treasury and risk teams need for reconciliation.

## Single change that most raises the ceiling

First get the current claims through an independent re-review. Then turn the study into a **continuous redemption-settlement monitor**: lag by route, issuer and size, plus visible-payout share, re-measured over weeks that include a month-end and a quarter-end. That matters because stress periods are what a risk team asks about, and one week of data can't speak to them.

## Ranked features

| # | Feature | Impact | Effort | Needs |
|---|---|---|---|---|
| 1 | Round-3 independent review of the current head | 5 | S | An independent reviewer |
| 2 | Cross-wallet credit screen for all redeemers, including the largest burn | 4 | S–M | No |
| 3 | Run the existing logger over a month-end and quarter-end window | 5 | M | Rahil approves a scheduled or long-running capture |
| 4 | Issuer coverage: OUSG, BUIDL, BENJI redemption routes | 4 | M | Some routes settle offchain (no chain evidence): state this; paid RPC flag |
| 5 | Wallet confirmation from the issuer (right of reply) | 4 | S | Rahil sends any message |
| 6 | Lag dataset and static chart page | 3 | S–M | Rahil approves publishing |

1. **Re-review.** *Proof:* a QUALITY.json record on the current head at 8 or better, or a written list of remaining gaps. No new claims before then.
2. **Screen.** *Proof:* the screen searches credits to any wallet, not only the burner. It finds the known 15 pairs, reports the largest Midas withdrawal's candidate, and reports the false-match rate on shuffled-timestamp controls.
3. **Stress windows.** *Proof:* lag distributions per route for a normal week, a month-end and a quarter-end, with counts. If no stress effect appears, say so.
4. **Coverage.** For each issuer, give the route, what the chain can show and what it can't.
5. **Confirmation.** Ask Superstate whether the inferred payout wallets are portal-selected destinations. Record the answer verbatim, and keep "inferred" until it arrives.
6. **Dataset.** Values equal the CSV, with no third-party requests.

## Non-goals

No statement about any issuer's solvency or redemption reliability beyond measured lags. Do not identify end investors behind wallets.
