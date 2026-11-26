# RECON: bc-calc Stage 1

Status labels follow CLAUDE.md A3. Nothing here is `verified-in-game`; that needs a human (S4). Every game fact below comes from a file read at a pinned commit (S1 or S2). Nothing comes from memory. Where two sources agree, the entry says `cross-checked` and names both. Where independence between the two sources is not proven, the entry says so.

Dates are UTC. Work ran on 2026-10-19 and, after a usage-limit pause and a sandbox restart, on 2026-10-21.

## 1. Environment and reachability

Polite client used by hand (tools/polite_http.py does not exist yet): User-Agent `bc-calc-recon/0.1 (+https://github.com/ASM-21/bc-calc)`, one request per resource, no retry on 403.

| Host or URL | Method | When (UTC) | Result | Used instead |
|---|---|---|---|---|
| raw.githubusercontent.com | curl | 2026-10-19 17:58 and 2026-10-21 00:38 | ok (200) | |
| github.com (git smart HTTP) | git ls-remote, git clone --filter=blob:none | 2026-10-19 17:58 onward | ok for public repos | |
| github.com/battlecatsultimate (HTML page) | curl | 2026-10-19 17:58 | HTTP 403 | git ls-remote and partial clone |
| api.github.com (org repo list, search) | curl, gh | 2026-10-19 17:58; 2026-10-21 00:39 | 403; search answers "sessions are bound to their configured repositories" | name checks by git ls-remote and web search (section 6) |
| github.com/search (web page) | curl | 2026-10-21 00:39 | HTTP 403 | as above |
| battlecats.miraheze.org | curl | 2026-10-19 17:58 (one diagnostic repeat at 17:58:47 to read the error text); 2026-10-21 00:38 (api.php) | blocked: CONNECT 403 | none; wiki claims unverified |
| battlecats.miraheze.org/wiki/Level-up, /Treasure, /Special_Abilities | WebFetch | 2026-10-21 00:38 | not reachable ("error while fetching") | none |
| battlecats.fandom.com, battle-cats.fandom.com | curl | 2026-10-19 17:58; 2026-10-21 00:38 | blocked: CONNECT 403 | none; "Fandom stale after 13.6" unverified |
| codeberg.org | curl | 2026-10-19 17:58 (one diagnostic repeat 17:58:47) | blocked: CONNECT 403 | GitHub copy of BCData (section 3) |
| git.battlecatsmodding.org (current BCData, per the GitHub BCData README) | curl | 2026-10-21 00:42 | blocked: CONNECT 403 | GitHub copy of BCData (stale) |
| gitlab.com | curl | 2026-10-19 17:58 | blocked: CONNECT 403 | none (godfat lead belongs to bc-events) |
| bc.godfat.org | curl | 2026-10-19 17:58 | blocked: CONNECT 403 | none |
| git.batminecraft.com | curl | 2026-10-19 17:58 | blocked: CONNECT 403. This host was a guess of mine, not from any source; it is listed only for honesty | none |
| battlecatsstats.com | curl, homepage status only | 2026-10-19 17:58 | blocked: CONNECT 403. No content read. CLAUDE.md section 3 forbids scraping this closed site; the request was a reachability probe only and should not be repeated | none |
| thanksfeanor.pythonanywhere.com | curl | 2026-10-21 00:38 | blocked: CONNECT 403 | WebFetch (lead only, see section 5) |
| thanksfeanor.pythonanywhere.com/guides/documents/attack-timings.html and .../levelling-and-stat-mechanics.html | WebFetch | 2026-10-21 00:38 | ok, through a summarizing tool | leads only, never S1 or S3 |
| pypi.org/pypi/bcpulseKOR/json | curl | 2026-10-21 00:40 | ok | |

Blocked hosts that matter for this tool: battlecats.miraheze.org (the planned second source for every formula), codeberg.org and git.battlecatsmodding.org (current BCData).

## 2. Battle Cats Ultimate (BCU), S2

Repos (all public, read by partial clone, no code run):

| Repo | Default branch | Pinned commit | Commit date | Licence file |
|---|---|---|---|---|
| github.com/battlecatsultimate/BCU_java_util_common | slow_kotlin | 8920447e73bea56289a2da5a2a9294e24ff08c67 | 2026-06-10 | none found (README.md is one heading line) |
| github.com/battlecatsultimate/BCU-java-PC | slow_kotlin | 3e77c4bcea0e2a3b236705f4baa853989107108b | 2026-08-21 | none found; README describes "A fan-made program featuring data and animations in The Battle Cats by PONOS"; the common library is a git submodule |
| github.com/battlecatsultimate/BCU-assets | master | a121427937b32b7cf3bfa05da1452c5db088d28d | 2026-09-08 ("15.5 lang") | none found; holds packed game assets (.bcuzip) and a jar; not usable here (CLAUDE.md section 3) |

BCU-Android and BCU_java_util_jogl: `git ls-remote` asked for credentials (2026-10-19), so they are private or absent. Not needed.

Licence status: unverified (no licence file in any of the three public repos). Rule applied: read to learn the math, copy no code (CLAUDE.md section 3).

All paths below are in BCU_java_util_common at 8920447e. Line numbers are at that commit.

### 2.1 Data files BCU reads

- `pack/PackData.java` lines 224-257: `./org/data/unitbuy.csv` gives rarity (column 13), max base level (column 50), max plus level (column 51); `./org/data/unitlevel.csv` gives 20 growth values per unit, one row per unit.
- `pack/PackData.java` lines 155-159: enemies from `./org/data/t_unit.csv`, skipping two header rows.
- `util/unit/Form.java` lines 97-108: one unit form per line of the unit's stat CSV, text after `//` dropped.
- `battle/data/DataUnit.java` lines 27-40: column 0 hp, 3 atk, 4 tba, 5 range, 7 respawn (times 2), 13 foreswing (`pre`); lines 121-125 extra hits atk1/atk2 (59, 60) and their foreswings (61, 62).
- `battle/data/DataEnemy.java` lines 29-33: column 0 hp, 3 atk, 4 tba.

