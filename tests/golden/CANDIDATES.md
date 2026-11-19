# Golden case candidates

Thirty values a player can read in the game that would turn bc-calc's formulas from "Battle Cats Ultimate says so" (with the wiki agreeing on some) into "verified in game" (spec section 8). None has been observed yet: every Result cell is blank. When you fill one, submit it with the "Submit a golden case" issue form (docs/CONTRIBUTING_GOLDEN.md).

Where these come from: unit names, ids, forms and level caps are from bc-dataset en 14.7.0 (a dev-only dry-run build of bc-dataset 17e5326; recheck once bc-dataset publishes its release). Rechecked on 2026-11-01 against the dev-only build of bc-dataset 04eb5bc, and again on 2026-11-06 against the dev-only build of bc-dataset b584f08, `bc-dataset-en-14.7.0.zip` with SHA-256 c732e3d476f3a068e4d3528185a82113b5ee5dadd1bb4a98605cda4f45d644cc: all 30 rows have the same name, a level within the unit's caps, and the same answered or refused outcome. Rechecked on 2026-11-19 against the live data, the dev-only build of bc-dataset f48d1eb, `bc-dataset-en-15.6.1.zip` with SHA-256 a6381d9708fe148616b3896231fb56d1cb60f94b3558a102f5153f6bb33e4c82 (game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)): all 30 rows have a level within the unit's caps and the same answered or refused outcome; one name changed in the game's en name file, unit 449 form 1 (C24), from "Headmistress Jeanne ψ" in 14.7.0 to "Jeanne, type ψ" in 15.6.1, with the same stats, so the row now uses the new name (docs/DECISIONS.md D50). Chosen by a script over every form, to vary rarity code (0 to 5), form, level (1, the highest base level, the highest base plus plus level), single and multi-hit attacks, and to include rounding boundaries.

## How to read a value

bc-calc's authors cannot open the game, so these steps do not name exact menus (CLAUDE.md A1). Write down exactly where you read the value; that is part of the evidence.

1. Use the game version and region you play, and write both down (for example 15.6.0, en).
2. Open the cat at the form listed, at the level listed (base level plus plus level, for example 50+70). If you do not have that level, use the level you have and write it down: it is still useful, just less targeted.
3. Write down your treasure bonus for cat health and cat attack as the game shows it (the cases below assume the maximum, 300%, unless they say 0). If yours differ, write yours.
4. Read the value named in the Stat column where the game shows the cat's stats, and take a screenshot.
5. Fill the Result cell, or send everything with the issue form.

Rows marked "rounding boundary" are the most valuable: there, Battle Cats Ultimate's 32-bit arithmetic and exact arithmetic give different whole numbers, so bc-calc refuses to answer (docs/OPEN_QUESTIONS.md Q9). One in-game look settles which one the game uses.

