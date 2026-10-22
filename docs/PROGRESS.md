Status: STAGE 2 IN PROGRESS

# Progress

- Stage: 2 (build). Andrew's decisions on the Stage 1 report arrived 2026-10-21 (docs/DECISIONS.md D10). Verdict: GO WITH CHANGES.
- Scope of this session (Andrew's decision): milestones M1 and M2 only. M3 waits for bc-dataset's published schema.
- Current milestone: M1 done (2026-10-22). M2 next.

## Done

- M1 contracts:
  - bc-calc is an installable package under `src/bc_calc/` with no runtime dependencies (D11).
  - Schemas: query, result, golden case, reference case, regression case, test vectors, formula registry. docs/DATA_DICTIONARY.md generated from them.
  - `bc_calc.query.evaluate()` as the single entry point (D12); Result and Step with exact numbers and `explain()`.
  - Test tier loader (`tests/corpus.py`) with schema validation, `tests/test_corpus.py` running every case, empty golden, reference and regression tiers.
  - Claims for formula status counts and tier counts (claims/bc_calc.py), shown in docs/ACCURACY.md.
  - "Submit a golden case" issue form.
  - Template demo removed.
  - `make verify` passes.

## Next

1. M2 core: formula registry entries with sources, the rounding rules, level and treasure stats, enemy magnification (agreeing readings only), trait multipliers, attack timing from a supplied interval or animation length, burst and DPS, critical expected value, UnsupportedMechanic paths, tests per rule, and a small battlecatsinfo reference tier.

## Blockers

- battlecats.miraheze.org, codeberg.org and git.battlecatsmodding.org are blocked in this sandbox. The wiki pass is postponed (Andrew's decision 1).
- No per-form attack animation length source until bc-dataset publishes one.
- bc-dataset outputs do not exist yet.
- CI's ship-check step fails on skeleton markers until M4 (D17). Nothing is pushed before then.

## Resume prompt

Paste the same Stage 2 prompt Andrew used on 2026-10-22 ("Read CLAUDE.md completely, then docs/SPEC.md ... run milestones M1 and M2 only, then stop"). Start at the milestone named under "Next".
