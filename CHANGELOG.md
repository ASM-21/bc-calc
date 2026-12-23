# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Added

- More abilities give a number instead of refusing (D60, extending D33). Zombie
  Killer, Soulstrike, Barrier Breaker, Shield Piercing, curse, weaken, dodge
  and base destroyer on the cat, and immunities, base destroyer, warp, burrow,
  revive, survive, kamikaze, weaken, curse and dodge on the enemy, are ignored
  with a note saying why. Colossus, Behemoth and Sage slayers and Metal Killer
  are ignored against an enemy without their trait and still raise against one
  with it. Attacks Only raises only when the enemy has none of the cat's target
  traits. In the 15.6.1 en data, 1,834 of 2,155 forms now give a hit damage
  against a traitless enemy (up from 1,328), and 606 of 788 enemies give a
  number against a plain cat (up from 446). One regression case
  changed: X0162 (a form with weaken) gives 3960 where it raised.

- Witch Killer and EVA Angel Killer (D58, lifting D38). A cat with one does
  5 times damage to an enemy with the `witch` or `eva` trait and takes 1/10
  (Witch) or 1/5 (EVA Angel) of its damage, after the trait abilities and
  before critical and Metal, on every hit. Values from Battle Cats Ultimate
  before its March 2026 change (D39), the wiki and battlecatsinfo; the four
  new formulas are `cross-checked*`. A killer together with a trait ability
  on a shared trait, a critical hit or a Metal enemy raises `ReadingsDisagree`
  (Q26), because battlecatsinfo applies the killer alone; no current form is
  affected. Of the 55 forms with a killer in the 15.6.1 en data, 26 that
  refused every calculation now give a number. No regression case changed (the
  vendored sample has no killer form).

- bc-calc reads each enemy's star value (`enemies.star_code`) and abilities
  (the `enemy_abilities` table) from the dataset, so a calculation against a
  real enemy no longer needs `--plain-enemy` after a wiki check (D57). Where
  the dataset cannot say (an enemy past the cut of a sample), it raises as
  before. `--plain-enemy` is refused when it contradicts the dataset. Star 2
  to 4 (the Cat God bosses) raise with their own message. Regression cases
  re-recorded: 20 cases against dataset enemies that refused now give a
  number; every case's input source lists the `enemy_abilities` table.

### Changed

- Data: inputs copied from bc-dataset's main after its first published
  releases (en, kr and tw 15.6.1, jp 15.7.2; table schema 1.4.0). The README
  and docs/DATASET.md no longer say bc-dataset has not published. The
  regression cases' input source was re-recorded; no value changed.
- `backswing` is `cross-checked*` again: the wiki's Attack Timings page states
  the rule in words, so D54's premise did not hold for it (D56). `tba_frames`
  stays `single-source`. Status counts: cross-checked* 11, single-source 20.
  No result changes.
- The CLI prints fieryhenry's BCData credit in every `--help` and in
  `--version`, and JSON results and `--print-query` files carry it in
  `input_source.data_credit`; plain text results keep the short `input:` line
  (D55). Query and result schema 1.2.0 (1.0.0 and 1.1.0 queries are still
  read). The regression and attack-cycle wiki cases were re-recorded for the
  new field; no value changed.
- `tba_frames` and `backswing` went back to `single-source` on the premise that
  the wiki implies them, because a wiki page counts as a second source only
  where it states a rule (D54); corrected for `backswing` by D56 (above).
  No result changes; every full calculation was already `single-source`.
- Data: bc-dataset's live-data inputs (f48d1eb): en, kr and tw 15.6.1 and jp
  15.7.2, from BCData on fieryhenry's Forgejo (before: 14.7.0 and jp 15.0.0
  from BCData's GitHub copy). The vendored sample, the regression cases' input
  source, the formula pages, the readings scans, the attack-cycle wiki cases,
  the golden-case candidates and the schema examples follow it (D50). No
  result changed: the 200 regression values, all 34 wiki cases and the 30
  candidates' outcomes are the same.
- Input column labels: 6 of the 61 columns bc-calc reads are now
  `cross-checked*` in bc-dataset (its wiki sample), 55 `single-source`; JSON
  results carry them as `"cross-checked"` with `independence_unproven` true
  (D52).
- The credit BCData's maintainer asked for is in README, NOTICE, the docs and
  files that show or ship data values (D51). NOTICE also lists the newer wiki
  revisions the wiki cases cite.
- Golden candidate C24 uses the data's new name for unit 449 form 1,
  "Jeanne, type ψ" (same stats).
- The Battle Cats Wiki is now a source for plus levels (`level_total`), the
  frame rate (`frame_rate`; Q10 closed) and the attack cycle (`attack_interval`,
  `backswing`, `tba_frames`), all `cross-checked*` under D40 (D48); `tba_frames`
  is `single-source` since D54, and `backswing` is `cross-checked*` (D56).

### Added

- `tools/vendor_sample.py` (`make sample`, `make sample-check`): the vendored
  sample is a checked byte copy of the inputs' sample with its PROVENANCE.json.
