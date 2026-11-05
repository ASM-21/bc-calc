# Stage 3 audit: bc-calc

Independent audit run on 2026-10-30 by a fresh session that did not build this repo (CLAUDE.md A12). Audited commit: 92c69bf. Every "done", "verified" and "passes" claim in the repo was treated as unverified and re-checked from the raw sources named in docs/RECON.md: Battle Cats Ultimate (BCU_java_util_common at 8920447e), battlecatsinfo (4baf8c1) and BCData's GitHub copy (ce139aa, 14.7.0en), each fetched by partial git clone into a scratch folder. docs/DECISIONS.md and docs/PROGRESS.md were read only at step 6.

## Summary

Verdict: **ship after the listed fixes.** The arithmetic is right as far as the sources go: 20 of 20 seeded outputs and 5,000 further random stat calculations re-derived from raw BCData match bc-calc, and every refusal sits where the sourced readings really disagree. The problems are in how much the labels and docs claim, and in one machine-readable label.

| Severity | Found | Fixed in this audit | Left open |
|---|---|---|---|
| Blocker | 0 | 0 | 0 |
| Major | 5 | 1 in full (MA2), 2 in part (MA4, MA5: the docs) | 4: MA1 and MA3 need Andrew's decision; MA4 and MA5 need bc-dataset or an in-game look |
| Minor | 11 | 5 | 6 |

Top risks:

