# Cross-checking with Battle Cats Ultimate

Battle Cats Ultimate (BCU) is a fan-made battle simulator. bc-calc learned most of its formulas by reading BCU's source, so values from a running copy of BCU show whether bc-calc reproduces BCU. Agreement is agreement between two programs, not with the game; the results go to `tests/reference/`, never to `tests/golden/`.

bc-calc's authors have not run BCU (it is a desktop Java program), so the steps below do not name BCU's menus. Write down what you did.

## Steps

1. Get BCU from its project (https://github.com/battlecatsultimate/BCU-java-PC) and note its version.
2. In BCU, set the treasures you want (for example the maximum) and note them.
3. For a unit, form and level, read the health and the attack of each hit that BCU shows.
4. Write one line per value into a copy of `docs/CROSSCHECK_BCU_TEMPLATE.csv`:

   | Column | Meaning |
   |---|---|
   | `unit_id`, `form` | bc-dataset's ids (unit_id 0 is the Cat; form 0 normal, 1 evolved, 2 true, 3 ultra). `bc-calc stats` prints only the unit_id and form, not the name, so check the name in bc-dataset's `names` table or in tests/golden/CANDIDATES.md. |
   | `base_level`, `plus_level` | The level you set in BCU. |
   | `attack_treasure`, `health_treasure` | 0 to 300, as set in BCU. |
   | `stat` | `hp`, `attack_hit_0`, `attack_hit_1` or `attack_hit_2`. |
   | `bcu_value` | The number BCU showed. |
   | `bcu_version`, `observer`, `read_on` | BCU's version, your name or GitHub handle, and the date (YYYY-MM-DD). |

5. Compare, using a bc-dataset release of the region whose data BCU uses:

   ```sh
   python tools/compare_reference.py --dataset bc-dataset-en-14.7.0.zip my-bcu-values.csv
   ```

   Each line says `same`, `DIFFERENT`, or that bc-calc refused (with the reason). Exit code 1 means at least one difference.

6. To keep the results as reference cases, run it again with `--write-cases`. Every answered row becomes a file in `tests/reference/`; a difference becomes a failing test to investigate, not something to delete.

<!-- caveat:bcu-witch-eva-regression -->Do not cross-check Witch Killer or EVA Angel Killer against BCU built from commit cd980f2 (2026-03-31) or later, which includes the version bc-calc cites (8920447e) and BCU's default branch as of 2026-10-28. That commit swapped their damage-taken values and set their attack factor to 0 without a combo (docs/RECON.md section 10, docs/DECISIONS.md D39). bc-calc does not model either ability in v1 anyway; the rows would be refused.

Aim for at least 10 units, mixing rarities, forms, single and multi-hit attacks, and high levels with plus levels. Rows at a rounding boundary (bc-calc refuses with `ReadingsDisagree`) are worth reporting even though they are not saved: they show which reading BCU's build actually uses.

## Example with test data

The repo ships a SYNTHETIC input file (made-up rows, plumbing only, not BCU output) to show the tool's output:

```console example exit=1
$ python tools/compare_reference.py --dataset fixtures/bc-dataset-sample-en tests/tools/fixtures/SYNTHETIC_bcu_values.csv
line 2: unit 0 form 0 hp: BCU 700, bc-calc 700: same
line 3: unit 0 form 0 attack_hit_0: BCU 54, bc-calc 55: DIFFERENT
line 4: unit 0 form 0 hp: bc-calc refused or bad row: base level 21 is above the maximum of 20 for unit 0 form 0; the maximum comes from the unit's max_level (bc-dataset units.max_level, unitbuy.csv) as supplied. What to do: use a base level from 1 to 20; plus levels go in the plus level.
compare_reference: 3 row(s), 1 different
```
