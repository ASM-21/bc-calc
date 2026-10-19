# SPEC: bc-calc

Repo name: `bc-calc`. Alternates if there is a name collision: `bc-math`, `bc-mechanics`.
Repo description (apply later): "Open, tested Battle Cats stat, damage and DPS calculator library and CLI. Every step explained, every formula sourced and labeled by how well it is verified."
Extra topics: `calculator`, `dps`, `damage-calculator`, `python-library`, `game-mechanics`.

Read the sections "Stage 1 stop conditions" and "Inputs from sibling repos" at the end of this file before starting Stage 1. This file is saved as docs/SPEC.md in the repo.

## 1. What this is and who it is for

A small Python library plus CLI that computes Battle Cats stats, damage and DPS, returns a step-by-step explanation with every result, and documents each formula with its sources and verification status. Audiences: authors of calculator sites and spreadsheets, theorycrafters, wiki editors, and the bc-counters tool in this suite. It is also readable documentation of how the mechanics work.

## 2. Why it is worth building (October 2026 research; confirm in Stage 1)

- Existing accurate calculators are closed (battlecatsstats.com markets itself as the most accurate; closed formulas). Search-optimized calculator sites publish simplified or unverified formulas. The wiki has a Cat Stats Tool. Battle Cats Ultimate contains the mechanics inside a Java simulator. Each site re-derives the math.
- There is no small open library with documented formulas, explainable output, and a test corpus that separates in-game truth from regression.

## 3. Upstream facts to verify in Stage 1

- Read Battle Cats Ultimate source (github.com/battlecatsultimate: BCU_java_util_common and BCU-java-PC) to understand how stats, levels, treasures, trait multipliers, abilities and attack timing are computed. License unverified: do NOT copy code. Learn the math and write your own implementation. Cite file paths and a pinned commit for every formula. Do not use decompilations of the game binary as a source (CLAUDE.md section 3); if a formula can only be sourced there, mark it UNKNOWN.
- Read the Miraheze wiki pages on the relevant mechanics (cat stats, treasures, abilities and traits, damage) and record exact page revision URLs.
- Determine from sources, not memory: the game's frame rate and how attack cycles, foreswing, backswing and cooldown are counted; the rounding and integer-truncation rules at every step (the game likely uses integer math, so ordinary float rounding may be wrong; find out); how level and plus-level scale base stats; what each treasure does; how trait-based multipliers apply on offense and defense; how stage magnification applies to enemy stats; how multiple abilities combine; which abilities are probabilistic.
- Record everything in docs/RECON.md and everything unresolved in docs/OPEN_QUESTIONS.md. A mechanic you cannot source is not implemented.

## 4. v1 scope

Implement a mechanic only if you can reach at least `single-source`, and mark it `cross-checked` only with two independent sources. Candidate v1 features, in priority order:
1. Cat stats at a given level and plus-level, with treasure effects.
2. Enemy stats with stage magnification.
3. Trait-based offense and defense multipliers.
4. Attack timing in frames and per-hit damage for multi-hit attacks.
5. Single-target sustained DPS and per-attack burst damage against a given enemy.
6. A small set of the most common abilities that pass the source bar (you decide which; record why).
7. Talents (only if sourced; otherwise v1.1).
Not v1: combos, orbs, full battle simulation, waves and surges, barriers and shields, anything you cannot source. List what is not modeled in docs/LIMITATIONS.md with the reason.

## 5. API design (clarity first)

- Plain typed dataclasses: `CatForm`, `Enemy`, `Treasures`, `Levels`, `Matchup`. Validate inputs with messages a player understands ("level 120 is above the maximum of N for this unit; the maximum comes from <source>").
- Units in names: `_frames`, `_sec`, `_pct`. Provide a `Frames` helper; never mix frames and seconds silently.
- Every calculation returns a `Result` with `value`, `basis`, `status`, and `steps`: an ordered list of `{label, formula_id, inputs, output, note}`. Print-friendly via `result.explain()`. A reader can verify the answer by hand from the steps.
- Probabilistic abilities: report `guaranteed` and `expected` separately, with `basis: modeled` on expected values and the probability shown.
- Raise `UnsupportedMechanic` for anything not modeled instead of silently ignoring it. Never return a plausible number for something unsupported.
- Rounding: implement the game's integer rules exactly as sourced; one function per rule; tests per rule.
- Input data: a loader for bc-dataset tables (CSV or Parquet, per its schema) plus plain-dict constructors so the library works without any dataset. Ship tiny `SYNTHETIC_` fixtures for plumbing tests (A5).

## 6. CLI

`bc-calc stats`, `bc-calc dps`, `bc-calc burst`, `bc-calc explain`, `bc-calc formulas` (lists formulas with status). Input by unit id, form, level and plus-level against a dataset path, or by JSON file. Pretty table by default, `--json` for machines, `--explain` to show steps. `--help` has two copy-paste examples per command. Errors follow CLAUDE.md section 5.