1. JSON output says `"status": "cross-checked"` for results the text output labels `cross-checked*`. bc-counters and any other program reading the JSON loses the "independence not proven" flag (MA1, open).
2. The 7 formulas labeled `cross-checked` (no asterisk) count the Miraheze wiki as independent of BCU (D36). Nothing shows that; battlecatsinfo gets an asterisk for the same unproven independence (MA3, open, Andrew's decision).
3. No in-game evidence exists for any number. About 3% of answered level-scaled stats sit exactly on .5 and rest on the round-half-up rule, which only one wiki worked example tests (MA5).
4. bc-dataset has published no release, so the CLI only works on a 20-row sample (MA4).

Must fix before shipping: MA1. Everything else is labeled honestly now and can ship as it is, with the human items below.

## Step 1: fresh clone

`git clone` of the repo into a scratch folder, then `make verify` and `make ship-check` there.

- `make verify` at 92c69bf: passed in 12 s. ruff clean; pytest 602 passed, 3 skipped (two ship-check tests that run only in bc-template, one test that needs a bc-dataset release zip); `node --test` 0 tests; 9 schemas and 265 data files valid; regression 200 cases; 31 formula pages current; data dictionary current; claims 46 markers and 7 caveats ok, with 14 warnings for unused claim producers; examples 10 commands ok; no site/; social preview matches.
- `make ship-check` at 92c69bf: "ship-check: ok, ready to ship".
- The same `make verify` under Python 3.12.3 (the version CI pins): passed.
- After the audit fixes (HEAD of this audit), both were run again from a fresh clone; results at the end of this file.

No failures.

## Step 2: spec acceptance criteria (docs/SPEC.md section 12)

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `make verify` passes from a fresh clone | met | Step 1. |
| 2 | Every implemented formula has a page, sources, a status and tests; every unsupported mechanic raises and is listed in LIMITATIONS.md | partly met; met after fix 4cca90a, with two gaps left | All 31 formulas in `src/bc_calc/formulas.json` have a page, a status and at least one test that uses the id (`tests/unit/test_registry.py`). Gaps: the critical-hit refusal was not in LIMITATIONS.md (mi2, fixed); `attack_interval_supplied` has an empty sources list (mi7); `critical_hit` and `tba_frames` pages have no worked example, which spec section 7 asks for (mi6). |
| 3 | `Result.steps` reproduce each documented answer by hand | met | Redone by hand: README stats 100 x 2.8 = 280, x 2.5 = 700; 8 x 2.8 = 22.4, rounds to 22, x 2.5 = 55; DPS 55 x 30 / 37 = 1650/37 = 44.59. `bc-calc dps ... --explain` prints the same chain. Step 3 below re-derives 20 more. |
| 4 | Three test tiers exist, honestly labeled, counted in ACCURACY.md; golden zero said plainly | met | `tests/golden/` holds only CANDIDATES.md and ACCURACY.md says 0. Reference 37, wiki 21, regression 200, counts reproduced from the files. Caveat: 12 reference cases are partly circular (mi8). |
| 5 | CANDIDATES.md and CROSSCHECK_BCU.md actionable by a non-developer | partly met | CANDIDATES.md: 30 rows with steps; the six "rounding boundary" rows C01 to C06 were re-derived from raw BCData and the readings do disagree there (exact 7302 vs BCU 32-bit 7300 for C01, and so on). CROSSCHECK_BCU.md needs someone who can run BCU and a Python script, names no BCU menus, and said the CLI prints unit names (mi3, fixed b4cc5ad). |
| 6 | Every README number comes from `make claims` | partly met; met for game and output numbers after fix 03af806 | `python tools/claims.py --lint-numbers` listed 13 loose README numbers. The 37-frame interval and the 300 and 0 treasure defaults now have claim producers. Left loose on purpose: inputs and labels (unit 0, level 10, exit code 4, "30 seconds", "Apache License 2.0", literals in the Python example). |

## Step 3: 20 seeded random outputs re-derived by hand

Script: `docs/audit/rederive_sample.py` (kept in the repo so this can be repeated; it does not import bc_calc). Seed **20261030**, 20 of the 200 regression cases, drawn with Python's `random.Random(seed).sample`. Each case's inputs were checked against the raw BCData files by BCU's column indices (`battle/data/DataUnit.java` lines 27-62, `pack/PackData.java` lines 224-257: hp 0, attack 3, time between attacks 4 x 2, foreswing 13, extra hits 59-62, target traits 10 and 16-22, max level unitbuy 50 and 51, growth from unitlevel.csv; enemies from t_unit.csv row id + 2), then the value was recomputed in exact arithmetic and in Java float arithmetic.

| Case | What | Hand derivation from raw BCData | Mine | bc-calc | Result |
|---|---|---|---|---|---|
| X0010 | unit 0 form 1, level 1, health | trunc(round(100 x 1) x 5/2) | 250 | 250 | match |
| X0022 | unit 0 form 2, level 10, attack | trunc(round(16 x 14/5) x 5/2) | 112 | 112 | match |
| X0032 | unit 1 form 0, level 20, health | trunc(round(400 x 24/5) x 5/2) | 4800 | 4800 | match |
| X0037 | unit 1 form 1, level 1, health | trunc(round(400 x 1) x 5/2) | 1000 | 1000 | match |
| X0038 | unit 1 form 1, level 1, attack | trunc(round(2 x 1) x 5/2) | 5 | 5 | match |
| X0042 | unit 1 form 1, level 20, attack | trunc(round(2 x 24/5) x 5/2) | 25 | 25 | match |
| X0057 | unit 2 form 0, level 10, health | trunc(round(200 x 14/5) x 5/2) | 1400 | 1400 | match |
| X0068 | unit 2 form 1, level 20, health | trunc(round(200 x 24/5) x 5/2) | 2400 | 2400 | match |
| X0070 | unit 2 form 1, level 110, health | trunc(round(200 x 89/5) x 5/2) | 8900 | 8900 | match |
| X0074 | unit 2 form 2, level 1, attack | trunc(round(50 x 1) x 5/2) | 125 | 125 | match |
| X0086 | unit 3 form 0, level 20, health | trunc(round(400 x 24/5) x 5/2) | 4800 | 4800 | match |
| X0087 | unit 3 form 0, level 20, attack | trunc(round(100 x 24/5) x 5/2) | 1200 | 1200 | match |
| X0106 | unit 3 form 2, level 110, health | trunc(round(800 x 89/5) x 5/2) | 35600 | 35600 | match |
| X0133 | unit 4 form 2, level 110, health | trunc(round(1000 x 89/5) x 5/2) | 44500 | 44500 | match |
| X0140 | unit 5 form 0, level 20, health | trunc(round(300 x 24/5) x 5/2) | 3600 | 3600 | match |
| X0144 | unit 5 form 0, level 20, burst vs its own traits | one hit, no trait ability (raw index 23 is 0): 1680 | 1680 | 1680 | match |
| X0152 | unit 5 form 1, level 110, attack | trunc(round(165 x 89/5) x 5/2) | 7342 | 7342 | match |
| X0163 | unit 6 form 0, level 1, health | trunc(round(700 x 1) x 5/2) | 1750 | 1750 | match |
| X0169 | unit 6 form 0, level 110, health | trunc(round(700 x 89/5) x 5/2) | 31150 | 31150 | match |
| X0188 | enemy 7, health at 100% | star and abilities unpublished, so a refusal is expected | refuse | UnsupportedMechanic | match |

Every input field matched the raw files. 20 of 20 match.

The regression tier only holds units 0 to 6 and enemies 0 to 19, so these 20 are easy cases. A wider check: 5,000 random (unit, form, base level, plus level, treasure, stat) draws over all 830 en units (seed 7), each computed by bc-calc's library from plain dicts and independently under the exact, BCU 32-bit and battlecatsinfo 64-bit readings. 4,904 matched, 96 were refused by bc-calc exactly where my three readings disagreed, 0 mismatched, 0 answers where the readings disagreed.

## Step 4: headline claims and the choices behind them

| README claim | Choice it depends on | Varied to | Survives? |
|---|---|---|---|
| Health 700 and attack 55 for unit 0 form 0 at level 10 | Rounding rule; treasure default 300 | Round half to even, truncate, ceiling; treasure 0 to 300 | Yes. 280 and 22.4 are not .5 values, and the output prints the treasure. |
| DPS 44.59 | Caller's interval 37; 30 frames per second; the "time between attacks minus 1" rule | 60 fps (BCU's optional mode); interval without "- 1" (38) | Only under 30 fps and "- 1". Both rest on two indirect or shared-shape sources (`frame_rate`, `attack_interval` are `cross-checked*`). With 38 frames DPS would be 43.42. The status shown is `single-source`, which is honest. |
| Status table: 0 / 7 / 14 / 10 / 0 | D36 (wiki independent of BCU), D3 (battlecatsinfo counted as `cross-checked*`) | Wiki not independent; battlecatsinfo not independent | No. Without D36 the 7 `cross-checked` become `cross-checked*` or `single-source`; without D3 the 14 `cross-checked*` become `single-source`. The README says the asterisk is unproven; it does not say the 7 depend on a decision. (MA3) |
| "Readings disagree" share 0.9% (ACCURACY.md, en) | Treasures 0 and 300 only; bc-dataset's form list | Treasures 100, 150, 200, 250; raw BCData forms | Yes. Re-run from raw BCData: 0.89% at 0 and 300, 0.89% at the intermediate values. Raw BCData has 2,468 non-empty en form rows where bc-dataset has 2,062 (a bc-dataset question). |
| "bc-calc refuses at a .5 boundary" (FAQ) | Which .5 points are refused | Count over all en forms and levels | No. 4,156 exact-.5 level steps are refused, 14,461 are answered by rounding half up because all readings agree. FAQ fixed (d72a28c); the evidence gap is MA5. |
| Rounding rules are tested | Each integer rule | Each rule swapped for its alternative, all golden, reference and wiki cases rerun | Partly. Half up to half even: caught by 1 wiki case, 0 reference, 0 golden. Half up to truncate: 1 reference, 8 wiki. Half up to ceiling: 3 reference, 7 wiki. Truncate to round half up: 0 reference, 8 wiki. Truncate to ceiling: 0 reference, 8 wiki. "TBA - 1" to "TBA": 6 reference. No golden case catches anything (there are none). |
| Hit, burst and DPS are `single-source` | Damage order and per-step truncation from BCU | n/a | Yes, labeled correctly. Checked against BCU `EEnemy.getDamage` lines 86-157 and `Entity.critCalc` 2495-2517: order and truncation match bc-calc. |
| Critical and Metal are `cross-checked` (BCU and wiki) | That BCU's integer result is exactly 2x | All damage values 1 to 2,000,000 | Partly. BCU computes `(int)(ans * 0.01 * 200)` in doubles, one less than double for 41,551 of those values (29, 58, 116, 205, ...). bc-calc refuses there, which was not documented (mi2, fixed). |

