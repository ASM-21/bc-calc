Status: STAGE 2 IN PROGRESS

# Progress

- Stage: 2 (build). Andrew's decisions on the Stage 1 report arrived 2026-10-21 (docs/DECISIONS.md D10). Verdict: GO WITH CHANGES.
- 2026-10-22: M1 and M2 done. 2026-10-23: Andrew said to finish Stage 2 (M3 and M4).
- 2026-10-23: top-up recon after the bc-dataset inputs done (commit 65faa14): verdict still GO WITH CHANGES (docs/RECON.md section 8, DECISIONS D27 to D35, I1 to I14).
- M3 done (commits ba1a3f2, 21bbe87, b54129a): contract uses bc-dataset names; bc-dataset loader (zip, folder, sample) with hash checks; CLI stats, dps, burst, explain, formulas; vendored real sample fixtures/bc-dataset-sample-en/; regression tier (200 cases); tests/vectors/vectors.json; readings scans of all four dev releases in docs/scans/. make verify passes.
- Next: M4 docs and handoff.

## Done

- M1 contracts (commit f1298ae):
  - Installable package `src/bc_calc/` with no runtime dependencies (D11).
  - Schemas: query, result, golden case, reference case, regression case, test vectors, formula registry; docs/DATA_DICTIONARY.md generated.
  - `bc_calc.query.evaluate()` as the single entry point (D12); Result and Step with exact numbers and `explain()`.
  - Test tier loader with schema validation (`tests/corpus.py`) and a test that runs every case (`tests/test_corpus.py`).
  - Claims for formula status counts and tier counts in docs/ACCURACY.md; "Submit a golden case" issue form; template demo removed.
- M2 core (commits feefae6, a505a30 and the M2 docs commit):
  - Formula registry `src/bc_calc/formulas.json`: every formula with sources (file and lines at pinned commits), status, limits, open questions and what a wiki read could confirm. Counts are claims in docs/ACCURACY.md.
  - Modules: rounding (one function per rule, plus 32-bit and 64-bit readings), model (CatForm, Enemy, Levels, Treasures, Magnification, Matchup with player-readable validation), stats, enemy, traits, timing, frames, damage.
  - Readings policy (D18): every integer step must agree under exact, BCU 32-bit and battlecatsinfo 64-bit arithmetic, else ReadingsDisagree. This also implements Andrew's decision 4 (enemy magnification) and catches Q8, Q17 and Q18.
  - Andrew's decision 3: attack interval from a caller-supplied animation length or interval, otherwise UnsupportedMechanic.
  - Reference tier: 37 battlecatsinfo cases, all passing (D24). MIT notice in NOTICE.
  - Unit tests per rule and formula, property tests, and a registry test that every formula id in the code is registered and used.
  - docs/LIMITATIONS.md (D25), OPEN_QUESTIONS Q17 to Q20 and Stage 2 findings on Q8 and Q9, DECISIONS D18 to D26, CHANGELOG.
  - `make verify` passes.

## Findings worth Andrew's attention

- About one level-scaled stat in a hundred (scratch scan of real base stats) sits on a .5 boundary where BCU's 32-bit arithmetic gives one less than exact and 64-bit arithmetic. bc-calc raises there (Q9). These are the best golden-case candidates.
- BCU's 32-bit Strong Against and Resistant defense factors at full fruit are just under 0.4 and 0.2, so for every enemy hit divisible by 5 BCU's damage taken is one less than exact arithmetic. bc-calc raises there (Q9).
- battlecatsinfo applies only one of Strong, Massive and Insane Damage; BCU applies each in turn (Q18).

## Next: M3 delivery

1. Copy bc-dataset's published outputs into docs/inputs/bc-dataset/ (ID_SCHEME.md, registry/columns.yml, DATA_DICTIONARY.md, samples/, LATEST.json) and run the recheck list in docs/STAGE1_REPORT.md.
2. Loader for bc-dataset tables, mapping its field, trait and ability names to the query shape (D13); log every difference in DECISIONS.md.
3. CLI: `bc-calc stats`, `dps`, `burst`, `explain`, `formulas`, with `--json`, `--explain`, `--help` with two examples each, and documented exit codes.
4. Regression tier tooling and `tests/vectors/` export (D26).
5. Rescan the readings policy on real bc-dataset rows and turn the counts into claims.

## Waiting for

- bc-dataset's published schema and outputs (loader, ID names, attack animation length per form if it can be sourced, Q3, Q20).
- The Miraheze wiki pass (Andrew's decision 1, postponed; the orchestrator runs it). Each formula's `wiki_check` in formulas.json and the last column of docs/OPEN_QUESTIONS.md say what it could confirm, upgrade or contradict.

## Blockers

- battlecats.miraheze.org, codeberg.org and git.battlecatsmodding.org are blocked in this sandbox.
- CI's ship-check step fails on skeleton markers until M4 (D17). Nothing is pushed before then.

## Resume prompt

"Read CLAUDE.md completely, then docs/SPEC.md, docs/RECON.md, docs/STAGE1_REPORT.md, docs/DECISIONS.md and docs/PROGRESS.md. bc-dataset's outputs are now in docs/inputs/bc-dataset/ <and the wiki pass results are in ...>. Run Stage 2 milestone M3 (then M4 if Andrew says so), starting where docs/PROGRESS.md says."