## 7. Formula docs (the main documentation)

One page per formula under `docs/formulas/`, generated or checked so none is missing: formula id, plain-language statement, the equation, inputs with units, rounding rule, a worked example with real numbers (from `make claims`, not typed by hand), sources (S1 to S4 with links and commit), status (A3), known limits, and the tests that cover it. A top-level `docs/FORMULAS.md` indexes them with a status column.

## 8. Test corpus (separate truth from regression)

Three tiers in `tests/`, and docs/ACCURACY.md reports counts per tier per formula:
- `golden/`: human-observed in-game values (S4). Each case is a YAML file: unit, form, level, plus-level, treasure settings, enemy and magnification if relevant, the value the game shows, game version, region, observer, evidence (screenshot filename or exact steps). You cannot create these. Ship the loader, the schema, the issue form "Submit a golden case", and `tests/golden/CANDIDATES.md`: 30 well-chosen cases a human should observe (varied rarity, form, trait matchup, multi-hit, level extremes), each with exact steps to read the value in game, and with the result field blank.
- `reference/`: outputs from an independent implementation (for example Battle Cats Ultimate run by a human on the same inputs), stored with tool version and date. Provide `docs/CROSSCHECK_BCU.md`: exact steps to produce reference values and a script to compare them with bc-calc.
- `regression/`: the library's own earlier outputs, labeled as regression only. They detect drift. They prove nothing about the game and must be described that way everywhere.
Add property tests: stats are non-decreasing in level, results are never negative, unit conversions round-trip, formulas are monotone where the sources say so.

## 9. Docs to write

README (the order in CLAUDE.md section 5, first example is a three-line `bc-calc dps` call with output from `make claims`), docs/FORMULAS.md and formula pages, docs/LIMITATIONS.md, docs/CONTRIBUTING_GOLDEN.md (how to submit a golden case), docs/CROSSCHECK_BCU.md, docs/GLOSSARY.md (terms defined by linking to wiki pages, not from memory), docs/PORTING.md (how another language can port the library by passing `tests/vectors/*.json`, a language-neutral export of the test vectors with their tier labels).

## 10. Accuracy plan specific to this tool

Adversarial audit items below are run in Stage 3 by a fresh session. Stage 2 runs only the 5-record self-check from CLAUDE.md section 9.

- Every formula has a status; the README shows the status table.
- Human verification items: fill `CANDIDATES.md`; run the BCU crosscheck on at least 10 units; confirm each rounding rule with an in-game observation.
- Adversarial audit: for 20 random unit and enemy pairs, recompute by hand from the formula pages and compare; test the library at level and parameter extremes; change each rounding rule to the alternative reading and show which golden or reference cases would catch it (if none would, say so, because that rule is untested).

## 11. Repo layout

`src/bc_calc/` (model, formulas, rounding, loaders, cli), `docs/formulas/`, `schemas/`, `fixtures/`, `tests/{golden,reference,regression,vectors,unit}/`, `.github/workflows/{ci.yml}`. No scheduled workflow needed.

## 12. Acceptance criteria

1. `make verify` passes from a fresh clone.
2. Every implemented formula has a formula page, sources, a status and tests; every unsupported mechanic raises `UnsupportedMechanic` and is listed in LIMITATIONS.md.
3. `Result.steps` reproduces each answer by hand for the documented examples.
4. The three test tiers exist, are labeled honestly, and ACCURACY.md reports their counts (golden may be zero; say so plainly).
5. CANDIDATES.md and CROSSCHECK_BCU.md are actionable by a non-developer player.
6. Every README number comes from `make claims`.

Stretch (after all of the above): JavaScript port validated by `tests/vectors/` in CI (only if it can be kept in lockstep; otherwise document porting and stop), talents, combos.

## Stage 1 stop conditions

NO-GO if any of these holds after you have actually tried:
- The formulas for level scaling, attack timing in frames, and damage cannot be sourced from the Battle Cats Ultimate source plus at least one independent source (wiki or data file). A calculator built on one reading of one source is the problem this tool exists to fix.
- Real stat data (from bc-dataset output in docs/inputs/, or BCData) is unavailable, so nothing can be computed on real units.

GO WITH CHANGES if:
- Only some mechanics can be sourced: implement those, raise `UnsupportedMechanic` for the rest, and list them in LIMITATIONS.md.

Also report: the rounding and integer-truncation rules you found, with sources, and any place where BCU and the wiki disagree.

## Inputs from sibling repos

Copy from the finished bc-dataset into `docs/inputs/bc-dataset/`: docs/ID_SCHEME.md, registry/columns.yml, docs/DATA_DICTIONARY.md, samples/, LATEST.json. Prefer real release tables over fixtures. Where the dataset's real names differ from the contract guesses in CLAUDE.md or this spec, the dataset wins; list each difference in docs/DECISIONS.md.
