# Decisions

## 2026-11-26

- Count distinct funds only when the burn and specific payout to the entitled recipient can be attributed to the same redemption. A matching amount or timestamp alone cannot establish that link.
- Test the gate before expanding historical coverage. Report the actual search scope even if the gate fails. A failed data request leaves coverage unknown.
- Build the manual capture entry point early as requested. Recurring execution requires a separate timer decision by Rahil.
- Use serial Sol build slices, Astra verification and local commits, then one independent Sonnet review. Keep public drafts local.