### 2.2 Level and plus-level scaling

- `util/unit/EForm.java` line 41: the multiplier uses level plus plus-level as one number.
- `util/unit/UnitLevel.java` lines 66-80 (`getMult`): start at `1 - g[0]/100`; for each block of 10 levels add `g[k]*10/100`; for the last partial block add `g[k]*remaining/100`. `g` is the unit's row from unitlevel.csv. Computed in 32-bit float.
- Reading: multiplier(L) = 1 - g0/100 + sum over levels 1..L of g[block]/100. At level 1 with g0 = 20 the multiplier is 1.0.

### 2.3 Cat HP and attack, with treasures

- `battle/entity/Entity.java` lines 1508-1513: HP = trunc((1 + combo/100) * trunc(round(baseHP * levelMult) * treasureHP)). With talents, one more trunc step multiplies by the talent HP factor before the combo step.
- `battle/attack/AtkModelEntity.java` line 75: per hit, atk = trunc(round(baseAtk * levelMult) * treasureAtk); line 81: then Math.round(atk * (1 + combo/100)); line 79 adds a talent trunc step.
- `battle/Treasure.java` lines 147-149 and 263-265: treasureAtk = 1 + 0.005 * T_ATK, treasureHP = 1 + 0.005 * T_DEF. `util/Data.java` line 1183: default (maximum) treasure value 300 for both, so 2.5 at full.
- Rounding: `Math.round` on a float is round-half-up to an integer; `(int)` truncates toward zero.

### 2.4 Enemy stats and stage magnification

- `util/stage/EStage.java` line 34: crown factor = stars[star] * 0.01. Lines 79-80: hpMag = (multiple or 100) * crown * 0.01; atkMag = (mult_atk, or 100 when `multiple` is 0) * crown * 0.01.
- `util/unit/Enemy.java` lines 115-117: both magnifications are then multiplied by the enemy's treasure factor `multi`.
- `battle/data/DataEnemy.java` lines 244-250 with `battle/Treasure.java` lines 140-142 and 457-461: `multi` is 7 - alien/100 for Alien enemies, 16 - star/100 for starred aliens (star 1), 11 - 0.1 * gods[k] for star 2 to 4, else 1.
- `battle/entity/Entity.java` line 1491: enemy HP = trunc(baseHP * hpMag) in one step.
- `battle/attack/AtkModelEntity.java` line 51: enemy atk per hit = round(baseAtk * atkMag).

### 2.5 Attack timing

- `battle/data/DefaultData.java` lines 61-62: TBA in frames = CSV value * 2.
- Lines 41-48 and 121-127: attack interval = longPre + max(TBA - 1, post), where longPre is the last hit's foreswing and post = attack animation length - longPre.
- `util/anim/AnimU.java` lines 80-83 and `util/anim/MaAnim.java` lines 85-103: attack animation length = (longest part length in the attack animation) + 1. This comes from animation files (maanim), not from the stat CSV.
- `battle/data/DefaultData.java` lines 95-115: per-hit delays are pre, pre1 - pre, pre2 - pre1.
- `battle/entity/Entity.java` lines 715-799 (AtkManager) and 2433-2434: the wait timer is set to TBA when the last hit fires, and counts down one per frame.
- Frame rate: no explicit constant. `util/stage/EStage.java` line 49 converts a time limit as `timeLimit * 60 * 30`, and `CommonStatic.java` lines 195-203 describe an optional "60 fps mode". Reading: 30 frames per second. Indirect.

### 2.6 Damage against an enemy (cat attacking)

`battle/entity/EEnemy.java` lines 86-157 (`getDamage`), applied in this order, each step truncated with `(int)`:
1. Mini-wave and mini-surge scaling (not v1).
2. If attacker and target share a trait and the attacker is not cursed: Strong Against (`getGOODATK`, Treasure.java 410-414): (1.5 + 0.1 * fruit) where fruit is 0 to 3 (treasure 0 to 300 divided by 100, max over shared traits, lines 336-357); Massive Damage (`getMASSIVEATK`, 401-405): 3 + fruit/3; Insane Damage (`getMASSIVESATK`, 394-396): 5 + fruit/3.
3. Base attack: times (1 + 300/100) for the "attacks base" ability (`DataUnit.java` line 76 sets 300).
4. Witch, Eva, Baron, Behemoth, Sage, Villain killers (constants in `util/Data.java` lines 1911-1919). Not v1.
5. `critCalc` (`Entity.java` lines 2495-2517): savage blow times (100 + mult)/100; critical times 200/100 (`AtkModelEntity.java` lines 282-283 set 200). Against Metal, a non-critical hit does 1 damage.
6. Orb flat attack (not v1).

### 2.7 Damage taken by a cat (defense)

`battle/entity/EUnit.java` lines 298-365, each step truncated:
- Strong Against defense (`getGOODDEF`, Treasure.java 359-392): 0.5 - (0.1/3) * fruit.
- Resistant (`getRESISTDEF`, 419-448): 0.25 - (0.05/3) * fruit.
- Insanely Tough (`getRESISTSDEF`, 450-452): 1/6 - fruit/126.
- Witch Killer defense (`getWKDef`, 291-293): 20/(100 + combo); Eva Killer defense (`getEKDef`, 277-279): 10/(100 + combo).

### 2.8 Probabilistic abilities

