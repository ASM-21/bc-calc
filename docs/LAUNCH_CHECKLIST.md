# Launch checklist

What Andrew does by hand when the repo is ready to go public (CLAUDE.md section 6). Draft only: nothing here is posted by an AI session.

## Before anything

- The Stage 3 audit has run and its fixes are in: done on 2026-10-30, with a delta audit of the later changes (docs/AUDIT.md, "Delta audit: post-audit changes"). The changes after 9052678 (the 2026-11-11 wiki checks and the move to the live data) had a second delta audit on 2026-11-25 (docs/AUDIT.md, "Delta audit 2: 9052678..HEAD (live data)"); its fixes are committed. The changes after a5286c5 (D54 to D56, the BCData credit in CLI output, query and result schema 1.2.0) had a third delta audit on 2026-11-26 (docs/AUDIT.md, "Delta audit 3: a5286c5..HEAD, before going public"); its fixes are committed. Anything committed after that audit's record is not audited.
- Git history: 64 of the 73 commits up to a855ce9 (from f21f495, the first bc-dataset inputs, on; fb48e7f, which v0.1.0 points at now, among them) hold docs/inputs/bc-dataset/PROVENANCE.json versions that name where the dev-only zips sat on the build machine (sandbox paths; the older ones include a session folder id). No secret or personal data, but pushing publishes them. Decide before the first push: accept them, or rewrite the history (every commit id cited in docs/ then changes). Delta audit 3, d3-mi1.
- When bc-dataset has published its first release: ask the orchestrator to copy docs/inputs/bc-dataset/ again from the published release (PROVENANCE.json `published` true and its tag, LATEST.json asset URLs), run `make sample`, then rewrite the two caveats that say there is no release (README.md `readme-no-dataset-release`, docs/DATASET.md `dataset-not-yet-published`) to point at the release, and drop both IDs from caveats.txt. `test_not_published_caveats_follow_the_inputs` fails until both are done. Then `make verify`.
- Name check by hand: search GitHub for "bc-calc", "bc-math" and "bc-mechanics" with "battle cats". The Stage 1 search was partial (docs/STAGE1_REPORT.md).

## Repo settings

- Description (157 characters): "Open, tested Battle Cats stat, damage and DPS calculator library and CLI. Every step explained, every formula sourced and labeled by how well it is verified."
- Topics: battle-cats, the-battle-cats, nyanko-daisensou, ponos, calculator, dps, damage-calculator, python-library, game-mechanics.
- Upload `.github/social-preview.png` as the social preview.
- Labels used by the issue forms: `wrong-value` and `golden-case` (an issue form does not create missing labels).
- v0.1.0 exists as a local annotated tag and has not been pushed. Push it only after bc-dataset has published a release, so the README's install line and data link both work, and first check that it points at the release commit you mean to publish (`git rev-parse v0.1.0^{commit}` against `git log -1`). Andrew decided on 2026-11-09 (D49) that at launch the tag moves to the final verified commit: first fold every entry under [Unreleased] in CHANGELOG.md into the 0.1.0 entry and set its date, commit, run `make verify` and `make ship-check` from a fresh clone, then `git tag -f -a v0.1.0 -m "bc-calc 0.1.0"` on that commit. Since D59 (2026-12-14) all of this runs on a branch `release/0.1` cut from 8a1e127, not on main: main carries D57, D58 and D60 for a later v0.2.0. bc-counters' copy of bc-calc is then rebuilt from that commit.

## Before announcing

Coordinate first with:

- the battlecatsinfo maintainers (github.com/battlecatsinfo/battlecatsinfo.github.io): bc-calc uses a small sample of their numbers as consistency cases under their MIT licence; their main developer answered the independence question on issue 50 (Q2, D43), so a thank-you there is due;
- the Battle Cats Ultimate maintainers (github.com/battlecatsultimate): bc-calc learned its formulas from their code (read only, no licence found, nothing copied) and cites it file by file;
- the Battle Cats Wiki editors on Miraheze: bc-calc cites revisions of its Level-up, Special Abilities, Treasure and Attack Timings pages as formula sources, uses ten cat pages for wiki test cases (all listed in NOTICE), and asks players to submit in-game values;
- fieryhenry, whose BCData is bc-dataset's raw source. He agreed on 2026-11-09 to automated fetches and to published releases that carry his credit (bc-dataset D-57). README.md and NOTICE carry it, every `--help` and `--version` prints it and JSON output carries it (D55), and so must any post that shows numbers from the data: "game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)".

## Where to announce

r/battlecats; the Miraheze wiki's community pages; Battle Cats Discord servers whose rules allow tool posts.

## Draft announcement

> bc-calc is a free, open Battle Cats calculator for cat stats, damage and DPS, as a Python library and command line. Every answer shows its steps, and every formula lists its sources (Battle Cats Ultimate, battlecatsinfo, the Miraheze wiki) and how well it is verified. Where sources disagree, it refuses instead of guessing. Nothing has been checked against the game yet, so we need players: tests/golden/CANDIDATES.md lists 30 stats worth a screenshot. It never asks for account data. Data: en 15.6.1 and jp 15.7.2 through bc-dataset; game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry). Unofficial fan project, not affiliated with PONOS. https://github.com/ASM-21/bc-calc
