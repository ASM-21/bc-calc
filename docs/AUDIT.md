# Stage 3 audit: bc-calc

## Delta audit 3: a5286c5..HEAD, before going public

Run on 2026-11-26 by a fresh session that made none of these commits. Scope: 21e9692 (D54), f8a3c22 (D55), 24e3257 (audit leftovers), f7dbb10 (docs), a855ce9 (D56), listed under "Post-audit changes after delta audit 2" below, plus a public-readiness sweep of the whole repo and its history. Every "done" and "passes" was treated as unverified. Sources: the orchestrator's wiki reading in the suite's captures/2026-11-26-wiki-checks.md section 3, taken as the orchestrator's claim (the wiki is blocked here); fieryhenry's reply in captures/2026-11-09-fieryhenry-reply.md for the credit wording; the four dev-only zips in docs/inputs/bc-dataset/PROVENANCE.json (SHA-256 equal to the listed values).

### Summary

Verdict: **push public when bc-dataset's first release is out.** The five fixes below are committed. Before the first push Andrew decides on the old build paths in git history (d3-mi1); at launch the two "not published" caveats are rewritten, which a test now enforces (d3-mi3). No formula, status, number or result changed in a5286c5..HEAD or in this audit.

| Severity | Found | Fixed | Left open |
|---|---|---|---|
| Blocker | 0 | 0 | 0 |
| Major | 0 | 0 | 0 |
| Minor | 5 | 5 (1 in part) | the history part of d3-mi1 (Andrew) |

Counts after the audit: formulas verified-in-game 0, cross-checked 0, cross-checked* 11, single-source 20, unverified 0; every full result `single-source`; cases golden 0, reference 37, wiki 34, regression 200, vectors 271.

### Step 1: fresh clone

At a855ce9, from a new clone in the scratch folder, Python 3.13.18: `make verify` passed (ruff clean; pytest 662 passed, 4 skipped: the two template-only ship-check tests and two `dev_zip` tests; 9 schemas and 278 data files; sample-check; wiki-cases-check 13; regression 200; vectors; 31 formula pages; data dictionary; claims 90 markers and 10 caveats, no unused-producer warnings; examples 10 commands). `make ship-check`: "ok, ready to ship". `BC_DATASET_RELEASE_ZIP=<zip> pytest tests/unit/test_dataset.py`: 22 passed for each of en, jp, kr and tw. No failures.

### Step 2: each commit against what it says

| Commit | Holds? | Checked how |
|---|---|---|
| 21e9692 (D54), a855ce9 (D56) | Yes, apart from d3-mi4. Under Andrew's rule (a wiki page counts where it states a rule) and the capture: `frame_rate` (Notes: "1f (frame) is a 1/30 second"), `level_total` (Explanation), `attack_interval` (Derived terms > Attack Cycle) and `backswing` (stated in words in Derived terms > Backswing and in Attack Cycle) are `cross-checked*`; `tba_frames` is `single-source`, since the page gives 2x only as other tools' convention and the cooldown as 2x - 1. | `registry.status_counts()` gives 0, 0, 11, 20, 0; the same 11 and 20 in README, ACCURACY (table, short version, status paragraph), FORMULAS, HUMAN_VERIFICATION step 10 and CHANGELOG. Statuses recomputed over every case: wiki 34 and regression 179 answered all `single-source` (21 regression refusals as recorded), reference 33 `single-source` and 4 `cross-checked*` (level-only quantities), as before. |
| f8a3c22 (D55) | Yes. The credit equals fieryhenry's suggested wording (links as plain URLs) in `--version` (its own line), in each command's `--help` (one line), in the top-level `--help` (wrapped by argparse; words exact) and in `input_source.data_credit` of JSON results and `--print-query` files; plain text keeps the short `input:` line. | CLI run from the clone and from a clean 3.12 install. A 1.0.0 query (X0001 at b54129a) and a 1.1.0 query (X0001 at a5286c5) run through `explain --json`: 1.2.0 results with the credit. A strict validator of a5286c5's result or query schema rejects a 1.2.0 file only for `data_credit` (the object is closed); without it the file passes. Only the local, unpublished v0.1.0 tag carries 1.1.0 and it moves at launch (D49), so no published consumer exists. The 200 regression cases, 34 wiki cases and 271 vectors differ from a5286c5 only in query schema version and `data_credit` (compared by script). |
| 24e3257 | Numbers yes; wording d3-mi5. Worked example recomputed from the sample: unit 0 form 0 base attack 8, level 10 multiplier 2.8, 8 x 2.8 = 22.4, rounded half up 22; treasure 300 gives 2.5, 22 x 2.5 = 55; critical 55 x 2 = 110, and BCU's double reading (int)(55 x 0.01 x 200) is 110, so the readings agree as printed. | Per-region ACCURACY table equals docs/scans/*.json; each region's burst counts sum to its forms (en 1,230 + 811 + 114 + 0 = 2,155). |
| f7dbb10 | Yes (docs only). | |

### Step 3: public-readiness sweep

- Secrets, personal data, employer: none beyond the identity block. Build-machine paths: d3-mi1. The captures/ files cited in formulas.json and RECON are the orchestrator's notes outside this repo (the convention since RECON section 12); the cited sources are the wiki revision links. The inputs' PROVENANCE notes and RECON.md (byte copy of bc-dataset f48d1eb) name Andrew's private repo ASM-21/bc-suite-wip: a name, not a secret.
- Commits: all 73 up to a855ce9 and this audit's have author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`, as does the v0.1.0 tagger; the only session link in any message is the trailer.
- Non-affiliation text verbatim in README, NOTICE and TAKEDOWN; TAKEDOWN says how to reach the maintainer; NOTICE lists every source with its licence status.
- A stranger's install, simulated in a clean Python 3.12.3 venv from a clone of HEAD: `bc-calc --version` prints the credit, `stats` on the en zip works, the README library example prints 700; the quick start's sample command without a clone exits 3 (d3-mi2). Before bc-dataset publishes, README and DATASET say plainly that only the shipped sample works; after, nothing made them change (d3-mi3).
- docs/LAUNCH_CHECKLIST.md now records this audit, the step for when bc-dataset publishes, the history decision and the credit in CLI output.

### Findings

| # | Finding | Evidence | Status |
|---|---|---|---|
| d3-mi1 | docs/inputs/bc-dataset/PROVENANCE.json named where the dev-only zips sat on the build machine (four absolute sandbox paths). Git history keeps such paths in 64 of the 73 commits up to a855ce9, from f21f495 on, including fb48e7f (v0.1.0); the older ones include a session folder id. | `git grep` of HEAD and of every commit. | Fixed 45479ec: file names only, with a note; `test_no_tracked_file_names_a_path_or_session_of_the_build_machine`, `test_dev_only_zips_are_named_by_file_name_only`. Open part: history (Andrew, LAUNCH_CHECKLIST). |
| d3-mi2 | README's quick start installed from the tag, then ran commands on fixtures/, which a pip install does not bring; no clone command, and no link to where release zips are. | Clean-venv run: exit 3. | Fixed 2177d14: clone lines before the first command, Releases link in README and DATASET; `test_readme_quick_start_clones_before_the_sample_commands`. |
| d3-mi3 | bc-calc goes public right after bc-dataset's first release, but the caveats `readme-no-dataset-release` and `dataset-not-yet-published` say there is none, and nothing tied them to the inputs; the launch checklist had no step for them. | caveats.txt; LAUNCH_CHECKLIST at a855ce9. | Fixed e1c7afa: `test_not_published_caveats_follow_the_inputs` fails once the inputs are from a published release while either caveat stays; checklist step added. |
| d3-mi4 | D56 wrote that the frame-rate quote "is in Notes and is still present at revision 519918" on the source citing 515398; the capture read 519918 only. | capture section 3; its header (revision ids at read time). | Fixed e9ee119 (note and RECON); `test_a_section_read_at_a_later_revision_says_so`. |
| d3-mi5 | Six formula pages, among them the new `critical_hit` example, said the ability is SYNTHETIC because "no form in the committed sample has this ability"; the sample lists critical for en unit 6 form 2, whose stats row is not in it. | fixtures/bc-dataset-sample-en/unit_form_abilities.csv. | Fixed e695bfb ("no form whose stats are in the committed sample"); `test_synthetic_worked_examples_say_truly_why_they_are_synthetic` checks it against the sample. |