`DataUnit.java` lines 61-64, 70 and 142-143: knockback, freeze, slow, critical and savage blow are stored as a percent probability. `Entity.java` line 785 uses the battle random generator. Treated as probabilistic.

### 2.9 Things BCU itself marks as uncertain or that look odd

- `util/Data.java` line 1908 comment "unsure"; `EEnemy.java` line 167 comment "guessed value compared to BC". Neither is a v1 mechanic.
- `battle/Treasure.java` lines 270-272: Eva Killer attack = 5 * combo/100, and `EEnemy.java` line 133 passes 0 when combos are banned. Read literally that is a times-0 multiplier. I could not resolve this without running BCU. Not v1.
- `battle/data/DataEnemy.java` line 151 builds the mini-surge range from the normal surge's start. Possibly a typo. Not v1.

## 3. BCData (stat data), S1

- GitHub copy: github.com/fieryhenry/BCData, branch main, pinned commit ce139aac2d644ecca895e90fc1151f8f1729ae74 (2026-06-18, "Mention how this is no longer used"). 275 commits. README says it is no longer updated and points to git.battlecatsmodding.org (blocked here).
- Data folders at that commit: `14.7.0en`, `14.7.0kr`, `14.7.0tw`, `15.0.0jp`. Last data commits: "updated game data" 2025-10-21, "jp 15.0.0" 2025-11-06. So the copy is about a year and several versions stale.
- Licence: no licence file found in the tree (2026-10-19).
- `14.7.0en/DataLocal/` contains unitbuy.csv, unitlevel.csv, t_unit.csv, SkillAcquisition.csv, SkillLevel.csv, Stage_option.csv, MapStageDataA_*.csv and 830 `unitNNN.csv` files. It contains no `.maanim` files anywhere in the repo (searched the full tree, 45,970 paths). So attack animation length, needed for attack timing (2.5), is not in BCData's GitHub copy.
- Fetched four files from raw.githubusercontent.com at ce139aa on 2026-10-21 00:38 into the scratchpad (not committed; raw dumps are not allowed in the repo): unitlevel.csv (830 rows of 20 values), unitbuy.csv (830 rows, 63 columns), unit001.csv (3 form rows), t_unit.csv (752 lines). Their shape matches what BCU reads (2.1). Basic Cat form 1 row (unit001.csv): hp 100, atk 8, tba 15, foreswing 8.

Illustration only, computed by hand from BCU's rule (status single-source, basis derived, never shipped as a claim): Basic Cat at level 10 with unitlevel row starting 20,20 has level multiplier 0.8 + 10*0.2 = 2.8; with treasure 300 HP = trunc(round(100 * 2.8) * 2.5) = 700.

## 4. battlecatsinfo (independent implementation), S2

Not named in the spec, found during the overlap search. CLAUDE.md section 6 already names battlecatsinfo as a community project to link.

- Repo: github.com/battlecatsinfo/battlecatsinfo.github.io, pinned commit 4baf8c1b468230a14f9350d646f60d888e3fe75d (2026-10-16). 1,051 commits, first 2024-08-06. Several commits a week in October 2026: maintained.
- Licence: `LICENSE` is MIT, "Copyright (c) 2026 battlecatsinfo" (read 2026-10-21). The README says linked resources are reproduced with their authors' permission. Game data inside it remains PONOS's.
- What it is: a Chinese-language (Taiwan) static site with cat and enemy stat pages, a DPS graph, stage pages and gacha pages. JavaScript, built by Node. Tests in `tests/test_unit.mjs` (480 `it(` cases).
- It does not mention BCU, fieryhenry or BCData anywhere in `template/js/unit.mjs`, `template/js/common.mjs` or `js/unit.js`. So it is a separate codebase. Whether its formulas were derived independently of BCU is not proven.

Formulas, at 4baf8c1:
- `template/js/unit.mjs` lines 2504-2512 (`getLevelMulti`): start 0.8, add min(level - n, 10) * g/100 per block of 10. Same as BCU 2.2 when g0 = 20. Note: BCU starts at 1 - g0/100, battlecatsinfo starts at a fixed 0.8. They differ only if a unit's first growth value is not 20.
- `template/js/unit.mjs` lines 1376-1386 (cat HP) and 1468-1490 (cat attack): round(base * levelMult), then trunc(times treasure), then trunc(times (1 + combo)). `template/js/common.mjs` lines 472-475: round is Math.round(x + Number.EPSILON).
- `template/js/unit.mjs` lines 350-355: treasure attack and HP factors 1 + 0.005 * treasure.
- Lines 368-382: fruit treasure terms: Strong attack +t/1000, Strong defense -t/3000, Massive +t/300, Resistant +t/300 (as effective-HP factor 4 + t/300).
- Lines 1500-1545 (`getthp`, effective HP) and 1564-1700 (`gettatks`): Massive times (3 + massive_t), Insane Damage times (5 + massive_t), Strong times (1.5 + good_atk_t); Resistant effective HP times (4 + resist_t), Insanely Tough times (6 + resist_t), Strong defense divides by (0.5 - good_hp_t); critical times 2; base attack times 4; Behemoth 2.5 and 0.6, Baron 1.6 and 0.7, Sage 1.2 and 0.5. These are float effective values for display, not per-hit integer steps.
- Witch Killer: attack times 5, effective HP times 10. Eva Killer: attack times 5, effective HP times 5.
- Lines 484-486 (enemy HP): trunc(round(baseHP * alienMag * hpM) * stageM). Line 782 (enemy attack) the same shape.
- Lines 538-544: DPS = 30 * total attack / attackF. So 30 frames per second.
- `js/unit.js` lines 74-76 and 272-274: `time_between_attacks`, `backswing` and `attack_frequency` are read from precomputed columns in `data/catstat.tsv` and `data/enemy.tsv`, so the site does not compute timing from animations at runtime.