- `tools/wiki_cycle_cases.py` (`make wiki-cases-check`): rebuilds the 13
  attack-cycle wiki cases from a bc-dataset release and refuses when a row no
  longer matches the page.
- Q25 and a LIMITATIONS row: unit file cells 117 and 118 (from 15.6.0) are
  unknown and not published, so bc-calc cannot raise for them (D53).
- Thirteen wiki attack-cycle cases (W0022 to W0034): the Attack Timings page's
  two worked examples and eleven cat-page cycles, checked against bc-dataset
  b584f08's rows and again against f48d1eb's (en 15.6.1). Wiki cases, not
  golden cases.

### Fixed

- Delta audit 3 d3-mi5: six formula pages said their example's ability is
  SYNTHETIC because no form in the shipped sample has it; the sample lists
  critical for unit 6 form 2, whose stats are not in it. The pages now say no
  form whose stats are in the sample has the ability.
- Delta audit 3 d3-mi4: the frame rate's wiki source said its quote is in
  Special Abilities' Notes section at the cited revision 515398; the section
  was read at the later revision 519918, and the note now says so.
- Delta audit 3 d3-mi3: nothing tied the two "bc-dataset has not published"
  caveats to the inputs, and the launch checklist had no step for them; a test
  now fails once the inputs come from a published release while they remain,
  and the checklist says what to do then.
- Delta audit 3 d3-mi2: the README's quick start ran commands against the
  shipped sample without saying how to get it after a pip install; it now gives
  the `git clone` first, and README and DATASET link bc-dataset's Releases page.
- Delta audit 3 d3-mi1: the inputs' PROVENANCE.json named where the dev-only
  zips sat on the build machine; it now names them by file name.