Noted, not findings: piping output to `head` prints a BrokenPipeError traceback (since M3, outside the range); `input_source.data_credit` is added to any query's input source, also one typed by hand, while every input source the loader writes is bc-dataset's, built from BCData; library results without an input source carry no credit (D55 is about CLI output); D55's "no release ever carried 1.1.0" means no published release.

### Open items

1. d3-mi1, history: accept the old build paths or rewrite history before the first push (Andrew). The orchestrator's input feed writes those paths; the new test fails if a later copy brings them back.
2. At launch (LAUNCH_CHECKLIST): new inputs from the published bc-dataset release, the two caveats rewritten, CHANGELOG folded into 0.1.0, the tag moved (D49).
3. Unchanged from delta audit 2: nothing checked in game (MA5), wiki page history (HUMAN_VERIFICATION step 10), Q25.

### Final fresh-clone run

At e695bfb, from a new clone: `make verify` passed under Python 3.13.18 and 3.12.3 (pytest 669 passed, 4 skipped; claims 90 markers, 10 caveats; everything else as in step 1), and `make ship-check`: "ok, ready to ship". The commit recording this section changes docs only.

## Post-audit changes after delta audit 2

Made after a5286c5 (delta audit 2's record of its final fresh-clone run, below) by a build session, on Andrew's decisions of 2026-11-25 on that audit's open items. **Not audited.**

| Commit | Change | What it means for a user | Test |
|---|---|---|---|
| 21e9692 | D54 (d2-mi3): a wiki page counts as a second source only where it states a rule. `tba_frames` and `backswing` go back to `single-source`; their notes say the wiki implies them through its 2x - 1 cooldown convention. Status table: cross-checked* 10, single-source 21 (README, ACCURACY, FORMULAS, HUMAN_VERIFICATION). | The status table no longer counts two formulas on a rule the wiki only implies. No result's number or status changes: every full calculation was already `single-source`. | `test_a_rule_the_wiki_only_implies_is_not_a_second_source` |
| f8a3c22 | D55 (D51's open default): fieryhenry's full credit in every `--help` and in `--version`, and in JSON as `input_source.data_credit` (results and `--print-query` files from bc-dataset, also for older query files); plain text results keep the short `input:` line. Query and result schema 1.2.0; regression and attack-cycle wiki cases re-recorded for the field, no value changed. | Anyone who copies JSON output or a saved query also carries the credit BCData's maintainer asked for. A strict validator of the closed 1.1.0 result schema rejects 1.2.0 results (no release carried 1.1.0). | five tests in tests/unit/test_cli.py |
| 24e3257 | Stage 3 mi6: the `critical_hit` page gets a worked example (a real row's 55 doubled to 110). mi10: the 15 unused scan claim producers now fill a per-region refusal table in ACCURACY; one unused producer removed. | A reader can check the critical-hit step by hand; ACCURACY shows each region's refusal reasons; `make verify` no longer prints 15 warnings. | formula-docs-check; claims check (90 markers) |
| f7dbb10 | This section and docs/PROGRESS.md. | | docs only |
| the commit adding this row (`git log -1 -- docs/AUDIT.md`) | D56, from the orchestrator's wiki reading of 2026-11-26 (captures/2026-11-26-wiki-checks.md section 3): d2-mi9 closed, the five wiki sources cite the sections read (frame rate, Special Abilities > Notes, still present at 519918; plus levels, Level-up > Explanation; Attack Timings > Derived terms > Attack Cycle, Terms > Time Between Attacks, Derived terms > Backswing). The page states the backswing rule in words, so D54 is corrected for it: `backswing` is `cross-checked*` again, `tba_frames` stays `single-source`; table 11 and 20. AUDIT and PROGRESS rows. | Source records now point at the section that holds each quote. The status table counts backswing on a rule the wiki does state. No result's number or status changes. | `test_wiki_sections_are_the_ones_read_on_2026_11_26`; the two D54 tests updated |

d2-mi9 is closed (D56). Still open from delta audit 2: item 4 (bc-dataset release, in-game looks, wiki page history, Q25). The v0.1.0 tag stays on fb48e7f (D49).

Resume prompt for a delta audit of these: "Read CLAUDE.md completely, then docs/SPEC.md, docs/PROGRESS.md and docs/AUDIT.md. Run a delta audit of every commit after a5286c5 (docs/AUDIT.md, 'Post-audit changes after delta audit 2'), as a fresh session that did not make them: check D54's relabel and D56's correction (backswing, the wiki sections) against the registry, the docs and captures/2026-11-26-wiki-checks.md section 3, D55's credit in every --help, --version and JSON output, query and result schema 1.2.0 (older queries still read), the re-recorded regression and wiki cases (no value changed), and the two audit-leftover fixes; read docs/DECISIONS.md D54 and D55 only after checking; fix in place with tests and record the result at the top of docs/AUDIT.md. Do not push or retag (D49)."

## Delta audit 2: 9052678..HEAD (live data)

Run from 2026-11-20 to 2026-11-25 by a fresh session that did not build or audit this repo; usage limits stopped it twice and it resumed each time from the same scratch state. Scope: every commit after 9052678 up to 30d451b: 8fee1a3 (wiki checks, D48, D49), 3216dbf (bc-dataset f48d1eb inputs), 4fbfc9a (vendored sample, regression re-record), 2bd708f (scans, wiki cases, candidates), 20388eb (docs, schemas, claims, credit; D50 to D53), 30d451b (the post-audit list below). Every "done", "verified", "matches" and "passes" in those commits was treated as unverified. docs/DECISIONS.md and docs/PROGRESS.md were read only at step 6. Sources: the four dev-only zips in docs/inputs/bc-dataset/PROVENANCE.json (`release_assets_dev_only`); Battle Cats Ultimate BCU_java_util_common at 8920447e and battlecatsinfo at 4baf8c1b (partial clones); BCData's GitHub copy at ce139aac (sparse clone of `14.7.0en` and `15.0.0jp` unit files); the orchestrator's wiki readings in the suite's captures/2026-11-06-wiki-checks.md and captures/2026-11-09-wiki-checks.md, checked for internal consistency only (the wiki is blocked from the sandbox).

### Summary

Verdict: **ship after the listed fixes.** The fixes are committed (below). Every number checked holds on the live data: 28 of 28 re-derived records agree with bc-calc (26 seeded, seed 20261125, plus two rounding-boundary refusals), the scans rerun on all four zips give the committed counts, the 13 attack-cycle cases match the pages, the zips and the raw 14.7.0 rows, and the 200 regression values and queries are unchanged since 9052678. The problems were in what the text says about the wiki sources added by D48 and in where the BCData credit appears.

| Severity | Found | Fixed | Left open |
|---|---|---|---|
| Blocker | 0 | 0 | 0 |
| Major | 0 | 0 | 0 |
| Minor | 9 | 8 (2 in part) | 1, plus 2 open parts; reasons below |

Top risks:

1. The five D48 relabels rest on one reading of the wiki, through the orchestrator's capture. For `frame_rate`, `level_total` and `attack_interval` the page states the rule; for `tba_frames` and `backswing` it implies it (the cooldown is given as 2x - 1, the cycle in two forms). Under a stricter reading those two stay `single-source` and the table reads 10 and 21, not 12 and 19 (d2-mi3; Andrew's call, D48).
2. Unchanged from the earlier audits: nothing is verified in game, every full result is `single-source`, and bc-dataset has published no release (MA4, MA5).
3. The wiki source records name page sections that the captures do not record (d2-mi9): a provenance detail, not a number, that only a browser can settle.

### Step 1 and 2: fresh clone

- At 30d451b, from a new clone in the scratch folder: `make verify` passed under Python 3.13.18 and under 3.12.3 (ruff clean; pytest 644 passed, 4 skipped: the two template-only ship-check tests and two `dev_zip` tests; 9 schemas and 278 data files; sample-check ok; wiki-cases-check 13 ok; regression 200; vectors; 31 formula pages; data dictionary; claims 67 markers and 10 caveats with 16 unused-producer warnings; examples 10 commands). `make ship-check`: "ok, ready to ship".
- `BC_DATASET_RELEASE_ZIP=<zip> pytest tests/unit/test_dataset.py` passed for each of the four zips (22 tests, none skipped), so the `dev_zip` tests, including the new `test_full_release_labels_match_bc_datasets_shown_label`, pass in en, kr, tw and jp.
- Each zip's SHA-256 matches PROVENANCE.json `release_assets_dev_only` and LATEST.json. All 141 files in docs/inputs/bc-dataset/ match their listed SHA-256, and ID_SCHEME.md, columns.yml, DATA_DICTIONARY.md, LATEST.json and RECON.md are byte-equal to bc-dataset f48d1eb.
- After the fixes: results under "Final fresh-clone run" at the end of this section.

No failures.

### Step 3: each change against what it says

| Commit | Does what it says? | Test | Notes |
|---|---|---|---|
| 8fee1a3 (D48, D49) | Yes for the numbers and labels. Each new S3 source cites a revision present in the captures (Level-up 437316, Special Abilities 515398, Treasure 515737, Attack Timings 289931) with the quoted text the capture gives. All five relabelled formulas cite BCU at 8920447e plus the wiki and carry `independence_unproven: true`, so they show `cross-checked*`, as the suite rule of 2026-10-31 requires. The 13 cases' page values (hits, backswing, Attack CD, cycle) equal the captures for every case, and every cycle checks by hand: last hit + max(CD, backswing). The fruit factors correctly stay `single-source`. | registry tests; wiki tier | The wiki text said "states this rule" for `tba_frames` and `backswing` (d2-mi3); ACCURACY's short version and HUMAN_VERIFICATION step 10 were not updated (d2-mi1, d2-mi2). |
| 3216dbf (inputs) | Yes: hashes above. | inputs' PROVENANCE.json | |
| 4fbfc9a (sample, regression) | Yes. `make sample-check` fails on a changed CSV and on an extra file; `--write` changes only `copied_utc`. Regression: 0 of 200 `recorded_value` or `recorded_error` changed since 9052678, and 0 queries changed apart from `input_source`; `--write` changes only `recorded_on`. Version-bound tests now read LATEST.json; nothing weakened (the moved `level_total` note check now uses `enemy_hp`, which is still single-source). | sample-check; regression-check; `dev_zip` tests | |
| 2bd708f (scans, wiki cases, candidates) | Yes. `tools/readings_scan.py` rerun on all four zips: counts, `input_source` and zip SHA-256 identical to docs/scans/. `tools/wiki_cycle_cases.py --write` on the en zip rebuilds the 13 cases byte for byte; the check fails (exit 1) when a case's time between attacks or foreswing is changed. The 13 rows match in en, kr, tw and jp 15.x and in raw BCData `14.7.0en` and `15.0.0jp` (unit files, BCU's indices 4, 13, 59 to 62). `docs/audit/recheck_candidates.py` on the en zip: 30 of 30 rows keep name, caps and outcome; every "highest level" row is still at the live caps. | wiki-cases-check; scan schema; claims | |
| 20388eb (docs, schemas, claims, credit) | Mostly. The 6 of 61 input columns: in all four zips' `_columns`, exactly `unit_form_stats.hp`, `attack_1_damage`, `foreswing_frames`, `time_between_attacks_frames`, `enemy_stats.hp` and `attack_1_damage` have `verification` cross-checked, `independence_unproven` true and `verification_shown` cross-checked*; the other 55 are single-source. A `--json` result on the en zip (unit 25 form 0) labels 42 cat columns with those four as `"cross-checked"` and true. RECON section 13's ability counts hold (853 en, kr, tw and 856 jp forms with an unmodeled ability; zombie_killer 217, weaken 200, ...), every one of the 47 cat ability keys has carriers in raw `14.7.0en` and `15.0.0jp` by the registry's presence rules, and the Level-up cases' stated inputs equal the live en rows. | test_credit.py; claims | The credit was missing from two docs that show data values, NOTICE miscounted the cat pages, and the kr and tw versions were not in claims (d2-mi4 to d2-mi6). The zips' `_columns.status` field says single-source for the six while `verification` says cross-checked; bc-calc reads `verification`, which is right per bc-dataset's DATA_DICTIONARY. |
| 30d451b | Yes (docs only). | | |

No code that computes a number changed in 9052678..HEAD: in `src/` only the dataset module's docstring and the new `BCDATA_CREDIT` constant.

### Step 4: re-derived records

Scripts: `docs/audit/delta2_expect.py` (independent: reads the zips' CSV rows and applies the rules as read in BCU at 8920447e, `UnitLevel.getMult` in 32-bit float, `Entity.java` line 1511, `AtkModelEntity.java` line 75, `EEnemy.getDamage` lines 86-157 with `EUnit.getOrbGood` and `getOrbMassive`, `Treasure.getMASSIVESATK`, `DefaultData.getItv`, `EStage.java` lines 34 and 116; plus battlecatsinfo's 64-bit `getLevelMulti` and rounding, and exact arithmetic, to predict refusals; it does not import bc_calc) and `docs/audit/delta2_compare.py` (runs the bc-calc CLI with `--json`, or the library for enemy health). Seed **20261125**. All match.

| # | Record (region, unit or enemy, form) | Inputs | By hand | bc-calc |
|---|---|---|---|---|
| 1 | stats en 486/0, attack | level 29+31, treasure 300, base 100 | 3200 | 3200 |
| 2 | stats en 774/0, attack of hit 3 | 49+15, 300, base 720 | 23760 | 23760 |
| 3 | stats en 478/1, attack | 41+0, 300, base 1835 | 41287 | 41287 |
| 4 | stats en 118/1, attack | 16+35, 222, base 630 | 14622 | 14622 |
| 5 | stats en 582/0, attack of hit 2 | 24+34, 0, base 300 | 3720 | 3720 |
| 6 | stats jp 620/2, health | 30+15, 100, base 5000 | 73500 | 73500 |
| 7 | stats jp 696/1, health | 1+38, 0, base 860 | 7396 | 7396 |
| 8 | stats jp 801/1, attack | 5+0, 0, base 2200 | 3960 | 3960 |
| 9 | stats en 486/0, attack | 37+56, 237, base 100 | 3375 | 3375 |
| 10 | stats en 26/0, health | 12+0, 150, base 600 | 3360 | 3360 |
| 11 | stats en 847/0, attack (unit new after 14.7.0) | 33+46, 237, base 240 | 7708 | 7708 |
| 12 | stats en 834/0, attack (new after 14.7.0) | 16+0, 150, base 170 | 1190 | 1190 |
| 13 | stats jp 860/0, health (new after 14.7.0) | 31+0, 0, base 100 | 700 | 700 |
| 14 | burst en 205/0, Strong Against vs floating | 31+4, treasure 300, fruit 0: 14625 x 1.5 | 21937 | 21937 |
| 15 | burst jp 784/1, Massive Damage vs black | 16+0, 0, black fruit 300: 1320 x 4 | 5280 | 5280 |
| 16 | burst en 531/1, Insane Damage vs black | 3+0, 0, black fruit 300: 672 x 6 | 4032 | 4032 |
| 17 | burst jp 630/0, Strong Against vs relic | 7+0, 19, no fruit for relic: 349 x 1.5 | 523 | 523 |
| 18 | DPS en 691/0, traitless | 20+0, 300, interval 119: 25 x 30 / 119 | 6.3025 | 6.3025 |
| 19 | DPS jp 627/1, traitless | 1+18, 300, interval 209: 2472 x 30 / 209 | 354.8325 | 354.8325 |
| 20 | attack interval W0027, en 280/0 Fortressy | zip foreswing 52, time between attacks 0; page animation 126 | 126 (page 126) | 126 |
| 21 | attack interval W0023, en 25/2 Awakened Bahamut | hits 5, 10, 20, time 0; animation 93 | 93 (page 93) | 93 |
| 22 | attack interval W0022, en 25/0 Bahamut | foreswing 121, time 480; animation 151 | 121 + max(479, 30) = 600 (page 600) | 600 |
| 23 | attack interval jp 870/0 (new after 14.7.0) | foreswing 32, time 440, animation 56 | 32 + max(439, 24) = 471 | 471 |
| 24 | attack interval jp 852/1 (new after 14.7.0) | foreswing 36, time 0, animation 84 | 84 | 84 |
| 25 | enemy health en 208, 700% | base 45000; the enemy is an alien | refused (alien enemies are not modeled; LIMITATIONS, Q5) | refused (UnsupportedMechanic) |
| 26 | enemy health jp 574, 1000% | base 100000 | 1000000 | 1000000 |
| 27 | C01, en 5/1, attack | 20+89, 300, base 165 | exact 7302, BCU 32-bit 7300: refuse | exit 4, ReadingsDisagree |
| 28 | C04, en 75/0, attack | 60+66, 300, base 1255 | exact 53652, BCU 32-bit 53650: refuse | exit 4, ReadingsDisagree |

The first run of the script did not model the alien refusal (record 25); bc-calc's refusal is the documented one, and the committed script now predicts it. Every answered stat had all three readings equal. All statuses are `single-source`, as the weakest-formula rule gives.

### Step 5: headline claims and the choices behind them

| Claim (README, ACCURACY) | Choice it depends on | Varied to | Survives? |
|---|---|---|---|
| No number has been checked in game | none | n/a | Yes: tests/golden/ holds only CANDIDATES.md. |
| Status table 0 / 0 / 12 / 19 / 0 | D48: the wiki is a second source where it states or implies the rule; D40: asterisk; D43: battlecatsinfo is not a source | Only rules the page states in words count | **No**: `tba_frames` (the page gives 2x - 1 and says 2x is other tools' convention) and `backswing` (implied by two forms of the cycle) stay single-source: 10 and 21. |
| | | The wiki is not counted until its independence is shown | **No**: 0 and 31. The README's asterisk row already says independence is not shown. |
| Every full result is `single-source` | weakest-formula rule | either variation above | Yes: `rule_round_half_up`, damage order and `hit_timing` are single-source in every case. |
| 13 attack-cycle wiki cases agree | the "- 1" in the interval | drop it, or use - 2 | 10 of 13 cases fail either way (all but Fortressy, Awakened Bahamut and Redhead Yuki Cat), so the wiki tier now tests the "- 1"; before D48 only the partly circular reference cases did. |
| 6 of 61 input columns are `cross-checked*` | which label field is read (`verification`, not `status`); which 61 columns | read `status` instead | Yes as stated; with `status` all 61 would be single-source, but bc-dataset documents `verification` as the suite label. Same in all four zips. |
| Data: en, kr, tw 15.6.1, jp 15.7.2, "the game can be a version ahead" | retrieval on 2026-11-12 | compare with the wiki's Game_Updates dates (orchestrator capture) | Yes with its hedge: the capture dates Japanese 16.0 to 2026-11-09, so jp data was already a version behind when fetched. |
| Readings-disagree share 0.9% in all regions | treasures 0 and 300 | treasures 100 and 200 (en) | Yes: 8,226 of 937,998 (0.877%) again. |
| No ability new in 15.x | the registry's presence rules | count over raw rows | Yes: all 47 keys have carriers in raw `14.7.0en` and `15.0.0jp`. |
| DPS 44.59 (README example) | caller's interval 37, 30 frames per second | 60 frames per second; interval 38 | Only under 30 and 37 (89.19, 43.42), as the Stage 3 audit found; labeled single-source and "supplied by the caller". |
| Unit file cells 117 and 118 are not published (Q25) | bc-dataset's survey | n/a | Not rechecked: the survey file is on a private branch; the claim is attributed to bc-dataset D-63. |

### Step 6: decisions and statuses

- Every post-audit change has a decision: 8fee1a3 D48 and D49; 3216dbf, 4fbfc9a and 2bd708f D50; 20388eb D50 to D53. Each states its basis. D48's basis says "the wiki states these rules" for all five, which is loose for two (d2-mi3); DECISIONS is a dated record, so it is not rewritten here.
- Open for Andrew, each with its default: D51 (CLI output keeps its `input:` line naming "BCData (fieryhenry), Forgejo" and the commit, not the full credit, unless Andrew asks); D52 (text output does not list column labels); D49 (tag moves to the final verified commit at launch; until then v0.1.0 stays on fb48e7f, checked: the tag object points at fb48e7f).
- ACCURACY statuses: each of the 12 `cross-checked*` formulas cites BCU at 8920447e and a wiki revision with `oldid=` that appears in the captures; each `single-source` formula cites one source family or the caller. Tier counts reproduce from the files: golden 0, reference 37, wiki 34, regression 200, vectors 271.

### Step 7: legal and content sweep of the diff

- No raw game files: the diff adds derived rows only (vendored sample, wiki case cat blocks) and counts. No media, no secrets, no personal data beyond the identity block, no employer. Every commit from 9052678 on, and every commit of this audit, has author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`.
- Non-affiliation text verbatim in README and NOTICE; docs/TAKEDOWN.md unchanged.
- BCData credit, in fieryhenry's words: in README, NOTICE, DATASET, ACCURACY, RECON, CANDIDATES, every formula page with real rows, the vendored sample's PROVENANCE.json and the 13 rebuilt wiki cases. Missing in docs/CLI.md and docs/SELF_CHECK.md (fixed, d2-mi4). The 200 regression files and tests/vectors/vectors.json name the source (`BCData (fieryhenry), Forgejo` and its URL) but not the credit sentence; NOTICE carries the credit for them. The inputs' PROVENANCE.json (the orchestrator's file) has "hosted by" without "which is", which is "to that effect".
- Copied code: no function that computes a number changed in the diff. The three most complex changed functions are tooling: `wiki_cycle_cases.rebuild` and `page_problems`, `vendor_sample`'s check and write, and the claims producer `_input_column_labels`; none has a Battle Cats Ultimate counterpart and none shares text with it. The formula the diff relabels most, `timing.attack_interval`, against BCU `DefaultData.getItv` (`getLongPre() + Math.max(getTBA() - 1, getPost())`): same rule, which it must be, but bc-calc's function validates inputs, computes named steps and notes which term decides; no shared text.

### Step 8: docs

- `make examples`: 10 commands pass. Also run by hand: `tools/readings_scan.py`, `tools/wiki_cycle_cases.py --dataset ... --write`, `tools/vendor_sample.py --write`, `tools/regression.py --write`, `docs/audit/recheck_candidates.py`: all work as their docs say.
- `tools/claims.py --lint-numbers`: README's loose numbers are the same accepted set as before (heading "30 seconds", example inputs, Python literals, licence version). After the fixes: 74 markers, 10 caveats.
- docs/LAUNCH_CHECKLIST.md now matches the state: this audit done, tag local on fb48e7f, moves to the final commit at launch (D49), push after bc-dataset publishes.
- CLI: `--help` of all five commands and the top level exit 0; error paths on the live zip (missing dataset 3; unknown unit or form, level 0 or 999, treasure 301, interval 0, missing query file, fruit for relic 2; unknown enemy abilities, no animation length, unmodeled wave 4) all print what, why and what to do, with no stack trace.

### Findings

#### Minor

| # | Finding | Evidence and reproduction | Status |
|---|---|---|---|
| d2-mi1 | ACCURACY's short version said everything except the level, treasure, critical and Metal formulas rests on BCU alone; after D48 the frame rate and the attack-cycle rules are `cross-checked*` too. | docs/ACCURACY.md at 30d451b, first paragraph, against `bc-calc formulas`. | Fixed c9019ed; `test_accuracy_short_version_names_every_cross_checked_formula`. |
| d2-mi2 | HUMAN_VERIFICATION step 10 said "the seven formulas" and named only the D40 pages; 12 formulas now rest on BCU plus the wiki, including Attack Timings. | Step 10 at 30d451b. | Fixed c9019ed (count now a claim); `test_human_verification_step_10_covers_every_page_the_wiki_formulas_rest_on`. |
| d2-mi3 | `tba_frames` and `backswing` said "The wiki states this rule". Per the capture, Attack Timings gives the cooldown as 2x - 1 (and calls 2x other tools' convention) and the cycle in two forms; the two rules follow from that but are not stated. | captures/2026-11-06 finding 1 and 2026-11-09 "bc-calc"; `wiki_check` in formulas.json. | Wording fixed c9019ed; `test_wiki_notes_say_the_wiki_states_a_rule_only_where_it_does`. Open part: whether implied rules count as a second source (D48) is Andrew's call; the status is unchanged. |
| d2-mi4 | The BCData credit was missing from docs/CLI.md (example output from the sample) and docs/SELF_CHECK.md (BCData rows), though D51 requires it wherever data values are shown. | `grep -L "which is hosted by fieryhenry" docs/CLI.md docs/SELF_CHECK.md` at 30d451b. | Fixed 2036fca; both added to `test_docs_that_show_data_carry_the_credit`. Open part: CLI output itself (D51 default, Andrew). |
| d2-mi5 | NOTICE said "the eleven cat pages" behind W0024 to W0034; they are ten pages (Madoka Cat's two forms share revision 504560), and the wiki row named only the Level-up examples as test cases. | Distinct `revision_url` titles in tests/wiki/. | Fixed 2036fca; `test_notice_lists_every_wiki_revision_bc_calc_uses`. |
| d2-mi6 | "en, kr and tw 15.6.1" in README and ACCURACY was checked only against en's version and in LIMITATIONS only against kr's; tw was checked nowhere (producer `inputs-tw-version` unused). | claims warnings at 30d451b. | Fixed 6745f9a; claims check. |
| d2-mi7 | DATASET.md said bc-dataset's own audit had passed without PROVENANCE's hedge that its live-data delta audit had not run; ACCURACY said that audit "has not run yet", which is no longer true (bc-dataset audit 4, 2026-11-25, changed none of the copied files). | docs/inputs/bc-dataset/PROVENANCE.json notes; bc-dataset docs/AUDIT.md "Audit 4". | Fixed c8df3be and a9ebc5b (docs). |
| d2-mi8 | LAUNCH_CHECKLIST said bc-calc cites three wiki page revisions, and asked for this audit. | Formula S3 sources: four pages, six revisions; wiki cases: ten cat pages. | Fixed c8df3be and a9ebc5b (docs). |
| d2-mi9 | The 2026-11-11 S3 sources give section names the captures do not record ("Special Abilities, section frames", "Attack Timings, section attack cycle"; "Level-up, section Level Caps" fits the section list of the 2026-10-23 capture but is not confirmed for the quote). | formulas.json `path` fields against the captures. | Open: a provenance detail, not a number; needs the page (browser item 2). |

Not findings, noted: the zips' `_columns.source_paths` for `units.region` still cite BCData's GitHub copy, and bc-dataset's audit 4 lists metadata in the zips that is behind its code (its A4-m2, A4-m6); bc-calc reads neither. 15 unused claim producers still print warnings (mi10 of the Stage 3 audit).

### Fixes (author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`)

| Commit | Fix | Test |
|---|---|---|
| c9019ed | D48 statements: ACCURACY short version, HUMAN_VERIFICATION step 10, `tba_frames` and `backswing` notes | three new tests in tests/unit/test_registry.py (each fails before the fix) |
| 2036fca | Credit in CLI.md and SELF_CHECK.md; NOTICE wiki row and vectors | test_credit.py (fails before the fix) |
| 6745f9a | Each region's data version in its own claim | claims check (74 markers) |
| c8df3be | DATASET and LAUNCH_CHECKLIST stale lines | docs only |
| a9ebc5b | ACCURACY bc-dataset audit line; LAUNCH "Before anything"; CHANGELOG [Unreleased] | docs only |
| the commit adding this section | this section, docs/PROGRESS.md, docs/audit/delta2_expect.py and delta2_compare.py | lint |

No status, formula, result or headline number changed. No test was weakened. The v0.1.0 tag stays on fb48e7f (D49).

### Open items

1. d2-mi3 (Andrew): keep `tba_frames` and `backswing` as `cross-checked*` on an implied rule (D48, the current default), or make them `single-source` (counts 10 and 21).
2. d2-mi9: record the section headings of the 2026-11-11 quotes.
3. D51 (Andrew): CLI output keeps the short `input:` line (default) or adds the full credit.
4. Unchanged: bc-dataset publishes a release (MA4), then rerun FIRST_RUN_CHECKLIST item 11; an in-game look at any CANDIDATES row (MA5); the wiki page history (HUMAN_VERIFICATION step 10); Q25 needs a source that reads unit file cells 117 and 118.
5. Orchestrator: bc-dataset is now at a06b9be (audit 4 done, verdict ship); none of the files bc-calc copied changed after f48d1eb, so no new snapshot is needed for bc-calc's inputs, but PROVENANCE.json's note that the delta audit "has not run yet" is the orchestrator's to update.

### Needs a browser or a human

1. Wiki page histories (HUMAN_VERIFICATION step 10): Level-up, Special Abilities, Treasure and Attack Timings. Decides whether the 12 `cross-checked*` formulas can become plain `cross-checked`.
2. On Special Abilities 515398, Attack Timings 289931 and Level-up 437316: note the section heading above each quote bc-calc cites (d2-mi9).
3. In the game: C01 to C06 in tests/golden/CANDIDATES.md (records 27 and 28 above are C01 and C04), or any other row.
4. Andrew: items 1 and 3 of the open items; D49 at launch.

### Final fresh-clone run

After the audit commits, from a new clone (results recorded below the line when the run finishes):

---

At adfdaf7, from two new clones: `make verify` passed under Python 3.13.18 and under 3.12.3 (ruff clean; pytest 650 passed, 4 skipped; 9 schemas and 278 data files; sample-check, wiki-cases-check 13, regression 200, vectors, 31 formula pages, data dictionary; claims 74 markers and 10 caveats with 15 unused-producer warnings; examples 10 commands), and `make ship-check` printed "ship-check: ok, ready to ship" under both. The `dev_zip` tests passed from the new clone with the en and jp zips. The only commit after adfdaf7 adds this paragraph.

## Post-audit changes after the delta audit

Made after the last audited commit, 9052678 (the delta audit's record of its final fresh-clone run, below), by the orchestrator and by build sessions. **Not audited.** A delta audit should cover 9052678..HEAD.

| Commit | By | Change | Checked by |
|---|---|---|---|
| 8fee1a3 | build session, 2026-11-11 | Wiki checks of 2026-11-11 (D48): `level_total`, `frame_rate`, `attack_interval`, `backswing`, `tba_frames` become `cross-checked*` with the wiki; Q10 closed, Q17 still open; 13 attack-cycle wiki cases W0022 to W0034 (then on bc-dataset b584f08 rows); D49 answers D47. Status counts: cross-checked* 12, single-source 19. | wiki tier; registry tests |
| 3216dbf | orchestrator, 2026-11-19 | docs/inputs/bc-dataset/ replaced by a snapshot of bc-dataset f48d1eb: live data, en, kr and tw 15.6.1 and jp 15.7.2, from BCData on Forgejo at 8644713; table schema 1.3.3; 20 registry columns `cross-checked*` from bc-dataset's wiki sample. | inputs' PROVENANCE.json hashes |
| 4fbfc9a | build session, 2026-11-19 | Vendored sample refreshed by the new `tools/vendor_sample.py` (`make sample-check` in verify); 200 regression cases re-recorded (same queries, values and errors; only input source); formula pages take the sample's version and carry the BCData credit; version-bound tests read LATEST.json; new dev-zip test against bc-dataset's `verification_shown`. | `sample-check`, `regression-check`, `formula-docs-check`; tests |
| 2bd708f | build session, 2026-11-19 | Readings scans on the four live dev-only zips (docs/scans/; en forms 2,062 -> 2,155, readings disagree 7,924 -> 8,226, share 0.88% unchanged); W0022 to W0034 rebuilt from en 15.6.1 rows by the new `tools/wiki_cycle_cases.py` (`make wiki-cases-check` in verify), all 13 still agree; CANDIDATES.md rechecked (30 of 30 same outcome; C24 renamed with the data). | scan schema; `wiki-cases-check`; claims |
| 20388eb | build session, 2026-11-19 | Docs, schemas and claims on the live data (D50 to D53): ACCURACY's input-data paragraph (6 input columns `cross-checked*`, 55 `single-source`), data versions as claims, Q3, Q14, new Q25 (unit file cells 117 and 118), LIMITATIONS, RECON section 13, schema examples, NOTICE (Forgejo BCData row, newer wiki revisions), checklists, CHANGELOG; BCData credit in every place data is shown or shipped, kept by tests/unit/test_credit.py. | claims (67 markers, 10 caveats); examples; tests |
| the commit adding this section (`git log -1 -- docs/AUDIT.md`) | build session, 2026-11-19 | This section and docs/PROGRESS.md. | docs only |

No formula, status or result changed in these commits: formula counts are cross-checked* 12 and single-source 19 since 8fee1a3, and every regression value, wiki case and candidate outcome is the same on the live data. What a delta audit should look at first:

1. D48's five relabels and the 13 attack-cycle cases against the page values in docs/RECON.md section 12 (the wiki is blocked from the sandbox; the readings came through Andrew's browser).
2. The six `cross-checked*` input columns (D52): `_columns` of each live zip against docs/inputs/bc-dataset/columns.yml, and a `--json` result's `input_source`.
3. The two new tools (`tools/vendor_sample.py`, `tools/wiki_cycle_cases.py`) and that `make verify` really fails when the fixture or a wiki case drifts.
4. The scan numbers, by rerunning `tools/readings_scan.py` on the dev-only zips listed in docs/inputs/bc-dataset/PROVENANCE.json (`release_assets_dev_only`).
5. That the BCData credit appears in the maintainer's words wherever data values are shown or shipped (D51), and whether CLI output should carry it too.
6. Q25: whether anything about the new unit file cells can be sourced.

Resume prompt for that audit: "Read CLAUDE.md completely, then docs/SPEC.md, docs/PROGRESS.md and docs/AUDIT.md. Run a delta audit of every commit after 9052678 (listed in docs/AUDIT.md, 'Post-audit changes after the delta audit'), as a fresh session that did not make them: treat each claim as unverified, re-derive at least 10 seeded outputs from the live dev-only zips and from raw sources where reachable, read docs/DECISIONS.md D48 to D53 only after checking the changes, fix in place with tests, and record the result at the top of docs/AUDIT.md. Do not push or retag; the local v0.1.0 tag stays on fb48e7f until launch (D49)."

## Delta audit: post-audit changes

Run on 2026-11-05 and 2026-11-06 by a fresh session that did not build or audit this repo. Scope: every change after the Stage 3 audit, 5abfd82..fb48e7f (MA1 JSON flag b10af37; MA3 relabel 0cc258a; column flags ac041a9; Q19, mi7, mi8 e28bae1; bc-dataset 04eb5bc inputs db4f8ad and 53f5284; the first release commit 06d6b3c; bc-dataset b584f08 inputs f9b472f; the battlecatsinfo relabel D43, D44, D45 and the release commit fb48e7f). Every claim about those changes was treated as unverified. docs/DECISIONS.md and docs/PROGRESS.md were read only at step 5. The audit started at 06d6b3c, was stopped by a usage limit, and was restarted from a fresh clone of fb48e7f; both passes are reported.

### Summary

Verdict: **ship after the listed fixes.** The fixes are all committed (below). The numbers are right: 30 of 30 seeded outputs re-derived from the raw sources match, the 200 regression values are unchanged since 5abfd82, and the readings scans and the 30 golden-case candidates give the same counts and outcomes on the b584f08 builds. The problems were in what the text says.

| Severity | Found | Fixed | Left open |
|---|---|---|---|
| Blocker | 0 | 0 | 0 |
| Major | 1 | 1 | 0 |
| Minor | 14 | 14 (3 in part) | 3 parts, reasons below |

Top risks:

1. Before the fix, bc-calc's refusals and README told players that bc-dataset does not publish enemy abilities or star values. Since b584f08 it does; bc-calc 0.1.0 just does not read them (D44). Fixed (DA-MA1).
2. The tag: **v0.1.0 points at fb48e7f, which is no longer the latest commit.** The commits after it are this audit's fixes and records. Retagging is left to the orchestrator; the fixes are listed under `[Unreleased]` in CHANGELOG.md and would move into 0.1.0 if the tag moves.
3. Unchanged from the Stage 3 audit: no bc-dataset release (MA4), no in-game evidence (MA5). After D43 every real calculation is `single-source`; 7 formulas are `cross-checked*` on Battle Cats Ultimate plus the wiki, pending the wiki's page history (HUMAN_VERIFICATION step 10).

### Step 1: fresh clone

- At 06d6b3c: `make verify` passed (ruff clean; pytest 615 passed, 3 skipped; 9 schemas and 265 data files; regression 200; 31 formula pages; claims 55 markers and 9 caveats; examples 10 commands). `make ship-check`: "ok, ready to ship".
- At fb48e7f: `make verify` passed (616 passed, 3 skipped) under Python 3.13 and under Python 3.12.3, the version CI pins. `make ship-check`: ok.
- At d51e919 (after the fixes): `make verify` passed (622 passed, 3 skipped) under 3.13 and 3.12.3; `make ship-check`: ok.
- At fdf1960 (this section and the audit scripts added), from a new clone: `make verify` passed (622 passed, 3 skipped) under 3.13 and 3.12.3; `make ship-check`: ok. The only commit after fdf1960 adds this line.
- The `dev_zip` test passed against the en dev zips of both 04eb5bc and b584f08 (`BC_DATASET_RELEASE_ZIP=... make test`).

No failures.

### Step 2: each change against what it says

| Change | Does what it says? | Test | Notes |
|---|---|---|---|
| MA1 (b10af37): JSON `independence_unproven`, status keeps the four A3 values, result schema 1.1.0 | Yes. Checked on every vector case and on `formulas --json`. | `test_json_carries_unproven_independence`, `test_independence_flag_is_false_below_cross_checked`, `test_formulas_lists_every_formula` | No decision row (mi11). The 1.0.0 result schema was closed, so a strict 1.0.0 validator rejects 1.1.0 results; no release carried 1.0.0 (noted in D46). |
| MA3 (0cc258a), then D43 (fb48e7f): labels | Yes. 7 `cross-checked*` (BCU plus wiki, each with an `oldid=` revision URL), 24 `single-source`, none plain. Re-derived from the sources listed in formulas.json by the rule in `docs/audit/delta_rederive.py`: no mismatch. | `test_plain_cross_checked_needs_an_in_game_source`, `test_battlecatsinfo_never_counts_as_a_second_source` | Seven wiki notes still said "so the asterisk stays" (mi2); `burst_damage` and `dps` got a note naming BCU as their one source though they cite only battlecatsinfo (mi1). |
| D43 basis | Yes. The reply on github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50 was read directly (2026-11-06): the quote in RECON section 11 matches word for word. It was posted by the `battlecatsinfo` account and signed "ianfun from battlecatsinfo". | n/a | |
| Column flags (ac041a9, 53f5284): `column_independence_unproven`, per-column field read, fallback for old inputs | Yes. All 61 columns against the raw `_columns` table in the 04eb5bc and b584f08 en zips: no mismatch (14 `cross-checked*` at 04eb5bc; 61 `single-source` at b584f08). | `test_the_per_column_independence_field_is_read`, `test_without_the_field_cross_checked_columns_fall_back_to_unproven` | On the shipped sample only 16 columns are labeled; the docs said every result carries the labels (mi6). The D43 test rewrite builds cross-checked rows on a copy of the sample because the real sample has none; both paths are still tested, nothing weakened. |
| Query schema 1.1.0, 1.0.0 still read | Yes (SYNTHETIC fixture is 1.0.0; regression cases are 1.1.0). | as left | README example still on 1.0.0 and never run (mi13). |
| Q19, mi7, mi8 (e28bae1) | Yes. `template/js/enemy_stat_table.mjs` lines 140-142 at 4baf8c1b read from a fresh partial clone: `hpM = mult / 100`, `atkM = stageAtkMult / 100`, `stageM = stageCrownMult / 100`. 12 attack-interval reference cases counted by a claim. | caveat `reference-partly-circular` | |
| Inputs 04eb5bc and b584f08 (db4f8ad, f9b472f), samples, regression re-recorded | Yes. All 141 files in docs/inputs/bc-dataset/ and the fixture's files match their PROVENANCE.json SHA-256; the fixture equals the inputs sample byte for byte; the four dev zips match their listed SHA-256. 200 regression cases: no `recorded_value` or `recorded_error` changed since 5abfd82; only `schema_version` and `input_source` differ. | regression check | The new inputs publish `enemy_abilities` and `enemies.star_code`; bc-calc's text still said they are not published (DA-MA1). |
| Scans with zip SHA-256 (53f5284) | Yes. en rerun on the 04eb5bc zip and all four on the b584f08 zips: counts identical to the committed ones. | none (mi12) | Scans and CANDIDATES.md still cited 04eb5bc after the inputs moved (mi3). |
| D45 (ship-check `inputs`) | Yes. Only `docs/inputs/bc-dataset/columns.yml` (316 KB) needs it; it is a column registry, not raw game data. The rule exempts any folder named `inputs`, as it already did for `fixtures`, `samples` and `data`. | ship-check | |
| Release 0.1.0 (06d6b3c, then fb48e7f) | Yes at fb48e7f: annotated tag `v0.1.0` (tagger Andrew Morrissey, noreply address) points at fb48e7f, the release commit; CHANGELOG `[0.1.0] - 2026-11-05`; `pyproject.toml` and `bc_calc.__version__` are 0.1.0. 06d6b3c, the first commit titled "Release 0.1.0", stays in history untagged. | n/a | No decision row for the tag; LAUNCH_CHECKLIST said to tag only after bc-dataset publishes (mi7, mi11). |

Every commit in 5abfd82..HEAD has author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`. No new media, raw data or secrets; `.github/` unchanged.

### Step 3: seeded re-derivation

Script: `docs/audit/delta_rederive.py` (does not import bc_calc for the expected values; run with `python3 -I`). Raw sources: BCData's GitHub copy at ce139aac (partial clone), battlecatsinfo at 4baf8c1b, and the bc-dataset dev zips listed in docs/inputs/bc-dataset/PROVENANCE.json.

- Seed **20261105**, at 06d6b3c, 04eb5bc en zip: 15 outputs. 6 regression stat values (X0037, X0043, X0174, X0029, X0119, X0177) by hand from raw BCData: all match, inputs match the raw files, JSON `status` `cross-checked` with `independence_unproven` true, as the rule gives. 5 columns (growth_pct_lv011_020, enemies.trait_relic, unit_form_stats.hp, growth_pct_lv161_170, unit_form_abilities.ability) and all 61: labels and flags match the zip. 3 formulas (cat_hp, treasure_factor, level_total) and all 31: flags match.
- Seed **20261106**, at fb48e7f, b584f08 en zip: 15 outputs. X0014 1200, X0025 8900, X0039 2800, X0068 2400, X0002 20, X0178 31150: hand, recorded and bc-calc agree; status `single-source`, flag false, as the rule gives. 5 columns and all 61: `single-source`, flag false, as in the zip. level_total and attack_interval `single-source`, level_multiplier `cross-checked*`; all 31 match the rule; no `cross-checked` formula rests on one source family.
- Release state: checked as in the table above.

30 of 30 match. Also: every vector case evaluated at fb48e7f is `single-source` with the flag false, as ACCURACY.md says; the 30 CANDIDATES rows rechecked on the b584f08 en zip with `docs/audit/recheck_candidates.py` (same names, levels within caps, same answered or refused outcome).

### Step 4: docs

- `python tools/claims.py --lint-numbers`: README had 12 numbers outside claim markers. Exit code 4 now comes from a claim (01c2176). Left on purpose, as the Stage 3 audit did (mi4 there): the template heading "30 seconds", the example inputs "unit 0" and "level 10" (the command below them is run by `make examples`), `--fruit red=300` as an input example, "Apache License 2.0", and literals inside the Python example (markers cannot go inside code; the example is now run by a test).
- docs/LAUNCH_CHECKLIST.md now matches the repo: audit done, tag local and unpushed, push after bc-dataset publishes. Description 157 characters, as stated.
- User-facing text now cites decision ids instead of who decided (CHANGELOG, LIMITATIONS). Formula pages keep "read through Andrew's browser" as provenance of the wiki reads, which is a source record, not a decision.

### Step 5: decisions and statuses

- D40 to D45 each carry a basis. Missing before this audit: the MA1 design and the local v0.1.0 tag (D44 cites "Andrew's decision of 2026-11-02 to tag the audited state", which had no row). Recorded as D46 and D47; D47's basis is as stated in D44 and the orchestrator's message and could not be confirmed here.
- D44 calls the tagged state "the audited state". At fb48e7f it held unaudited changes; this delta audit now covers them, with the fixes below.
- ACCURACY.md: 7 `cross-checked*` each cite BCU at a pinned commit and a wiki revision with `oldid=`; every `single-source` formula cites a source except `attack_interval_supplied`, whose source is the caller (stated on its page). 0 golden cases, 37 reference, 21 wiki, 200 regression: reproduced from the files.

### Findings

#### Major

**DA-MA1. CLI refusals, README and docs said bc-dataset does not publish enemy abilities or star values.** Fixed in afcb8d9.
Evidence: at fb48e7f, `bc-calc dps --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10 --enemy 0 --interval 37` printed "bc-dataset does not publish enemy abilities". The vendored b584f08 sample has `enemy_abilities.csv` (for example enemy 32, critical 10%) and `enemies.star_code`; docs/inputs/bc-dataset/DATA_DICTIONARY.md documents both; D44 says bc-calc does not read them. The same claim was in the star refusal, the `--plain-enemy` help and note, the query schema descriptions, README (example output and FAQ), CLI.md, DATASET.md, LIMITATIONS.md and Q22, Q23.
Fix: all of those now say bc-calc 0.1.0 does not read them yet (D44); DATASET.md lists every ignored table. Behaviour unchanged. Test: `test_enemy_refusals_do_not_say_bc_dataset_lacks_what_it_publishes` (fails before the fix).

#### Minor

| # | Finding | Evidence and reproduction | Status |
|---|---|---|---|
| mi1 | `burst_damage` and `dps` said "One source: Battle Cats Ultimate"; formulas.json cites only battlecatsinfo for them. | `python -c "from bc_calc import registry; print(registry.get('dps').status_note)"` at fb48e7f; docs/formulas/dps.md. | Fixed 981b52e; `test_single_source_note_names_bcu_only_when_bcu_is_cited`. |
| mi2 | Six trait-factor formulas and `rule_round_half_up` are `single-source` but their wiki notes said "so the asterisk stays". | `grep -l "asterisk stays" docs/formulas/*.md` at fb48e7f: 7 pages. | Fixed 7dcf52e; `test_wiki_notes_do_not_promise_an_asterisk_a_formula_does_not_have`. |
| mi3 | docs/scans/, ACCURACY.md and CANDIDATES.md cited the 04eb5bc dev builds after the inputs moved to b584f08. | `docs/scans/*.json` `release_zip_sha256` against PROVENANCE.json `release_assets_dev_only`. | Fixed ce44101: rerun on all four b584f08 zips, counts unchanged; CANDIDATES rechecked, 30 of 30 unchanged. |
| mi4 | "The audit has not been run" in ACCURACY.md, SELF_CHECK.md and LAUNCH_CHECKLIST.md. | `grep -rn "has not been run\|has not run" docs/`. | Fixed bc21011. |
| mi5 | ACCURACY.md and DATASET.md said bc-dataset's own audit had not finished; both copied commits record `Status: STAGE 3 COMPLETE`. | docs/inputs/bc-dataset/PROVENANCE.json `source_status`. | Fixed bc21011. |
| mi6 | ACCURACY.md said every result from a dataset carries the column labels. From the shipped sample, whose `_columns` table has only its first rows, a stat result labels 16 `units.*` columns and not `unit_form_stats.hp`, the column it uses. | `bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10 --json`, `input_source.column_status`. | Docs fixed bc21011. Open part: the sample's slice comes from bc-dataset's samples; a full release labels all 61. |
| mi7 | LAUNCH_CHECKLIST.md said to tag v0.1.0 only after bc-dataset publishes, but the tag exists; FIRST_RUN_CHECKLIST.md said "after Andrew tags". | `git tag -n`. | Fixed bc21011: tag is local, push after bc-dataset publishes. |
| mi8 | CHANGELOG.md and LIMITATIONS.md named who decided. | `grep -n "Andrew's decision" CHANGELOG.md docs/LIMITATIONS.md`. | Fixed bc21011 (decision ids). |
| mi9 | HUMAN_VERIFICATION.md and GLOSSARY.md said frame_rate rests on two sources; CANDIDATES.md said the formulas are "two sources agree". D43 makes frame_rate and most formulas single-source. | as quoted. | Fixed bc21011. |
| mi10 | DATASET.md listed only `stages` and `stage_spawns` as ignored; b584f08 adds six more tables and `star_code`. | fixture folder listing. | Fixed afcb8d9. |
| mi11 | No decision row for MA1's JSON design or for the local v0.1.0 tag. | docs/DECISIONS.md. | Recorded 5a9682e (D46, D47). Open part: D47's basis needs Andrew's confirmation. |
| mi12 | `readings_scan.py`'s new `release_zip` and `release_zip_sha256` had no test. | `grep -rn release_zip tests/`. | Fixed e6c954e, d77312b; tests/tools/test_readings_scan.py. |
| mi13 | README's Python example used query schema 1.0.0 (read, not current) and nothing ran it. | README "As a library". | Fixed e6c954e, d77312b; `test_readme_library_example_runs_with_the_current_query_version`. |
| mi14 | README exit code 4 outside a claim marker. | `python tools/claims.py --lint-numbers`. | Fixed 01c2176. Open part: the other loose README numbers, kept on purpose (step 4). |

Not findings, noted: the CHANGELOG's 0.1.0 entry has Changed, Removed and Fixed sections about pre-release history (style only); a result's status note names the first formula at its weakest status, so the README stats example explains battlecatsinfo but not the wiki (true, partial).

### Fixes (author and committer `Andrew Morrissey <77601626+ASM-21@users.noreply.github.com>`)

| Commit | Fix | Test |
|---|---|---|
| afcb8d9 | Enemy abilities and star: messages and docs say "not read yet (D44)" | `test_enemy_refusals_do_not_say_bc_dataset_lacks_what_it_publishes` |
| 981b52e | Status note names BCU only when BCU is cited | `test_single_source_note_names_bcu_only_when_bcu_is_cited` |
| 7dcf52e | Seven wiki notes no longer promise an asterisk | `test_wiki_notes_do_not_promise_an_asterisk_a_formula_does_not_have` |
| ce44101 | Scans and CANDIDATES rechecked on b584f08 | scan schema; claims check |
| bc21011 | Stale doc statements | docs only |
| e6c954e, d77312b | Tests for scan zip fields and the README example (d77312b fixes lint in e6c954e) | tests/tools/test_readings_scan.py; `test_readme_library_example_runs_with_the_current_query_version` |
| 5a9682e | D46, D47 | docs only |
| 01c2176 | README exit code in a claim marker | claims check |
| d51e919 | CHANGELOG `[Unreleased]` lists these fixes | docs only |

No number, formula, status or scope changed. No test was weakened. **The v0.1.0 tag stays on fb48e7f and no longer points at the latest commit; retagging is left to the orchestrator.**

### Open items

1. Retag v0.1.0 on the final commit (orchestrator), moving the `[Unreleased]` entries into 0.1.0; push only after bc-dataset publishes a release (MA4, still open).
2. Andrew: confirm D47 (who decided the local tag, and that fb48e7f or its successor is the release).
3. MA5 and the golden cases: an in-game look at any CANDIDATES row; nothing is verified-in-game.
4. The wiki's Level-up page history (HUMAN_VERIFICATION step 10) decides whether the 7 `cross-checked*` formulas become plain `cross-checked`.
5. A later version may read bc-dataset's `enemy_abilities` and `star_code` (D44, Q22, Q23).

---

The Stage 3 audit of 2026-10-30 follows, unchanged.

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