## Step 5: legal and content sweep

- Assets: the only media file is `.github/social-preview.png`, text and flat shapes, no game art. No sprites, icons, audio, logos or description text found. battlecatsinfo's `description` column is not copied anywhere.
- Raw data: no raw game files. `fixtures/bc-dataset-sample-en/` and `docs/inputs/bc-dataset/samples/` are 20-row samples of bc-dataset output with PROVENANCE.json. `docs/scans/` holds counts only. Largest tracked data file is 164 KB (`docs/inputs/bc-dataset/columns.yml`).
- Secrets: none (pattern search over all tracked files; only the documented GITHUB_TOKEN handling in `tools/gh_issue.py`).
- Personal data: none beyond the identity block. No employer mentioned.
- Commit author: all 24 audited commits, and every audit commit, have author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`.
- Non-affiliation text: verbatim in README.md, NOTICE and docs/TAKEDOWN.md. No site, so no footer. The social preview shows only its first sentence; that is not a site footer.
- docs/TAKEDOWN.md: present, plain, gives the issue tracker and the GitHub profile.
- NOTICE: lists BCU (no licence, unverified), battlecatsinfo (MIT, full notice included), bc-dataset (Apache-2.0), the wiki (CC BY-SA 4.0, attribution and revision links), the nyanko crate (lead only), BCData (no licence, unverified), the Pillow font. Complete for what the repo uses.
- Copied code: compared the three most complex functions with the upstreams in RECON.md. `stats._scaled_stat` against BCU `Entity.java` line 1510 and `AtkModelEntity.java` line 75: BCU is one nested expression; bc-calc computes three readings separately with its own names; no shared text. `damage.hit_damage` against `EEnemy.getDamage`: same order of steps (required to match), but bc-calc walks a table of factor functions and records steps, where BCU is a chain of if statements over orbs, killers and combos; no shared text. `stats.level_multiplier_f32_bcu` against `UnitLevel.getMult` lines 66-80: same branch shape (full blocks of 10, then the remainder) because it must reproduce BCU's 32-bit order of operations; ten lines, different language and names. Low risk; noted for Andrew. `level_multiplier_f64_bcinfo` mirrors battlecatsinfo's `getLevelMulti` (MIT, attributed).
- Action SHAs in `.github/workflows/`: all three resolve to the tags in their comments (`git ls-remote`, 2026-10-30).

## Step 6: statuses against evidence

Read docs/DECISIONS.md and docs/PROGRESS.md only at this point.

- `verified-in-game`: 0 formulas, and `tests/golden/` has no case files. Consistent.
- `cross-checked` (7: level_multiplier, rule_truncate, treasure_factor, cat_hp, cat_attack, critical_hit, metal_hit), sources BCU and the Miraheze wiki. Whether the wiki pages share an origin with BCU is not known: no evidence either way was recorded, and D36 adopts the wiki as independent because the spec names it. Finding MA3. `critical_hit` also has the 2x-minus-1 behaviour above.
- `cross-checked*` (14), sources BCU and battlecatsinfo, flagged `independence_unproven`. Labeled as unproven everywhere a person reads it, but not in JSON (MA1). For `attack_interval` the battlecatsinfo evidence is its precomputed `catstat.tsv`, whose generator was not read, so its origin is unknown too.
- `enemy_hp` and `enemy_attack` relied on an unread battlecatsinfo mapping (Q19). Read in this audit: `template/js/enemy_stat_table.mjs` lines 140-142 at 4baf8c1 set `hpM = mult / 100`, `atkM = stageAtkMult / 100`, `stageM = stageCrownMult / 100`. That is the reading bc-calc assumes, so Q19 can be closed with that citation. Not edited here.
- The DECISIONS and PROGRESS claims checked out, except PROGRESS acceptance items 2, 5 and 6, which said "met" and were partly met (step 2).

## Step 7: docs

- Every console example runs (`make examples`, 10 commands). Not run by it: the README Python snippet (run by hand on the sample: works) and `pip install ...@v0.1.0` (no tag and no public repo yet; a launch step).
- `--lint-numbers`: 2,628 loose numbers repo-wide, nearly all in citations, generated pages and worked steps. README handled under criterion 6.
- "accurate", "complete", "verified" and similar appear only in scoped statements ("Not complete", "how well it is verified", "independence is not proven", the ROADMAP's "only after ... passes its audit").

## Step 8: CLI

- `--help` for the top level and all five commands: present, two examples each, exit codes listed.
- Running every `--help` example: 2 of 10 failed with exit 2 (mi1, fixed 92b2bc8).
- Error paths tried: missing dataset (exit 3, plain message), unknown unit or form (2), level 0 and level 999 (2), non-integer level (argparse, 2), treasure 301 (2), missing query file, invalid JSON, a JSON array, unknown quantity, missing fields, wrong schema_version, string where an integer belongs, growth value "x", fruit for "relic", interval 0 (all 2, plain messages), unmodeled ability and unknown enemy abilities (4). No stack trace anywhere.
- No site, so no browser checks.

## Findings

### Major

**MA1. JSON results drop the `cross-checked*` flag.** Open.
Evidence: `bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10 --json` gives `"status": "cross-checked"`; the text output says `cross-checked*`. `schemas/result.schema.json` allows only the four A3 values and has no field for unproven independence; the flag survives only inside the prose `status_note`. bc-counters is a named consumer of this output.
Why open: fixing it changes the result contract (a new field such as `independence_unproven`, or a new status value), which is Andrew's decision and a `schema_version` change. Recommended: add a boolean field before the first release.

**MA2. Fruit treasure default hidden from the output.** Fixed in d0b605c.
Evidence: `bc-calc burst --dataset fixtures/bc-dataset-sample-en --unit 6 --form 0 --level 20 --enemy-traits red` gave 3240; with `--fruit red=300` it gave 3888; both printed "treasures attack 300, health 300". The FAQ said the treasure setting is maxed by default. Attack and health default to 300, fruit to 0.
Fix: the header now ends with "fruit 0 for every trait" or the values given whenever an enemy is involved; FAQ, CLI.md and `--help` say the default. Test: `tests/unit/test_cli.py::test_fruit_treasure_is_shown_when_an_enemy_is_involved`.

**MA3. Seven formulas are `cross-checked` on an unproven independence.** Open (Andrew's decision D36).
Evidence: `src/bc_calc/formulas.json`: those 7 have `independence_unproven: false` with BCU and wiki sources only. RECON section 9 records what the wiki says, not where the wiki got it. battlecatsinfo gets the asterisk for exactly this gap. Varying D36 removes all 7 from the README's `cross-checked` row.
Reproduce: read RECON section 9 and D36; see the browser task below.

**MA4. No bc-dataset release exists.** Partly fixed in 03af806 (README now says so).
Evidence: README told readers to download a bc-dataset release zip; `docs/inputs/bc-dataset/LATEST.json` has no asset URLs and docs/DATASET.md says none is published. The scans in `docs/scans/` and CANDIDATES.md come from dev-only dry-run zips that are not in any repo, so a reader cannot reproduce them. (I reproduced the en share from raw BCData instead: 0.89%.)
Fix: README caveat `readme-no-dataset-release`, registered in caveats.txt. Open: publish bc-dataset, then rerun the scans from the release (HUMAN_VERIFICATION step 10).

**MA5. Answered .5 values rest on round half up with almost no test.** FAQ part fixed in d72a28c; evidence gap open.
Evidence: over all en forms and levels, 14,461 level steps land exactly on .5 with all three readings agreeing, so bc-calc answers them by rounding up (status `cross-checked*`). Swapping the rule to round half to even changes 1 of 21 wiki cases and none of the 37 reference cases. Example on the sample: `bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 2 --form 0 --level 20 --plus 41 --explain` shows 25 x 12.9 = 322.5 rounded to 323, attack 807. The FAQ said bc-calc refuses at .5 boundaries.
Fix: FAQ corrected; test `test_an_exact_half_is_answered_by_rounding_up_when_readings_agree`. Open: an in-game look at such a point (below).

### Minor

| # | Finding | Evidence and reproduction | Status |
|---|---|---|---|
| mi1 | Two `--help` examples exit 2: `stats --unit 2 --form 2 --level 30` and `burst --unit 6 --form 0 --level 30` (maximum base level 20). | Run them from the repo root. | Fixed 92b2bc8; test `test_every_help_example_runs` runs all ten in order. |
| mi2 | The critical-hit refusal (BCU doubles give 57 for 29 x 2) was not in LIMITATIONS.md or the `critical_hit` page. | `python3 -c "print(int(29*0.01*200))"` gives 57. | Fixed 4cca90a; test `test_critical_raises_where_bcu_double_arithmetic_is_not_exactly_double`. |
| mi3 | CROSSCHECK_BCU.md said `bc-calc stats` prints the unit name; it prints unit_id and form. | Any `bc-calc stats` run. | Fixed b4cc5ad; test `test_stats_header_names_the_unit_by_id_and_form`. |
| mi4 | Game and output numbers in the README outside claim markers (the 37-frame interval, treasure defaults). | `python tools/claims.py --lint-numbers`. | Fixed 03af806 (claim producers in `claims/bc_calc.py`; a stale value fails `make verify`). |
| mi5 | Unit-not-found message said "a partial sample. This is a partial sample". | `bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 999 --form 0 --level 1`. | Fixed e8bdcd8; test `test_missing_unit_in_a_sample_says_so_once`. |
| mi6 | `critical_hit` and `tba_frames` pages have no worked example (spec section 7). | `grep -l "No worked example" docs/formulas/*.md`. | Open: needs example queries in the docs generator; low impact. |
| mi7 | `attack_interval_supplied` has no entry in `sources` (the caller is the source). | formulas.json. | Open: by design; say so on the page. |
| mi8 | 12 of 37 reference cases (attack interval) back-compute the animation length from battlecatsinfo's own backswing column and use its current-version table, so they test the max(TBA - 1, backswing) identity on battlecatsinfo's data, not an independent value. | `tests/reference/R0026.json` to `R0037.json`, field `inputs_from`. | Open: labeled in each file; ACCURACY.md could say so. |
| mi9 | Regression tier covers units 0 to 6 and enemies 0 to 19 only (the sample), so drift checks miss multi-hit forms and most abilities. | `tests/regression/`. | Open: needs a published bc-dataset release. |
| mi10 | 14 claim producers are never used, so every `make verify` prints 14 warnings. | `python tools/claims.py`. | Open: noise only. |
| mi11 | RECON section 2.6 cites `Treasure.getGOODATK` for Strong Against attack; `EEnemy.getDamage` calls `EUnit.getOrbGood` (lines 483-487). Same value at zero orbs and combos; formulas.json cites the right one. | BCU at 8920447e. | Open: RECON is a dated record. |

## Fixes made (all with author `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`)

| Commit | Fix | Test |
|---|---|---|
| 92b2bc8 | `--help` examples use valid levels | `test_every_help_example_runs` |
| d0b605c | Header prints the fruit treasure; FAQ, CLI.md and `--help` give its default | `test_fruit_treasure_is_shown_when_an_enemy_is_involved` |
| 4cca90a | Critical-hit refusal listed in LIMITATIONS.md and on the formula page | `test_critical_raises_where_bcu_double_arithmetic_is_not_exactly_double` |
| b4cc5ad | CROSSCHECK_BCU.md no longer promises a unit name | `test_stats_header_names_the_unit_by_id_and_form` |
| 03af806 | README says bc-dataset has no release; README numbers in claim markers | caveat marker in caveats.txt; claims check |
| e8bdcd8 | Unit-not-found wording | `test_missing_unit_in_a_sample_says_so_once` |
| d72a28c | FAQ on .5 boundaries | `test_an_exact_half_is_answered_by_rounding_up_when_readings_agree` |

No headline number or scope changed. No test was weakened.

## Needs a browser or a human

Wiki pages (the wiki is blocked from the audit sandbox):

1. https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316 : compare each worked example with `tests/wiki/W0001.json` to `W0021.json` (inputs and `wiki_value`); check whether the page says plus levels count with base levels for scaling (formula `level_total`); note any source the page cites for its formula (BCU, a datamine, the game).
2. https://battlecats.miraheze.org/w/index.php?title=Level-up&action=history : who added the "round(Initial Stat x (n + 4) / 5)" and treasure-bonus text, and whether the edit summary or talk page says it came from BCU's code. This decides MA3.
3. https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=512855 : Critical and Metal sections. Does the page say critical damage is exactly 2x, or describe rounding? Compare with BCU's `(int)(ans * 0.01 * 200)`, which gives 57 for 29.
4. https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=502488 : fruit treasure effects at partial completion (Q17) and the 1.5, 2.0, 2.5 treasure bonus values bc-calc cites.

In the game:

5. An answered .5 point (MA5): bc-dataset unit_id 2, form 0 at level 20+41, attack treasure 300. bc-calc says 807 (322.5 rounded up, then x 2.5 truncated). Round half down or to even would give 805. Worth adding to tests/golden/CANDIDATES.md.
6. Any of C01 to C06 in CANDIDATES.md (the refused .5 points).

Andrew's decisions:

7. MA1: how the JSON result should carry unproven independence.
8. MA3: keep D36, or show the 7 as `cross-checked*` until item 2 is answered.
9. MA4: publish bc-dataset before announcing bc-calc.
10. Comfort with `level_multiplier_f32_bcu` following the shape of BCU's `getMult` (step 5).

## Final fresh-clone run

After the audit commits, from a new clone of this repo (results recorded below the line when the run finishes):

---

At 59ecfa8, from a new clone: `make verify` passed (ruff clean; pytest 610 passed, 3 skipped; 9 schemas and 265 data files valid; regression 200 cases; 31 formula pages; claims 49 markers and 8 caveats; examples 10 commands), and `make ship-check` printed "ship-check: ok, ready to ship". The only commit after 59ecfa8 adds this paragraph.

## Post-audit changes

Made by the build session on 2026-10-31, after this audit, at the orchestrator's request and on Andrew's decision of 2026-10-31 (suite-wide: agreement without shown independence is labeled `cross-checked*` everywhere). Not re-audited.

| Finding | Change | Commit |
|---|---|---|
| MA1 | JSON results carry `independence_unproven` (true for `cross-checked*`); `status` keeps the four A3 values. Same field in `bc-calc formulas --json`. Result schema 1.1.0. | b10af37 |
| MA3 | The seven formulas sourced from BCU plus the wiki get `independence_unproven: true`; all 21 cross-checked formulas now show `cross-checked*`, none plain `cross-checked`. D40 supersedes D36 and says what would restore plain `cross-checked` (HUMAN_VERIFICATION step 10). | 0cc258a |
| bc-dataset columns | `input_source.column_independence_unproven`, true for every column bc-dataset labels `cross-checked` (they rest on BCU plus battlecatsinfo); a per-column field in a later bc-dataset release is read if present. Query schema 1.1.0, still reading 1.0.0 queries. Regression cases re-recorded; no value changed. ACCURACY.md sentence on dataset columns corrected (D41). | ac041a9 |
| Q19 | Closed with `template/js/enemy_stat_table.mjs` lines 140-142 at 4baf8c1 (rechecked from raw.githubusercontent.com), added as a source of `enemy_hp` and `enemy_attack`. | e28bae1 |
| mi7 | The `attack_interval_supplied` page says the caller is the source. | e28bae1 |
| mi8 | ACCURACY.md says the 12 attack-interval reference cases are partly circular (caveat `reference-partly-circular`). | e28bae1 |

Status counts after these changes: verified-in-game 0, cross-checked 0, cross-checked* 21, single-source 10, unverified 0.

At e28bae1, from a new clone: `make verify` passed (pytest 614 passed, 3 skipped) and `make ship-check` printed "ship-check: ok, ready to ship". The only commit after e28bae1 adds this section and updates docs/PROGRESS.md.

### New bc-dataset inputs (2026-11-01)

The orchestrator copied bc-dataset 04eb5bc into docs/inputs/bc-dataset/ (db4f8ad): table schema 1.2.0, a per-column `independence_unproven` field, nyanko no longer counted as a source, new `stages` and `stage_spawns` tables.

| Item | Change | Commit |
|---|---|---|
| Per-column independence | `input_source.column_independence_unproven` now comes from bc-dataset's own `independence_unproven` field; the D41 blanket rule is only the fallback for older inputs. Tests for both paths. | see below |
| Status changes in the columns bc-calc reads | 14 stat columns `cross-checked*`; 37 moved from `cross-checked` to `single-source` (growth values, ability rows, enemy traits); 10 target-trait columns unchanged `single-source`. ACCURACY.md and DATASET.md say so, with the counts as claims from the committed registry copy (D42). No formula status in bc-calc changes. | see below |
| Vendored sample | `fixtures/bc-dataset-sample-en/` refreshed from the new samples, with its PROVENANCE.json. Re-recorded because of it: the 200 regression cases (their `input_source` labels, table hashes and retrieval time; no recorded value or error changed) and one test's expected table schema version (1.0.0 to 1.2.0). No test was weakened. | see below |
| MA4 reproducibility | `docs/scans/` rerun on the new dev-only zips; each summary now records the zip's name and SHA-256 (scan schema 1.1.0). tests/golden/CANDIDATES.md rechecked against the new en zip (SHA-256 b94acba2...d29a): all 30 rows unchanged. The zips are still not published, so a reader can check a hash but not yet download the file. | see below |

All of these are in the commit that adds this subsection; `git log -1 -- docs/AUDIT.md` names it.

### battlecatsinfo's answer and bc-dataset b584f08 (2026-11-05)

| Item | Change | Commit |
|---|---|---|
| Q2 answered | battlecatsinfo's main developer wrote on github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50 that its early formulas were mostly referenced from Battle Cats Ultimate. Under Andrew's rule of 2026-10-31 the 14 formulas that rested on BCU plus battlecatsinfo become `single-source`; the 7 BCU-plus-wiki formulas stay `cross-checked*` (D43, supersedes D3). Every full calculation is now `single-source`. The 37 reference cases stay, labeled as consistency and regression checks. NOTICE credits battlecatsinfo (中文網). | the release commit (tagged v0.1.0) |
| bc-dataset b584f08 | Every column is `single-source` there (its D-53); bc-calc's column labels follow. Vendored sample refreshed. Re-recorded: the 200 regression cases (input labels and table hashes only; no value or error changed) and the expected table schema version in one test (1.2.0 to 1.3.1). Tests that exercised the per-column flag now set a cross-checked label on a copy of the sample themselves, since the real sample has none. The new `star_code` and `enemy_abilities` are not read in 0.1.0 (D44). | the release commit (tagged v0.1.0) |

Status counts after these changes: verified-in-game 0, cross-checked 0, cross-checked* 7, single-source 24, unverified 0. ship-check now allows folders named `inputs` for the data-size check, because bc-dataset's registry copy grew past 256 KB (D45).
