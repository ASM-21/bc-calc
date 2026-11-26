Status: STAGE 3 COMPLETE

# Progress

## Stage 3 (audit), 2026-10-30

- Independent audit by a fresh session: docs/AUDIT.md. Verdict: ship after the listed fixes. Blockers 0, major 5, minor 11.
- 20 of 20 seeded outputs (seed 20261030) and 5,000 random stat calculations re-derived from raw BCData match; `make verify` and `make ship-check` pass from a fresh clone before and after the audit fixes.
- Fixed with tests: 92b2bc8, d0b605c, 4cca90a, b4cc5ad, 03af806, e8bdcd8, d72a28c.
- Open, for Andrew: MA1 (JSON `status` drops the `cross-checked*` flag; must fix before release), MA3 (D36: is the wiki independent of BCU), MA4 (publish bc-dataset), MA5 (an in-game look at an answered .5 point). Browser and in-game tasks are listed in docs/AUDIT.md, "Needs a browser or a human".
- Post-audit, 2026-10-31 (docs/AUDIT.md, "Post-audit changes"): MA1 fixed (JSON `independence_unproven`); MA3 settled by Andrew's decision (D40): all 21 cross-checked formulas show `cross-checked*`; bc-dataset columns flagged the same way (D41); Q19 closed; mi7 and mi8 done. Still open: MA4 (publish bc-dataset), MA5 (an in-game look at an answered .5 point), the wiki page history (HUMAN_VERIFICATION step 10).
- 2026-11-01: new bc-dataset inputs (04eb5bc, table schema 1.2.0) taken in: per-column independence flag read, sample refreshed, scans and CANDIDATES rechecked with zip hashes (D42; docs/AUDIT.md, "New bc-dataset inputs").
- 2026-11-05: battlecatsinfo confirmed its formulas mostly came from BCU (issue 50): 14 formulas to single-source, 7 stay cross-checked* (D43); bc-dataset b584f08 inputs taken in; v0.1.0 re-tagged locally on the release commit (not published).
- 2026-11-06: delta audit of everything after 5abfd82 (docs/AUDIT.md, "Delta audit: post-audit changes"). Verdict: ship after the listed fixes, all committed. Blockers 0, major 1, minor 14. 30 of 30 seeded outputs (seeds 20261105, 20261106) match. The v0.1.0 tag stays on fb48e7f and no longer points at the latest commit; retagging is for the orchestrator. Open: push only after bc-dataset publishes (MA4), MA5, D47 confirmation, wiki page history (HUMAN_VERIFICATION step 10).
- 2026-11-11: wiki checks recorded (D48): level_total, frame_rate, attack_interval, backswing and tba_frames now cross-checked* (BCU plus the wiki); Q10 closed; Q17 checked and still open; 13 wiki attack-cycle cases. D49 answers D47 (the v0.1.0 tag moves to the final verified commit at launch; it stays on fb48e7f until then).
- 2026-11-19: live data taken in (bc-dataset f48d1eb inputs: en, kr and tw 15.6.1, jp 15.7.2, from BCData on Forgejo; D50 to D53). Rerun on it: vendored sample (new `tools/vendor_sample.py`), 200 regression cases (no value changed), formula pages, readings scans of all four regions (en forms 2,062 -> 2,155, readings disagree 7,924 -> 8,226, share 0.88% unchanged), the 13 attack-cycle wiki cases (new `tools/wiki_cycle_cases.py`; all agree), the 30 golden candidates (same outcomes; C24 renamed with the data). 6 of the 61 input columns are now `cross-checked*` in bc-dataset, 55 `single-source`; JSON shows them as `"cross-checked"` with true. No ability is new in 15.x; unit file cells 117 and 118 are unknown (Q25). BCData credit added wherever data is shown or shipped (D51). Commits 4fbfc9a, 2bd708f, 20388eb and the one recording this; all listed in docs/AUDIT.md, "Post-audit changes after the delta audit" (not audited). The local v0.1.0 tag stays on fb48e7f (D49).
- 2026-11-25: delta audit 2 of 9052678..30d451b (docs/AUDIT.md, "Delta audit 2: 9052678..HEAD (live data)"). Verdict: ship after the listed fixes, all committed (c9019ed, 2036fca, 6745f9a, c8df3be, a9ebc5b). Blockers 0, major 0, minor 9. 28 of 28 re-derived records match (seed 20261125); scans, wiki cases, candidates and regression unchanged on the live data. No status, number or result changed. Open: d2-mi3 (Andrew: do the implied rules for `tba_frames` and `backswing` count as a second source, D48), d2-mi9 (section names of the 2026-11-11 wiki quotes), D51 (CLI credit), MA4, MA5.
- 2026-11-25, after delta audit 2 (Andrew's decisions on its open items): D54 makes `tba_frames` and `backswing` `single-source` again (status table cross-checked* 10, single-source 21; no result changes); D55 puts the full BCData credit in every `--help`, in `--version` and in JSON (`input_source.data_credit`; query and result schema 1.2.0; regression and wiki cases re-recorded, no value changed). Also fixed: the `critical_hit` page's missing worked example (Stage 3 mi6) and the 15 unused claim producers (mi10). Commits 21e9692, f8a3c22, 24e3257 and the one recording this, listed in docs/AUDIT.md, "Post-audit changes after delta audit 2" (not audited). d2-mi9 stays open for the wiki.
- 2026-11-26: D56 from the orchestrator's wiki reading (captures/2026-11-26-wiki-checks.md section 3): d2-mi9 closed (the five 2026-11-11 wiki sources cite the sections that hold their quotes); `backswing` is `cross-checked*` again because Attack Timings states its rule in words, `tba_frames` stays `single-source` (status table cross-checked* 11, single-source 20; no result changes). Not audited (docs/AUDIT.md, "Post-audit changes after delta audit 2").
- 2026-11-26: delta audit 3 of a5286c5..a855ce9 before going public (docs/AUDIT.md, "Delta audit 3: a5286c5..HEAD, before going public"). Verdict: push public when bc-dataset's first release is out. Blockers 0, major 0, minor 5, all fixed with tests (45479ec, 2177d14, e1c7afa, e9ee119, e695bfb): build-machine paths in the inputs' PROVENANCE.json, the README quick start's missing clone step, the not-published caveats now tied to the inputs, the frame-rate section note, the SYNTHETIC example wording. D54 to D56 and D55's credit check out; counts cross-checked* 11, single-source 20; no number or status changed. Open: the old build paths in git history (Andrew, before the first push), the launch steps in docs/LAUNCH_CHECKLIST.md.
- The Stage 2 notes below are kept as written. Its acceptance items 2, 5 and 6 were partly met when audited (docs/AUDIT.md step 2).

## Stage 2 record

- Stage: 2 (build), complete on 2026-10-29. M1 to M4 done. `make verify` and `make ship-check` pass from a fresh clone (commit d4168cd and later).
- Verdict carried from Stage 1: GO WITH CHANGES (D10), rechecked after the bc-dataset inputs (docs/RECON.md section 8, D27) and after the wiki pass (section 9, D36 to D38).
- 2026-10-30 docs top-up: BCU's Witch and EVA Angel Killer values are a regression from BCU commit cd980f2; recorded in Q6, Q7, D39, RECON section 10 and CROSSCHECK_BCU. No v1 formula changed. Witch and EVA Killer stay out of v1.
- Next: Stage 3, an independent audit by a fresh session. It has not been run.

## Done

- M1 contracts (f1298ae), M2 core (feefae6, a505a30, 727c656).
- Top-up recon after the bc-dataset inputs (65faa14): differences I1 to I14 and D27 to D35 in docs/DECISIONS.md, Q21 to Q24 in docs/OPEN_QUESTIONS.md.
- M3 delivery (ba1a3f2, 21bbe87, b54129a): query contract in bc-dataset's names; bc-dataset loader with hash checks; CLI `stats`, `dps`, `burst`, `explain`, `formulas`; vendored real sample; regression tier (200 cases); test vectors; readings scans of all four dev releases (docs/scans/).
- Wiki pass (ef16f7a): Miraheze S3 sources; 7 formulas now cross-checked without the asterisk; wiki tier (21 worked examples, all agree); Q6 updated (wiki agrees with battlecatsinfo).
- M4 docs and handoff (903af96 to d4168cd): README, ACCURACY, FORMULAS and 31 formula pages (generated), LIMITATIONS, CLI, DATASET, GLOSSARY, PORTING, CONTRIBUTING_GOLDEN, CROSSCHECK_BCU with `tools/compare_reference.py`, `tools/new_golden.py`, tests/golden/CANDIDATES.md (30), HUMAN_VERIFICATION, FIRST_RUN and LAUNCH checklists, MAINTAINING, SELF_CHECK (5 of 5 match).

## Spec acceptance criteria

1. `make verify` from a fresh clone: met.
2. Every formula has a page, sources, status and tests; every unsupported mechanic raises and is in LIMITATIONS.md: met.
3. `Result.steps` reproduce the documented examples by hand: met (formula pages, docs/SELF_CHECK.md).
4. Test tiers exist, honestly labeled, counted in ACCURACY.md (golden is 0, said plainly): met, with a fourth wiki tier.
5. CANDIDATES.md and CROSSCHECK_BCU.md actionable by a player: met for CANDIDATES; CROSSCHECK needs someone who can run BCU and a Python script, and does not name BCU's menus (its authors could not run BCU).
6. README numbers from `make claims` or `make examples`: met.
Stretch items (JavaScript port, talents, combos): not started.

## Final report (CLAUDE.md section 10)

1. Built: a Python library and CLI that computes cat stats, enemy stats, hit and burst damage, DPS and damage taken, each with steps, sources and status. One command from a clone: `bc-calc stats --dataset fixtures/bc-dataset-sample-en --unit 0 --form 0 --level 10`.
2. Formula statuses: verified-in-game 0, cross-checked 7, cross-checked* 14, single-source 10, unverified 0.
3. Not verified: nothing against the game; damage order and attack timing rest on BCU alone; attack animation length, per-hit ability flags, enemy abilities and star values are unpublished, so bc-calc raises until the caller states them; enemy magnification rounding and partial fruit stay open; data is about a year old.
4. Top human tasks: rounding-boundary golden cases (C01 to C06); any other golden case; BCU cross-check on 10 units; wiki read on plus levels; ask battlecatsinfo about independence.
5. Decisions for Andrew: accept the wiki as the independent source (D36); the nyanko decompilation question for bc-dataset (Q24); tag v0.1.0 after bc-dataset publishes.
6. Name collision: none found; the GitHub search was partial.
7. The Stage 3 audit has not been run.

## Blockers

- bc-dataset has published no release; bc-calc's full-data scans used dev-only zips (never committed). bc-dataset's delta audit of its live-data changes ran on 2026-11-25 (its audit 4) and changed none of the files in docs/inputs/bc-dataset/.
- battlecats.miraheze.org, codeberg.org and git.battlecatsmodding.org are blocked from this sandbox; wiki reads come through Andrew's browser.
- Everything up to the delta audit 3 record is audited (docs/AUDIT.md, "Delta audit 3: a5286c5..HEAD, before going public"); anything committed after it is not.
- Before the first push: Andrew decides whether to keep or rewrite the git history that holds old build-machine paths (docs/AUDIT.md d3-mi1; docs/LAUNCH_CHECKLIST.md).

## Resume prompt

"Read CLAUDE.md completely, then docs/SPEC.md, docs/PROGRESS.md, docs/AUDIT.md and docs/LAUNCH_CHECKLIST.md. Stage 3 is complete; delta audit 3 is the last audit. If commits were added after its record, run a delta audit of them as a fresh session and record it at the top of docs/AUDIT.md. When bc-dataset has published, follow docs/LAUNCH_CHECKLIST.md: new inputs from the release, rewrite the two not-published caveats (test_not_published_caveats_follow_the_inputs), fold CHANGELOG into 0.1.0, then make verify and make ship-check from a fresh clone. Do not push or retag; the local v0.1.0 tag stays on fb48e7f until launch (D49)."
