# Stage 2 self-check (5 records)

<!-- caveat:self-check-is-not-the-audit -->This is the builder's own 5-record self-check (CLAUDE.md section 9 and A12). It is not the independent audit. The Stage 3 audit, by a fresh session that did not build the repo, re-derives at least 20 records and tries to break every claim; it ran on 2026-10-30 (docs/AUDIT.md).

Done 2026-10-29. Records were picked by a script with a fixed random seed (20261029) from bc-dataset en 14.7.0 (the dev-only dry-run release of bc-dataset 17e5326): three cat stat records at random levels and treasures, one burst damage record for a random Strong Against form, and one enemy health record at a random magnification. Each was then redone by hand from the raw BCData files at ce139aac2d644ecca895e90fc1151f8f1729ae74 (`14.7.0en/DataLocal/unitNNN.csv`, `unitlevel.csv`, `t_unit.csv`, fetched from raw.githubusercontent.com, not committed), using the formulas as the formula pages state them, not bc-calc's code. Raw indices are BCU's reading (docs/RECON.md section 2.1). Credit for the values below: game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry).

Level multiplier for a unit whose growth row starts 20: m(L) = 0.8 + the sum of the growth percent for each level from 1 to L, divided by 100.

## Record 1: unit 703 form 1, attack, level 15+0, attack treasure 100

- Raw: `unit704.csv` row 2, index 3 (attack) = 525. `unitlevel.csv` line 704 = 20 x 7 blocks, then 10, 10, then 5.
- m(15) = 0.8 + 15 x 0.20 = 3.8. 525 x 3.8 = 1995, rounded 1995.
- Treasure factor 1 + 100/200 = 1.5. 1995 x 1.5 = 2992.5, truncated 2992.
- bc-calc: 2992. Same.

## Record 2: unit 270 form 1, attack, level 47+58, attack treasure 300

- Raw: `unit271.csv` row 2, index 3 = 2980. `unitlevel.csv` line 271 = 20 x 6 blocks, 10 x 2, then 5.
- Level 105: m = 0.8 + 60 x 0.20 + 20 x 0.10 + 25 x 0.05 = 16.05. 2980 x 16.05 = 47829, rounded 47829.
- x 2.5 = 119572.5, truncated 119572.
- bc-calc: 119572. Same.

## Record 3: unit 125 form 0, attack, level 51+34, attack treasure 300

- Raw: `unit126.csv` row 1, index 3 = 2600. `unitlevel.csv` line 126 = 20 x 6 blocks, 10 x 2, then 5.
- Level 85: m = 0.8 + 12 + 2 + 5 x 0.05 = 15.05. 2600 x 15.05 = 39130.
- x 2.5 = 97825.
- bc-calc: 97825. Same.

## Record 4: unit 211 form 2, burst damage at level 50+0 against an angel enemy, treasures 300, no fruit

- Raw: `unit212.csv` row 3: index 3 (attack) = 50, index 20 (targets angel) = 1, index 23 (Strong Against) = 1, indices 59 and 60 (second and third hit) = 0, so one hit. `unitlevel.csv` line 212 = 20 x 6 blocks, then 10.
- m(50) = 0.8 + 50 x 0.20 = 10.8. 50 x 10.8 = 540. x 2.5 = 1350.
- Strong Against with fruit 0: x 1.5 = 2025, truncated 2025. One hit, so burst = 2025.
- bc-calc: 2025. Same.

## Record 5: enemy 433, health at 200% magnification, crown 100%

- Raw: `t_unit.csv` line 436 (two header lines, then row 433), index 0 (health) = 10000; index 18 (alien) = 0.
- 10000 x 200/100 = 20000. Both sources' readings give the same whole number here.
- bc-calc: 20000 (with `--plain-enemy`: star and abilities stated as none). Same.

## Result

5 of 5 records match. The self-check also confirmed, for these rows, that bc-dataset's columns equal the raw indices bc-calc's sources name (hp 0, attack 3, targets 20, Strong Against 23, hits 59 and 60). It does not test rounding boundaries, partial fruit, multi-hit forms or timing; the audit should.
