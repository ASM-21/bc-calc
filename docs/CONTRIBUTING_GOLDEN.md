# Submitting a golden case

A golden case is a value you saw in the game, written down with enough detail that anyone can recompute it. It is the only evidence that can make one of bc-calc's formulas `verified-in-game`. There are none yet, so every one helps.

Never send transfer codes, confirmation codes or anything about your account. A screenshot of a unit's stats is enough.

## What to send

Open the "Submit a golden case" issue form and fill in:

1. Game version and region (en, jp, kr or tw).
2. The unit and form, by its name in your game. If you know bc-dataset's `unit_id`, add it.
3. The level, as base level and plus level (for example 50+10).
4. Your treasure bonuses for cat health and cat attack, as the game shows them.
5. The value you read (health, or the attack of a hit) and where in the game you read it.
6. Evidence: a screenshot, or exact steps someone else can repeat.

Good choices are listed in tests/golden/CANDIDATES.md. The rows marked "rounding boundary" are the most useful.

## What a maintainer does with it

1. Checks the evidence. If it is not enough to decide, asks in the issue. Nothing is recorded on a guess.
2. Writes the case with `tools/new_golden.py`, which builds the inputs from bc-dataset for the same region:

   ```sh
   python tools/new_golden.py --dataset bc-dataset-en-14.7.0.zip --unit 0 --form 0 \
       --level 10 --attack-treasure 300 --health-treasure 300 --stat hp --value 700 \
       --where "unit stats screen, Health" --game-version 15.6.0 --region en \
       --observer their-github-name --observed-on 2026-11-01 \
       --evidence "screenshot in issue" --issue-url https://github.com/ASM-21/bc-calc/issues/1
   ```

   The values in that command are an illustration of the format, not an observation.
3. Runs `make verify`. If bc-calc gives the same value, the case passes. If it gives a different value, or refuses (`ReadingsDisagree`), the failing case is the start of a fix: the case lands first, then the change that makes it pass, in the same pull request.
4. Updates the formula's status in `src/bc_calc/formulas.json` (an S4 source pointing at the case file) once the case passes, runs `make formula-docs` and `make claims`, and adds a CHANGELOG line.

If the game version is newer than bc-dataset's data, the unit's base stats may have changed since; the maintainer checks that before reading anything into a difference.

## Format

Cases are YAML files in `tests/golden/`, named `G0001.yml` and up, following `schemas/golden_case.schema.json` (fields in docs/DATA_DICTIONARY.md). Every case is validated when the tests run, and a bad file fails the run.
