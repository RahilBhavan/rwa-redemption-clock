# Redemption clock: stated vs observed exit for tokenized Treasury funds

Question: when a tokenized Treasury fund (BUIDL, BENJI, USDY, OUSG, USYC, USTB) burns tokens for redemption, how long until stablecoin or cash arrives onchain, compared with the issuer's stated terms? Framing: Du, Sonawane & Watsky FEDS Note (2025-12-17): primary redemption is the backstop that matters. Build: stated-terms table from issuer docs (dated); mint/burn/payout matcher from historical logs; a passive logger that can capture the year-end turn (Dec 2026 to early Jan 2027) as a natural stress window (see the [approved schedule and manual checks](docs/METHOD.md#manual-year-end-capture)). Publish target: before 2027-01-18 (GENIUS rules take effect). Kill test: if payouts cannot be matched onchain for at least 2 funds, publish 'what the chain cannot show' as the finding. Limit: a burn proves tokens were destroyed, not that cash arrived.

## Shared rules (all six RWA A-tier projects)

Origin: Rahil commissioned the study on 2026-11-26 as part of a series on tokenized real-world assets. Verify every number, date and quotation against its primary source.

Purpose: document a reproducible finding about how tokenized Treasury funds redeem. This study evaluates redemption mechanisms.

Authority:
- Allowed: local code and Git commits, keyless public RPC reads, public web pages and public filings.
- Tenderly is prohibited, including public and keyless endpoints. Use other permitted public feeds for chain reads.
- Rahil authorized public GitHub publication to `RahilBhavan/rwa-redemption-clock`. Astra alone handles repository creation and all pushes.
- Separate owner approval is required for posting or scheduling on X, contacting any protocol, issuer or person, onchain transactions (including testnet with real keys), paid APIs or keys, and recurring timers or scheduled tasks. A passive logger may run manually in bounded sessions.
- Any separately authorized local reference data is read-only. Work from copies in ignored `data/`. Existing data-provider restrictions apply.
- Run heavy tests and long data pulls through the operator’s local resource controls.
- Keep scratch work outside the repository on disk. Remove only your own task files.

Process:
1. Week-1 kill test first. If it fails, write the narrower finding (or why to drop) in `docs/RESULTS.md`, and stop.
2. Build in small vertical slices, with tests for observable behaviour. Pin blocks, dates and source snapshots so results reproduce.
3. Separate five evidence layers on every claim: issuer statement, legal or offering terms, arithmetic, onchain fact, interpretation.
4. One independent review of the finished result by a different model family from the builder (e.g. Claude Sonnet or Opus), checking the numbers and the code. Repair limit: 1 round.

Required documentation (keep current, commit as you go):
- `README.md`: question, one-line answer, how to reproduce, limits.
- `docs/METHOD.md`: data sources, contracts and addresses (with issuer-doc citations), classification rules, pinned blocks and dates.
- `docs/RESULTS.md`: findings with numbers, each traced to a command or source; what is unknown.
- `docs/SOURCES.md`: every source URL, access date, which claim it supports, primary/secondary.
- `docs/DECISIONS.md`: dated decisions and why, including dead ends.
- `STATE.md`: next action first, under 3,000 characters, rewritten in place.
- `posts/DRAFTS.md`: 3–5 draft X posts (text, at most 20 words on any card image, the point visible at a glance), each number linked to RESULTS. Drafts only; Rahil posts.
- `HANDOFF.md` at the end: DONE / PARTLY DONE / NOT DONE, what was proven and how, what was not checked, and Rahil's decisions.

Stopping: stop at HANDOFF.md, or when blocked on something only Rahil can do. Report the blocker once.
