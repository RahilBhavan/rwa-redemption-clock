# Decisions

## 2026-11-26

- Count distinct funds only when the burn and specific payout to the entitled recipient can be attributed to the same redemption. A matching amount or timestamp alone cannot establish that link.
- Test the gate before expanding historical coverage. Report the actual search scope even if the gate fails. A failed data request leaves coverage unknown.
- Build the manual capture entry point early as requested. Recurring execution requires a separate timer decision by Rahil.
- Use serial Sol build slices, Astra verification and local commits, then one independent Sonnet review. Keep public drafts local.
- Require agreement between two keyless RPC endpoints for finalized range logs. Store empty chunks alongside event-bearing chunks so a failed read cannot be recorded as zero activity.
- Freeze the logger's test backfill as the first 400 fully checked blocks of the backfill, starting ten blocks before the OUSG kill-test match. The optional extension was deferred. Treat coverage within those bounds as the denominator for each fund.

- Date the comparison to the public sources checked on Nov. 26. Use the BENJI prospectus for the public fund terms, and label the other products' operating descriptions, dated releases and risk summaries by source type. Form D notices and general platform disclosures supply no redemption terms. The BVI Ondo Stocks base prospectus checked during research does not identify USDY, so its generic timing stays out of the USDY row.
- Keep the BUIDL wire workflow distinct from the Circle purchase facility, the UniswapX trade route and the newer Ethena-supported stablecoin exchange. Use the March 2025 distributor submission for the dated wire cutoff. Record launch evidence and leave current wallet access and capacities unmeasured.
- Preserve three kinds of counts. The documentary review has six products. The purposive receipt gate has six named receipts, with three matches across two products and three controls. The finalized backfill has two burn logs across the two scanned products within 400 shared blocks, including the repeated OUSG receipt. Keep the separate logger spot checks outside those denominators.
- Use the FEDS Note's March 2023 USDC case as motivation for distinguishing direct redemption from secondary trading. Keep the verified GENIUS effective date in source context, with no publication rationale tied to redemption terms or year-end timing.