- Delta audit 2 d2-mi9: the wiki sources named sections the page reading did
  not record; they now cite the sections read on 2026-11-26 (frame rate in
  Special Abilities, Notes; plus levels in Level-up, Explanation; the attack
  cycle, time between attacks and backswing in Attack Timings' own sections).
- Stage 3 audit mi6: the `critical_hit` page had no worked example; it now
  shows a real row's hit doubled as a critical hit (55 to 110).
- Stage 3 audit mi10: 15 claim producers were unused, so every `make verify`
  printed warnings. ACCURACY now shows the per-region refusal counts they
  produce; one unused producer is removed.
- Delta audit: refusal messages, the `--plain-enemy` note and help, the query
  schema and the docs said bc-dataset does not publish enemy abilities or
  star values. bc-dataset publishes both from its b584f08 build; bc-calc
  0.1.0 does not read them yet (D44), and the messages now say so.
- Delta audit: `burst_damage` and `dps` said their one source is Battle Cats
  Ultimate; they cite only battlecatsinfo.
- Delta audit: seven `single-source` formula pages still said "so the
  asterisk stays".
- Delta audit: readings scans and the golden-case candidates rechecked on the
  b584f08 builds (no count or outcome changed); stale statements in the docs
  (audit not run, bc-dataset audit not finished, column labels from the
  sample, tag state) corrected; tests added for the scan's zip fields and the
  README's Python example.
- Delta audit 2: ACCURACY's short version, HUMAN_VERIFICATION step 10 and the
  `tba_frames` and `backswing` wiki notes still described the wiki sources as
  they were before D48 (or said the wiki states rules it only implies); the
  BCData credit was missing from docs/CLI.md and docs/SELF_CHECK.md; NOTICE
  counted eleven cat pages for ten; the kr and tw data versions were not
  checked by a claim; DATASET.md and LAUNCH_CHECKLIST.md had stale lines. No
  status, number or result changed.

## [0.1.0] - 2026-11-05

### Added

- Shared tools in `tools/`: claims checker, console example runner, schema
  validator, data dictionary generator, canonical JSON writer, polite HTTP
  client, one-issue-per-failure GitHub issue tool, static site offline check,
  social preview renderer, keepalive and ship check.
- Makefile targets `verify`, `claims`, `examples`, `test`, `lint` and
  `ship-check`.
- CI and keepalive workflows with third-party actions pinned to commit SHAs.
- "Report a wrong value" issue form.
- Documentation skeletons, LICENSE, NOTICE, CITATION.cff, CONTRIBUTING.md and
  ROADMAP.md.
- bc-calc package skeleton (`src/bc_calc/`): Result and Step with exact numbers
  and `explain()`, status and basis labels, error classes, formula registry,
  and `query.evaluate()` as the single entry point.
- JSON Schemas for queries, results, golden, reference and regression cases,
  test vectors and the formula registry.
- Test tier loader with schema validation and a test that runs every case.
- "Submit a golden case" issue form.
- Core formulas: level multiplier, cat health and attack with treasures,
  enemy health and attack under stage magnification (only where both
  sources agree), trait multipliers on offense and defense, attack timing
  from a supplied animation length or interval, hit damage with critical
  and Metal rules, burst damage, DPS with an expected value for critical
  hits, and damage taken.
- Formula registry (`src/bc_calc/formulas.json`) with sources and status
  for every formula.
- `ReadingsDisagree`: bc-calc answers only when every sourced reading of
  the arithmetic gives the same number.
- Reference tier: 37 cases from battlecatsinfo (MIT).
- docs/LIMITATIONS.md.
- bc-dataset loader (`bc_calc.dataset`): reads a release zip, an extracted
  release or a folder of table CSVs, checks every table against its
  `_versions` row count and SHA-256, and records where each input came from
  (`input_source` in queries and results).
- Command line `bc-calc` with `stats`, `dps`, `burst`, `explain` and
  `formulas`, `--json`, `--explain`, `--print-query`, documented exit codes
  (docs/CLI.md).
- A vendored real sample of bc-dataset (`fixtures/bc-dataset-sample-en/`).
- Regression tier (200 cases from the real sample), a wiki tier (21 worked
  examples from the Miraheze Level-up page) and `tests/vectors/vectors.json`
  for ports.
- The Battle Cats Wiki as an S3 source for level scaling, treasures, trait
  factors, critical and Metal.
- Readings scans of the four bc-dataset releases (`docs/scans/`).
- Formula pages generated from the registry (docs/FORMULAS.md,
  docs/formulas/), BCU cross-check and golden-case tools, 30 golden-case
  candidates, and the Stage 2 self-check.

### Changed

- Result schema 1.1.0: every JSON result has `independence_unproven`, true
  when `status` is `cross-checked` but the agreeing sources are not shown to be
  independent (the text output's `cross-checked*`). `status` keeps the four
  A3 values. `bc-calc formulas --json` carries the same field. Audit finding
  MA1.
- The seven formulas sourced from Battle Cats Ultimate and the Battle Cats
  Wiki are now `cross-checked*`: nothing shows the wiki worked independently
  of Battle Cats Ultimate (the suite's labeling rule of 2026-10-31, D40; audit finding
  MA3). No formula is plain `cross-checked` now.
- Query schema 1.1.0 (1.0.0 queries are still read): `input_source` has
  `column_independence_unproven`, true for each bc-dataset column labeled
  `cross-checked` on sources not shown to be independent (D41). Regression
  cases were re-recorded for the new query version; no value changed.
- battlecatsinfo is no longer counted as a second source: its main developer
  said its early formulas were mostly taken from Battle Cats Ultimate
  (battlecatsinfo issue 50). The 14 formulas that rested on Battle Cats
  Ultimate plus battlecatsinfo are now `single-source`; the 7 resting on
  Battle Cats Ultimate plus the wiki stay `cross-checked*`. The battlecatsinfo
  reference cases stay as consistency and regression checks (D43).
- bc-dataset inputs refreshed to b584f08 (table schema 1.3.1, every column
  `single-source`); the vendored sample is refreshed. Regression cases
  re-recorded for the new input labels and table hashes; no value changed.
- bc-dataset inputs refreshed to 04eb5bc (table schema 1.2.0): bc-calc reads
  its per-column `independence_unproven` field; the vendored sample is
  refreshed; growth, ability and enemy trait columns now come labeled
  `single-source`. Regression cases re-recorded for the new input labels and
  table hashes; no value changed. Readings scans rerun on the new dev-only
  builds and now record the zip's SHA-256 (scan schema 1.1.0).
- Q19 closed with battlecatsinfo's `enemy_stat_table.mjs` lines 140-142; the
  `attack_interval_supplied` page says the caller is the source; ACCURACY.md
  says the 12 attack-interval reference cases are partly circular (audit
  minor findings mi7, mi8).

- The query contract uses bc-dataset's names: traits (floating, traitless,
  aku, colossus, behemoth), `strong_against`, `growth_pct`, `max_level`.
- Values bc-dataset does not publish (per-hit ability flags, enemy star and
  abilities, attack animation length) are unknown, and calculations that need
  them raise until the caller states them.
- Cat abilities that only protect the cat (immunities, wave block), extra
  money and survive are ignored for damage, with a note.

### Removed

- The template demo.

### Fixed

- Stage 3 audit: two `--help` examples used a level above the unit's
  maximum and exited 2; every `--help` example is now run by a test.
- Stage 3 audit: the output header now prints the fruit treasure whenever an
  enemy is involved. It defaults to 0 while attack and health default to 300,
  and it changes Strong Against damage (x1.5 at 0, x1.8 at 300).
- Stage 3 audit: docs/LIMITATIONS.md and the critical_hit page now list the
  critical-hit refusal: BCU's double arithmetic gives one less than double for
  about 2% of damage values, and bc-calc raises ReadingsDisagree there.
- Stage 3 audit: docs/CROSSCHECK_BCU.md said `bc-calc stats` prints the unit
  name; it prints the unit_id and form only.
- Stage 3 audit: the README now says bc-dataset has not published a release,
  so only the shipped sample works (a new caveat marker), and its attack
  interval and treasure defaults sit in claim markers.
- Stage 3 audit: the README FAQ said bc-calc refuses at every .5 rounding
  boundary. It refuses only where the readings disagree; elsewhere it rounds
  half up (about 3% of answered level-scaled stats in en sit exactly on .5).