| # | unit_id, form | Name (en) | Level (base+plus) | Treasures | Stat | Why this one | Result |
|---|---|---|---|---|---|---|---|
| C01 | 5, 1 (evolved) | UFO Cat | 20+89 | 300% | Attack (first hit, or the only hit) | rounding boundary: bc-calc refuses here (Q9) | |
| C02 | 35, 2 (true) | Cyberpunk Cat | 50+65 | 300% | Attack (first hit, or the only hit) | rounding boundary: bc-calc refuses here (Q9) | |
| C03 | 65, 0 (normal) | Cow Princess | 50+73 | 300% | Attack (first hit, or the only hit) | rounding boundary: bc-calc refuses here (Q9) | |
| C04 | 75, 0 (normal) | Windy | 60+66 | 300% | Attack (first hit, or the only hit) | rounding boundary: bc-calc refuses here (Q9) | |
| C05 | 115, 0 (normal) | Serum | 50+78 | 300% | Health | rounding boundary: bc-calc refuses here (Q9) | |
| C06 | 125, 1 (evolved) | Wargod Shingen | 60+65 | 300% | Attack (first hit, or the only hit) | rounding boundary: bc-calc refuses here (Q9) | |
| C07 | 0, 0 (normal) | Cat | 1+0 | 300% | Health | rarity code 0, form 0: level 1: no level scaling, treasure step only | |
| C08 | 1, 1 (evolved) | Wall Cat | 20+0 | 300% | Health | rarity code 0, form 1: highest base level | |
| C09 | 2, 2 (true) | Dark Cat | 20+90 | 300% | Health | rarity code 0, form 2: highest base level plus the highest plus level | |
| C10 | 9, 0 (normal) | Actress Cat | 1+0 | 300% | Health | rarity code 1, form 0: level 1: no level scaling, treasure step only | |
| C11 | 10, 1 (evolved) | Drunken Master Cat | 50+0 | 300% | Health | rarity code 1, form 1: highest base level | |
| C12 | 11, 2 (true) | Hyper Mr. | 50+0 | 300% | Health | rarity code 1, form 2: highest base level plus the highest plus level | |
| C13 | 37, 0 (normal) | Pogo Cat | 1+0 | 300% | Health | rarity code 2, form 0: level 1: no level scaling, treasure step only | |
| C14 | 38, 1 (evolved) | Solar Cat | 50+0 | 300% | Health | rarity code 2, form 1: highest base level | |
| C15 | 41, 2 (true) | Cyborg Cat | 50+80 | 300% | Health | rarity code 2, form 2: highest base level plus the highest plus level | |
| C16 | 30, 0 (normal) | Bodhisattva Cat | 1+0 | 300% | Health | rarity code 3, form 0: level 1: no level scaling, treasure step only | |
| C17 | 31, 1 (evolved) | Angry Delinquent Cat | 50+0 | 300% | Health | rarity code 3, form 1: highest base level | |
| C18 | 32, 2 (true) | Can Can Cat | 50+70 | 300% | Health | rarity code 3, form 2: highest base level plus the highest plus level | |
| C19 | 34, 0 (normal) | Nekoluga | 1+0 | 300% | Health | rarity code 4, form 0: level 1: no level scaling, treasure step only | |
| C20 | 42, 1 (evolved) | Ice Queen Cat | 60+0 | 300% | Health | rarity code 4, form 1: highest base level | |
| C21 | 43, 2 (true) | Cat Machine Mk 3 | 60+70 | 300% | Health | rarity code 4, form 2: highest base level plus the highest plus level | |
| C22 | 59, 3 (ultra) | Cats in the Stroller | 60+70 | 300% | Health | rarity code 4, form 3: highest base level plus the highest plus level | |
| C23 | 448, 0 (normal) | Musashi Miyamoto | 1+0 | 300% | Health | rarity code 5, form 0: level 1: no level scaling, treasure step only | |
| C24 | 449, 1 (evolved) | Jeanne, type ψ | 50+0 | 300% | Health | rarity code 5, form 1: highest base level | |
| C25 | 450, 2 (true) | God-Emperor Babel | 50+9 | 300% | Health | rarity code 5, form 2: highest base level plus the highest plus level | |
| C26 | 13, 0 (normal) | Dom Cat | 50+0 | 300% | Attack of the second hit | multi-hit form: attack of the second hit | |
| C27 | 21, 0 (normal) | Sumo Cat | 50+0 | 300% | Attack of the second hit | multi-hit form: attack of the second hit | |
| C28 | 25, 2 (true) | Awakened Bahamut Cat | 50+0 | 300% | Attack of the second hit | multi-hit form: attack of the second hit | |
| C29 | 3, 2 (true) | Macho Leg Cat | 20+0 | 0% attack | Attack (first hit, or the only hit) | Strong Against form with attack treasure 0: checks the level step alone | |
| C30 | 6, 0 (normal) | Fish Cat | 20+0 | 0% attack | Attack (first hit, or the only hit) | Strong Against form with attack treasure 0: checks the level step alone | |

## Not covered yet

Damage against an enemy with a trait (Strong Against, Massive Damage and the rest) and the attack interval cannot be read from a stats screen. A way to observe them in battle that a player can repeat has not been designed. Ideas are welcome in an issue.