Data check (scratchpad script, 2026-10-21): in `data/catstat.tsv` (last changed in commit 7a8e52e, 2026-10-13; 2,177 form rows) every row satisfies attack_frequency = longPre + max(time_between_attacks - 1, backswing), BCU's rule from 2.5. The alternative without the "- 1" fits only 539 rows. In 539 rows the backswing term decides the interval, so attack animation length matters for about a quarter of forms. This shows the two implementations agree; it does not show the game agrees.

Note: catstat.tsv also holds in-game description text. bc-calc must never copy that column (CLAUDE.md section 3).

## 5. Wiki and guides

- Miraheze pages found by web search on 2026-10-21 (titles and URLs only; no content read): Level-up (https://battlecats.miraheze.org/wiki/Level-up), Treasure (https://battlecats.miraheze.org/wiki/Treasure), Special Abilities (https://battlecats.miraheze.org/wiki/Special_Abilities), Cat Stats Tool (https://battlecats.miraheze.org/wiki/Cat_Stats_Tool), Template:Calcstatstable (https://battlecats.miraheze.org/wiki/Template:Calcstatstable), Talent Orbs, Upgrade Menu. No revision IDs could be recorded because no page could be fetched.
- Community guides on thanksfeanor.pythonanywhere.com, read only through WebFetch's summarizing model (lead, not evidence; no exact values taken):
  - "Attack Timings" (credited to dkaf, web version by Waran-Ess): attack rate = foreswing + cooldown; backswing only matters in some cases; implies 30 frames per second; cites no data files or code.
  - "Mechanics of Stats and Levelling" (credited to ThanksFëanor, edits by Waran-Ess, based on game version 9.9): +20% of base per level early on, treasures multiply on top, says nothing about rounding.
  - Both point the same way as BCU. Neither is S1 to S4, so neither changes any status.

## 6. Name collisions and overlapping tools

GitHub repository search (API and web page) is unavailable in this sandbox (section 1), so the required search by name and by description could not be run. Partial checks run instead, on 2026-10-21:

- `git ls-remote` on github.com/ASM-21/bc-calc, ASM-21/bc-math, ASM-21/bc-mechanics: all asked for credentials, so none exists as a public repo.
- Web search `"bc-calc" github battle cats`: no repo named bc-calc for Battle Cats. Results were a gacha explorer (github.com/xirba13/battle-cats-gacha-explorer), several unrelated sites hosting "Battle Cats stat calculator" spam pages on hijacked domains (not opened), and the PyPI package bcpulseKOR.
- Web searches for open Battle Cats damage, DPS or stat calculator libraries on GitHub: none found.

Overlap table:

| Tool | What it does | Maintained | Licence | Overlap with bc-calc |
|---|---|---|---|---|
| battlecatsinfo/battlecatsinfo.github.io | Stat site with level, treasure and trait-adjusted stats, DPS graph, data tables | yes, commits through 2026-10-16 | MIT | High for stats and DPS. But it is a website in JavaScript and Chinese, with no step-by-step explanation, no per-formula sources or status, and no golden test corpus. It is the best independent cross-check source found. |
| Battle Cats Ultimate (BCU) | Java battle simulator with custom content | yes (common 2026-06-10, PC 2026-08-21) | none found | High for mechanics, but formulas are buried in a simulator. bc-calc's spec already treats it as the main S2 source. |
| Miraheze Cat Stats Tool | Wiki stat calculator | not checked (blocked) | not checked | Unknown |
| battlecatsstats.com | Closed calculator site | not checked (blocked, closed, not to be scraped) | closed | Not reusable |
| nicholas-c-git/battle-cats-ml (seed) | Predicts gacha banners from event TSVs; commit fa2e64f, 2026-09-22 | active in 2026 | no licence file | None for bc-calc |
| Battle-Cats/Battle-Cats.github.io (seed) | 2018 Angular gacha-roll site; commit 121467f, 2018-06-20 | no | 3rdpartylicenses.txt only | None |
| bcpulseKOR (PyPI 3.2.1b2) | Save file editor fork of BCSFE-Python, GPL-3.0-or-later | n/a | GPL-3.0-or-later | None; save editors are out of bounds (CLAUDE.md section 3) |

Seeds for other tools (piggecutlet/battlecats-events, game-event-calendar, bcplanner, Progress-Tracker, catsroll) are not about calculations and were not opened in this stage.

## 7. Where BCU and other sources disagree

| Item | BCU (8920447e) | battlecatsinfo (4baf8c1) | Effect |
|---|---|---|---|
| Witch Killer defense | damage times 20/100 (Treasure.java 291-293) | effective HP times 10 (damage 1/10) | Disagree. Values look swapped with Eva Killer. Explained in section 10: a BCU regression from 2026-03-31; older BCU gives 1/10. |
| Eva Killer defense | damage times 10/100 (Treasure.java 277-279) | effective HP times 5 (damage 1/5) | Disagree. |
| Enemy magnification rounding | one trunc of base * (mag% * crown% / 100) * treasure factor (Entity.java 1491) | round(base * alien * hpM), then trunc times stageM | Can differ by one or more HP when crowns or alien treasure apply. |
| Combo attack step | Math.round (AtkModelEntity.java 81) | trunc (unit.mjs 1478) | Combos are not v1. |
| Level multiplier start | 1 - g0/100 | fixed 0.8 | Same whenever g0 = 20. Must check all unitlevel rows when bc-dataset output exists. |
| Precision | 32-bit float level multiplier | 64-bit double plus EPSILON | Could change round() at exact .5 boundaries. Untested. |

The wiki could not be read, so no BCU-versus-wiki comparison was possible.

## 8. Top-up after bc-dataset inputs (2026-10-23)

Inputs read: docs/inputs/bc-dataset/ (ID_SCHEME.md, columns.yml, DATA_DICTIONARY.md, LATEST.json, RECON.md, samples/, PROVENANCE.json), a snapshot of bc-dataset at 17e5326 copied by the orchestrator on 2026-10-22. bc-dataset's own Stage 3 audit had not finished, so these inputs are not yet audited. Scans also ran on the four dev-only dry-run release zips listed in that PROVENANCE.json (scratchpad only, never committed). Every difference from the contract guesses is in docs/DECISIONS.md (I1 to I14).

### 8.1 Recheck list from docs/STAGE1_REPORT.md

| # | Item | Result |
|---|---|---|
| 1 | Field and ID names | `unit_id`, `form`, `enemy_id`, `region`, `game_version` as guessed. Trait and ability names differ (I4, I5); bc-calc adopts bc-dataset's names. bc-dataset's raw indices for hp (0), attack (3), time between attacks (4, times 2), foreswing (13) and hits 2 and 3 (59 to 62) are the ones in section 2.1. |
| 2 | First growth value of every unitlevel row (Q8) | 20 for every unit in all four regions: en 830, jp 837, kr 830, tw 830. |
| 3 | Attack animation length or backswing column (Q3) | Not published (I9). Q3 stays open. |
| 4 | Max level and max plus level (fact 2) | Published as `units.max_level` (unitbuy.csv index 50) and `units.max_plus_level` (index 51), the indices in section 2.1. In en the largest max_level plus max_plus_level is 130, inside the 200 levels that 20 growth values cover. |
| 5 | Enemy fields for magnification, star and alien flags (Q4, Q5) | `enemies.trait_alien` is published; star is not (I8, Q22). Raw BCData en t_unit.csv index 69 (BCU `DataEnemy` line 131) has a star value on 21 enemies; three of them (ids 367, 419, 446) are not alien. Stage magnification is not part of bc-dataset v1 (no stages). |
| 6 | Game version per region (Q14) | en 14.7.0, jp 15.0.0, kr 14.7.0, tw 14.7.0, all from BCData's GitHub copy at ce139aa (I11). |
| 7 | Talent tables (Q13) | Not published. Talents stay in v1.1 (D9). |
| 8 | Licence and provenance bc-dataset records | Sources in columns.yml: BCU (licence none found), nyanko crate (Apache-2.0, `data/LICENSE`), battlecatsinfo (MIT, numeric cross-check), BCData GitHub copy (licence none found). bc-dataset itself is Apache-2.0. Each release zip has PROVENANCE.json (source repo, commit, folder, retrieval time, builder version) and a `_versions` table with each table's row count and CSV sha256. |
| 9 | Rebuild the illustration in section 3 from bc-dataset | bc-dataset en 14.7.0, unit_id 0, form 0: hp 100, first growth values 20. Level 10 multiplier 2.8; with health treasure 300, health = truncate(round(100 * 2.8) * 2.5) = 700, the same as from BCData. bc-calc now computes this from the vendored sample (README example). |

### 8.2 Other findings from the inputs

- Per-hit ability flags are not published (I7). BCU reads them from unit stat file indices 63 to 65 for every hit, including single-hit forms (`battle/data/DataUnit.java` lines 125-127; `DefaultData.rawAtkData` lines 95-113). In bc-dataset en, 111 forms have critical, 12 of them with more than one hit.
- Enemy abilities are not published (I8, Q23).
- No form in any region has two abilities from one trait group, so Q18 affects no current form.
- The 37 reference cases' inputs equal bc-dataset's en rows for the same unit_id and form (Q20 answered).
- Hit count: in every region, a form with a third hit also has a second hit, and no second-hit foreswing is below the first. This matches BCU's hit count rule (`DefaultData.getAtkCount`, line 25).
- Cat hit counts in en: 1,797 forms with one hit, 70 with two, 195 with three.

### 8.3 The nyanko crate (lead only)

bc-dataset cites a third implementation, the `data/` crate of github.com/Battle-Cats-Complete/Battle-Cats-Complete (crate name nyanko, Apache-2.0), at 9597acbc7e3ef8e277b691dc376a108a886b41c8 (2026-10-17). Read by partial clone of `data/` only, on 2026-10-23. Nothing was copied.

- `data/src/cat/unit/unitlevel.rs` lines 60-83 (`calculate_stat`): starts from the level-1 stat and adds base * g[block]/100 for each level from 2 up, which is BCU's `1 - g0/100 + ...` start rather than battlecatsinfo's fixed 0.8 (Q8). It then rounds and adds a treasure term as an integer division, with the treasure given as 0 to 150.
- `data/src/combat/entity.rs` lines 357-371 (`attack_cycle`): max(last foreswing + time between attacks - 1, animation length), which equals BCU's interval rule (section 2.5).
- `data/src/graphics/tools/crash.rs` line 19 says "Only the states the decompilation settles are reported". So at least part of the crate rests on a decompilation of the game. CLAUDE.md section 3 forbids that as a source, and the crate does not say which parts. bc-calc therefore treats nyanko as a lead only (D29) and changes no status because of it. Q24 records the question for Andrew.

### 8.4 Verdict

No stop condition from CLAUDE.md section 0 or the spec is triggered. Real stat data is now available from bc-dataset, which removes the second NO-GO condition for good. The verdict stays GO WITH CHANGES (D10), with the narrowed scope unchanged: attack interval and DPS still need a caller-supplied animation length or interval, and the new unknowns (I7, I8) raise UnsupportedMechanic until the caller states them (D31).

## 9. Wiki pass (2026-10-23)

Andrew's decision 1 (the postponed wiki reads) was carried out by the suite orchestrator, not by this session: it read the Battle Cats Wiki on Miraheze through Andrew's own Chrome (the Claude in Chrome extension), on 2026-10-23 between about 13:38 and 13:52 UTC, read-only, signed out, on the normal /wiki/ paths that the wiki's robots.txt allows, plus one siteinfo request. Its notes were handed to this session as a file; this session did not reach the wiki itself. Quoted numbers are exact as rendered; no summarizing tool was used. Some long sections were cut short by the extension, and two pieces of the Level-up section (the reduction-point table) were withheld, so they are not covered.

Wiki text licence: CC BY-SA 4.0 (the wiki's siteinfo). Only short pieces are quoted here, with the revision link.

Permanent revision links (S3):
- Level-up: https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316 (last edited 2026-06-11)
- Treasure: https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=502488 (last edited 2026-09-26)
- Special Abilities: https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=512855 (last edited 2026-10-22)

What the pages say, against BCU (section 2) and battlecatsinfo (section 4):

| Item | Wiki | Agrees with |
|---|---|---|
| Level scaling | "round(Initial Stat x (n + 4) / 5)" for 20% growth, then per-10-level scaling with reduction points | BCU (start at the level-1 stat), battlecatsinfo |
| Treasure step | floor( round(...) x TB ), TB = 1.5, 2.0 or 2.5 at 100%, 200% or 300% (Legendary Cat Shield and Sword) | BCU, battlecatsinfo |
| Worked examples | Metal, Vaulter, Ramen, Gacha and Bahamut Cat at given levels | all 21 values equal bc-calc's (tests/wiki/) |
| A .5 value | Ramen Cat level 95: 1050 x 17.05 = 17,902.5, shown as 44,757 HP after x 2.5, so 17,902.5 rounded up | round half up (bc-calc's rule), not round half to even; the wiki's own arithmetic, not an in-game look |
| Fruit treasure factors | Strong Against 1.5x to 1.8x dealt, 0.5x to 0.4x taken; Massive 3x to 4x; Insane 5x to 6x; Resistant 1/4 to 1/5; Insanely Tough 1/6 to 1/7 | both, at no fruit and full fruit only; nothing on partial fruit (Q17) |
| Critical | "inflict 2x damage" and ignore Metal | BCU, battlecatsinfo |
| Metal | "take only 1 damage per hit"; critical hits ignore it | BCU, battlecatsinfo |
| Alien magnification | unstarred aliens 700%, each full set of the matching treasure lowers it by 100%; starred aliens 1,600% | BCU's 7 - t/100 and 16 - t/100 (section 2.4); bc-calc still does not compute alien stats (Q4, Q5, Q22) |
| Witch Killer | "takes 1/10 damage from Witches" | battlecatsinfo, not BCU (20/100) |
| EVA Angel Killer | "takes 1/5 damage from EVA Angels" | battlecatsinfo, not BCU (10/100) |
| Enemy magnification rounding | no statement found; there is no Magnification page | open (Q4, Q5) |
| Frame rate | not covered by the pages read | open (Q10) |

Effect on statuses (D36, superseded on 2026-10-31 by D40, which shows these seven as `cross-checked*` until the wiki is shown to be independent of BCU): where BCU and the wiki agree on a whole formula, the formula is `cross-checked` without the asterisk, because the spec names the wiki as the independent second source. That applies to level_multiplier, rule_truncate, treasure_factor, cat_hp, cat_attack, critical_hit and metal_hit. The fruit-treasure factors keep the asterisk, because the wiki gives only their end values. rule_round_half_up keeps it, because the wiki does not state a .5 rule. Nothing became verified-in-game: the wiki is S3, not an in-game observation.

## 10. BCU history for Witch and EVA Angel Killer (2026-10-30)

Read with git in the partial clone of BCU_java_util_common, after a fetch of `slow_kotlin` (head 633dcc24bd7327b8d0bf6e5da4a52d6ffb6a568b, 2026-10-28). The lead came from the suite orchestrator; every line below was checked here.

- Commit cd980f256752daf682fe3b346cbd95d2c5c55d82 (2026-03-31, "restructure combo calculations", an ancestor of the pin 8920447e) rewrote the Witch Killer and EVA Killer functions in `battle/Treasure.java` and added constants in `util/Data.java` (lines 1825-1828 in that commit, 1914-1917 at 8920447e): WITCH_KILLER_ATTACK 5, WITCH_KILLER_RESIST 20, EVA_KILLER_ATTACK 5, EVA_KILLER_RESIST 10.
- At its parent b9ef4f7a7ffecda577a34ccf1b74df8f0d958f52 (2026-03-30): getEKAtk = 0.05 x (100 + inc) and getEKDef = 20 / (100 + inc) (lines 271-280); getWKAtk = 0.05 x (100 + inc) and getWKDef = 10 / (100 + inc) (lines 451-460). With no combo (inc 0): x5 attack for both, damage taken 1/5 for EVA Angel Killer and 1/10 for Witch Killer.
- At cd980f2, at 8920447e and at 633dcc2: getEKAtk = 5 x inc / 100, getEKDef = 10 / (100 + inc), getWKAtk = 5 x inc / 100, getWKDef = 20 / (100 + inc). With no combo the attack factor is 0 and the two damage-taken values are swapped. Callers pass inc 0 when there is no combo or combos are banned (`BasisLU.getInc` sums over the line-up's combos, so 0 with none).
- So the disagreement in section 7 was a BCU regression introduced on 2026-03-31. Pre-March BCU, the wiki (Special Abilities revision 512855) and battlecatsinfo agree: x5, 1/10 (Witch) and 1/5 (EVA Angel).

Did cd980f2 change anything bc-calc cites? Its full diff (`git show cd980f2 -- battle/ util/`) was read. Every other change replaces a `boolean noCombo` argument with an `int comboInc` that is 0 without a combo, or touches mechanics bc-calc does not model (money drop, recharge, movement, orbs, the combo lookup itself). At zero combo it leaves unchanged: getGOODATK, getGOODDEF, getMASSIVEATK, getRESISTDEF (getMASSIVESATK, getRESISTSDEF and getFruit are not in the diff), cat health in `Entity.java`, the attack step in `AtkModelEntity.java`, and the order of steps in `EEnemy.getDamage` and `EUnit.getDamage`. No v1 citation or status changes.

## 11. battlecatsinfo's answer on independence (2026-11-05)

Andrew opened https://github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50 ("Using battlecatsinfo's tables as a cross-check, with credit") on 2026-11-04. The reply below is by ianfun, who signs as the main developer of battlecatsinfo. Andrew pasted it into the orchestrator chat on 2026-11-05 from GitHub's notification email; this session did not read the issue itself. Quoted in full:

> Hi Andrew,
>
> It's an honor that our website can be of help to you. I am the main Dev of battlecatsinfo.
>
> In the early stages of this project, most of the formulas were indeed referenced from the Battle Cats Ulimate project, but we also ensured the reliability of our data through in-game verification. We also referenced some online sources, including one by 7 / Shichi, etc. However, not all of our data are 100% verified.
>
> Because this is an open-source project, and we've received a lot of help from different people, you can call it battlecatsinfo. We usually call it "中文網" in Chinese for short.
>
> Please feel free to contact me if you need any assistance.
>
> ianfun from battlecatsinfo

What it changes: Q2 is answered (not independent), and D43 relabels every formula that rested on BCU plus battlecatsinfo as `single-source`. What sections 4 and 7 found stays true as a record of what the two codebases say; only its weight as evidence changes.

## 12. Wiki checks (2026-11-11)

Read by the suite orchestrator through Andrew's Chrome, read-only, /wiki/ pages only, around 03:55 UTC on 2026-11-11 (cat pages on 2026-11-06). Revision ids come from each page's `wgRevisionId`; the links below were built from them, not opened. Notes handed over as captures/2026-11-09-wiki-checks.md (section "bc-calc") and captures/2026-11-06-wiki-checks.md; this session did not reach the wiki. Wiki text is CC BY-SA 4.0; short quotes only.

| Item | Page and revision | What it says | Effect |
|---|---|---|---|
| Plus levels | Level-up, https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316 | "Each plus level is equivalent to a natural level" (Tank Cat's cap 20+90) | `level_total` cross-checked* |
| Frame rate (Q10) | Special Abilities, https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=515398 | "1f (frame) is a 1/30 second, thus 30f is 1 second" | `frame_rate` cross-checked*; Q10 closed |
| Partial fruit (Q17) | Treasure, https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=515737; Special Abilities 515398 | only the values without fruit and at full completion | unchanged; Q17 open |
| Attack cycle | Attack Timings, https://battlecats.miraheze.org/w/index.php?title=Attack_Timings&oldid=289931 (last edited 2025-10-14) | attack cycle = max(animation, last hit + cooldown) = last hit + max(backswing, cooldown); cooldown 2x - 1 for a TBA stat x, 0 when x is 0 | `attack_interval`, `backswing`, `tba_frames` cross-checked* |

The attack-cycle rule equals bc-calc's: with t = 2x, last foreswing + max(t - 1, backswing); for x = 0, max(-1, backswing) = max(0, backswing) because backswing is never negative. The page's two worked examples (Bahamut Cat: foreswing 121, TBA stat 240, animation 151, cycle 600; Awakened Bahamut Cat: hits at 5, 10 and 20, TBA 0, animation 93, cycle 93) and eleven cat-page cycles are wiki cases W0022 to W0034. For each, bc-dataset b584f08's en row has the page's foreswings and a time between attacks equal to the page's cooldown plus 1 (or 0), and bc-calc gives the page's cycle. The page also says other tools use 2x as the cooldown; bc-calc and bc-dataset store 2x and subtract the 1 in the interval.

`hit_timing` (each hit lands at its foreswing from the attack start) fits the Awakened Bahamut example but the page does not state it as a rule, so it stays single-source.

Update 2026-11-25 (D54): the page states the attack interval rule but only implies `tba_frames` and `backswing` (through its 2x - 1 cooldown convention and its two forms of the cycle). Under Andrew's rule that a wiki page counts only where it states a rule, those two are `single-source` again; the table's "Effect" column above records what D48 did on 2026-11-11.

Update 2026-11-26 (D56; captures/2026-11-26-wiki-checks.md section 3): read again, the page does state the backswing rule in words ("Backswing is the amount of time between the attack dealing damage and the attack animation ending.", section Derived terms > Backswing; "backswing is just calculated as anim − attlength", Derived terms > Attack Cycle), so `backswing` is `cross-checked*` again; `tba_frames` stays `single-source`. Sections of the quotes: frame rate, Special Abilities > Notes (read at revision 519918, a later edit; the cited 515398 was not reopened); plus levels, Level-up > Explanation; attack cycle, Attack Timings > Derived terms > Attack Cycle; time between attacks, Terms > Time Between Attacks.

## 13. Live data (2026-11-19)

The orchestrator copied bc-dataset f48d1eb into docs/inputs/bc-dataset/ (3216dbf): en, kr and tw 15.6.1 and jp 15.7.2, built in GitHub Actions from BCData on fieryhenry's Forgejo at 8644713 (retrieved 2026-11-12), table schema 1.3.3, registry schema 1.3.0. Before: bc-dataset b584f08, en, kr and tw 14.7.0 and jp 15.0.0 from BCData's GitHub copy at ce139aa. The dev-only zips were checked against PROVENANCE.json and LATEST.json (same SHA-256). Credit: game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry).

Column labels. bc-dataset now counts its wiki sample as a second source with the asterisk (its D-54 to D-56): 20 registry columns are `cross-checked` with `independence_unproven` true. Six of them are among the 61 bc-calc reads: `unit_form_stats.hp`, `attack_1_damage`, `foreswing_frames`, `time_between_attacks_frames`, and `enemy_stats.hp`, `attack_1_damage`. The other 55 are `single-source`. The `_columns` tables of all four zips give the same labels and flags as the committed registry copy, and bc-dataset's new `verification_shown` column says `cross-checked*` for exactly those six. bc-calc's JSON results carry `"cross-checked"` with `true` for them (D52).

Readings scans (`tools/readings_scan.py`, treasures 0 and 300; summaries in docs/scans/):

| Count | en 14.7.0 -> 15.6.1 | jp 15.0.0 -> 15.7.2 | kr 14.7.0 -> 15.6.1 | tw 14.7.0 -> 15.6.1 |
|---|---|---|---|---|
| Forms | 2,062 -> 2,155 | 2,080 -> 2,153 | 2,063 -> 2,157 | 2,062 -> 2,154 |
| Stat calculations | 896,150 -> 937,998 | 902,950 -> 942,750 | 895,890 -> 938,398 | 895,150 -> 937,798 |
| Readings disagree | 7,924 -> 8,226 | 7,910 -> 8,300 | 7,918 -> 8,226 | 7,910 -> 8,226 |
| Share | 0.88% -> 0.88% | 0.88% -> 0.88% | 0.88% -> 0.88% | 0.88% -> 0.88% |
| Forms with a disagreement | 556 -> 576 | 554 -> 580 | 556 -> 576 | 555 -> 576 |
| Burst answered | 1,201 -> 1,230 | 1,228 -> 1,227 | 1,201 -> 1,232 | 1,201 -> 1,229 |
| Burst refused: unmodeled ability | 750 -> 811 | 745 -> 816 | 750 -> 811 | 750 -> 811 |
| Burst refused: needs per-hit flags | 111 -> 114 | 107 -> 110 | 112 -> 114 | 111 -> 114 |
| Burst refused: readings disagree | 0 -> 0 | 0 -> 0 | 0 -> 0 | 0 -> 0 |

The counts grow with the forms; the share does not move. jp now has fewer forms than en, kr and tw. bc-dataset changed its form rules in between: forms are counted from nyankoPictureBookData.csv (its D-60, D-66), and units that only copy the Cat's values are left out, more of them in jp (unit_id 497 to 500 and 740 to 745) than elsewhere (its D-61, D-66; docs/inputs/bc-dataset/ID_SCHEME.md).

Abilities. The registry lists the same 47 cat and 35 enemy ability keys as before, with the same raw cells. The live zips give the forms with an ability bc-calc does not model as 853 in en, kr and tw and 856 in jp; by number of forms in en: zombie_killer 217, weaken 200, barrier_breaker 84, wave 69, strengthen 63, colossus_slayer 57, dodge 56, savage_blow 52, surge 49, behemoth_slayer and shield_pierce 44, curse 42, mini_wave 38, eva_killer 34, sage_slayer 31, attacks_only 27, explosion 25, witch_killer 21, mini_surge 13, metal_killer 11, soulstrike 10, metal 6, counter_surge 5, base_destroyer 1. (The scan's 811 is 42 fewer than 853 because those 42 forms also have critical, and a burst refuses them first for critical's per-hit flags.) Every one of these keys also had carriers in the older raw data (BCData's GitHub copy, en, kr and tw 14.7.0 and jp 15.0.0, by the registry's own presence rules), so no ability bc-calc does not model is new in 15.x. Unit file cells 117 and 118, new in 15.6.0, are not published and their meaning is unknown (bc-dataset OQ-33; here Q25).

Wiki cases. W0001 to W0021 (Level-up worked examples) take every input from the page, so the data cannot change them; the inputs the page states also match the live en 15.6.1 rows (Metal Cat 200 form 0 health 1, Vaulter Cat 307 form 0 health 450, Ramen Cat 148 form 2 health 1050 with growth 20% to level 70, 10% to 90, then 5%, Gacha Cat 558 form 0 health 1500 and attack 1 with growth 20, 20, 60, 120, 180, Bahamut Cat 25 form 0 health 1500 and attack 5000), and Tank Cat's cap is still 20+90 (unit 1). W0022 to W0034 (attack cycle) are rebuilt from the en 15.6.1 rows by `tools/wiki_cycle_cases.py`: the rows are the same as in 14.7.0 (in all four regions, apart from localized names), and all 13 still give the wiki's cycle. No wiki case changed its result.

Golden candidates. tests/golden/CANDIDATES.md rechecked on the en 15.6.1 zip: all 30 rows within their caps, same answered or refused outcome. Unit 449 is renamed in the game's en name file: form 0 "Headmistress Jeanne" to "Jeanne", form 1 "Headmistress Jeanne ψ" to "Jeanne, type ψ" (C24), with the same stats (3200 health, 660 attack); a third form, "Divine Jeanne ψ", is new. The wiki's page title for the unit is Jeanne_(Legend_Rare_Cat) (captures/2026-11-09-wiki-checks.md), which agrees.

Vendored sample and regression. The sample is now the first rows of each en 15.6.1 table (`tools/vendor_sample.py`). The 200 regression cases have the same queries and the same recorded values and errors; only their input source moved. The 37 reference cases are battlecatsinfo's values at 4baf8c1 with inputs from BCData's GitHub copy, not bc-dataset rows, so they stay as recorded.

Nothing in the new data looked wrong for bc-calc's purposes.
