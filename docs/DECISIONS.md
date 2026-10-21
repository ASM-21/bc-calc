# Decisions

Conservative defaults chosen without asking (CLAUDE.md section 0). Andrew can overturn any of them.

| # | Date | Stage | Decision | Why | Reversible by |
|---|---|---|---|---|---|
| D1 | 2026-10-19 | 1 | Read BCU (no licence file found) for understanding only. Copy no code. Cite file and line at commit 8920447e. | CLAUDE.md section 3: unverified licence means no copying. | Only if BCU adds a licence. |
| D2 | 2026-10-19 | 1 | Use the GitHub copy of BCData (commit ce139aa, data up to en 14.7.0 and jp 15.0.0) to confirm that real stat files exist and parse. Do not commit any of it. | codeberg.org and git.battlecatsmodding.org are blocked here. A10 allows a mirror if staleness is noted. CLAUDE.md section 3 forbids committing raw game files. | When bc-dataset output exists, it replaces BCData as bc-calc's input. |
| D3 | 2026-10-21 | 1 | Treat battlecatsinfo (MIT, commit 4baf8c1) as an S2 independent implementation, and count BCU plus battlecatsinfo agreement as `cross-checked`, with a note that independence is not proven. | It is a separate codebase that never mentions BCU. It is the only second source reachable here. | Andrew (see STAGE1_REPORT decision 2). If he rejects it, those items drop to `single-source`. |
| D4 | 2026-10-21 | 1 | Verdict INCONCLUSIVE rather than GO WITH CHANGES. | The spec's deciding stop condition names the wiki or a data file as the second source. The wiki was blocked, so that condition could not be tested as written. | A short rerun of the wiki reads, or Andrew accepting D3. |
| D5 | 2026-10-21 | 1 | Proposed default for Stage 2: where sources conflict (enemy magnification rounding, Witch and Eva Killer), compute only cases where both readings give the same answer, and raise UnsupportedMechanic otherwise. | A3: conflicting items are `unverified` and ship disabled. | Golden cases or the wiki settle Q4 to Q6. |
| D6 | 2026-10-21 | 1 | Proposed default for Stage 2: attack interval needs per-form attack animation length from bc-dataset. Until that exists, DPS accepts a caller-supplied attack interval in frames, labeled `basis: source` with the caller as source, and otherwise raises UnsupportedMechanic. Do not vendor battlecatsinfo's catstat.tsv as an input. | Suite contract: bc-calc reads bc-dataset output. catstat.tsv also holds in-game description text, which must not be copied. | Andrew. |
| D7 | 2026-10-21 | 1 | battlecatsinfo's `attack_frequency` values may be used as a `reference` tier (tests/reference/) at a pinned commit, with only the numeric columns kept and only for a small sample. | Spec section 8 wants an independent implementation's outputs. MIT licence covers their repo. Small derived samples are allowed. | Andrew. |
| D8 | 2026-10-21 | 1 | Keep the name bc-calc for now. | No collision found in the partial checks. Full GitHub search was not possible. | A by-hand GitHub search by Andrew before creating the repo. |
| D9 | 2026-10-21 | 1 | Talents stay out of v1 (v1.1). | PCoin was not read in this stage, so it has no source yet. Spec item 7 allows this. | Andrew. |

## Differences between sibling inputs and the spec

None recorded. docs/inputs/bc-dataset/ is empty because bc-dataset has not run yet (Andrew's choice). The items to recheck when it arrives are listed in docs/STAGE1_REPORT.md.
