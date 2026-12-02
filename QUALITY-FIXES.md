# Quality round 8 fixes

Addressed all agent-owned gaps from the round-7 `QUALITY.json` review (`reviewed_head`: `9cb61a7f744c5113eba8db5ae06acb4424dd6d44`). No published numbers or `QUALITY.json` scores were changed.

| Gap | Dimension | Owner | Commit | Summary |
| --- | --- | --- | --- | --- |
| 1 | code | agent | `99c6690` | Added 6 negative tests covering credit block-hash mismatch (`verify_redemption_study`), `zero_to_zero` Transfer classification, `finalized header changed`, receipt log order/duplicate indices, and `chunk does not extend checkpoint` (`redemption_logger`), and cutoff finality guard (`verify_ustb_delayed`). Added all 6 as group `r7` in `scripts/mutation_probe.py` (47/47 mutants killed). |
| 2 | answer | agent | `99c6690` | Trimmed the README Answer paragraph by moving the four collided amounts (57 unrelated transfers) and 751-recipient minter details into "What this shows", and offered Rahil the inference-safe title variant in `HANDOFF.md` and `posts/DRAFTS.md` without unilaterally altering Rahil's headline/card decision. |
| 3 | documentation | agent | `99c6690` | Renamed `amount_only_unique_burns` to `only_in_band_transfer_burns` in `scripts/amount_collisions.py` and documented its distinction from `burns_with_no_unrelated_in_band` (4 vs 20) in both the script docstring and `docs/METHOD.md`. |

Non-agent gaps skipped:
- `usefulness` (owner: `time`): month-end / quarter-end lag distributions await the Dec 1–Jan 7 capture.
- `completeness` (owner: `time`): Nov 30 baseline, Dec 1–Jan 7 capture, and 7-day Midas vault follow-up await finality.
- `post_kit` (owner: `rahil`): headline framing choice (current vs inference-safe variant), card approval (`evidence/burn-to-usdc.png`), and posting decision belong to Rahil.
