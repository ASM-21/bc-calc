# Glossary

Words used in bc-calc, in plain terms, with where each meaning comes from. For what the game does with them, the Battle Cats Wiki on Miraheze is the reference; bc-calc does not explain game mechanics from memory. Wiki pages cited are the revisions read on 2026-10-23 (docs/RECON.md section 9).

| Word | In bc-calc | Source |
|---|---|---|
| unit_id, form | bc-dataset's ids. `unit_id` 0 is the Cat; form 0 normal, 1 evolved, 2 true, 3 ultra. | bc-dataset's ID scheme (docs/inputs/bc-dataset/ID_SCHEME.md) |
| Base level, plus level | The two parts of a cat's level, written 50+10. bc-calc adds them before scaling. | BCU `util/unit/EForm.java`; [Level-up](https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316) covers base levels |
| Growth (growth_pct) | The percent of the level-1 stat a cat gains per level, given for each block of 10 levels (20 values). | bc-dataset `units.growth_pct_*`; BCU `UnitLevel.getMult` |
| Level multiplier | What the level-1 stat is multiplied by at a level, before treasures. | formula `level_multiplier` (docs/formulas/level_multiplier.md) |
| Treasure value | 0 to 300, the percent shown for a treasure bonus. 300 gives the factor 2.5 on health or attack. | BCU `Treasure.java`; [Treasure](https://battlecats.miraheze.org/w/index.php?title=Treasure&oldid=502488) |
| Fruit treasure | A treasure value per trait (red, floating, black, metal, angel, alien, zombie) that strengthens trait abilities. | BCU `Treasure.getFruit`; Treasure page |
| Trait | An enemy type such as red or floating. Names are bc-dataset's. | bc-dataset `enemies.trait_*` |
| Target traits | The traits a cat's trait abilities apply to. | bc-dataset `unit_form_stats.targets_*` |
| Strong Against, Massive Damage, Insane Damage, Resistant, Insanely Tough | Trait abilities that change damage dealt or taken against target traits. | [Special Abilities](https://battlecats.miraheze.org/w/index.php?title=Special_Abilities&oldid=512855); formula pages |
| Critical | A chance-based hit that does double damage and ignores Metal. | Special Abilities page; BCU |
| Metal | A trait; a hit that is not critical does 1 damage to it. | Special Abilities page; BCU |
| Frame | The game's time step. bc-calc uses 30 frames per second. | formula `frame_rate` (BCU indirectly, the wiki directly; cross-checked*, D48) |
| Foreswing | Frames from the start of an attack until a hit lands. | bc-dataset `foreswing_frames`; BCU `DefaultData` |
| Time between attacks | A wait in frames from the stat file (its value times 2). Not the full attack cycle. | bc-dataset `time_between_attacks_frames`; BCU |
| Backswing | Attack animation length minus the last hit's foreswing. | BCU `DefaultData`, `AnimU` |
| Attack interval | Frames from one attack's start to the next: last foreswing plus the larger of (time between attacks minus 1) and the backswing. | formula `attack_interval` |
| Burst damage | Damage of one full attack, all hits added. | formula `burst_damage` |
| DPS | Burst damage times 30, divided by the attack interval: uninterrupted attacking only. | formula `dps` |
| Stage magnification | A stage's percent multiplier on an enemy's health or attack. | BCU `EStage` |
| Crown | A stage difficulty level that multiplies magnification further. Only 100% is supported. | BCU `EStage` (Q5) |
| Reading | One way of doing the same arithmetic: exact, BCU's 32-bit floats, or battlecatsinfo's 64-bit floats. bc-calc answers only when all agree. | docs/DECISIONS.md D18 |
| Status | How well a formula is verified: verified-in-game, cross-checked, cross-checked*, single-source, unverified. | CLAUDE.md A3; docs/ACCURACY.md |
| Basis | Where an output comes from: source, derived or modeled. | CLAUDE.md A3 |
| Golden, reference, wiki, regression | The four test tiers: seen in the game; another program agrees; a wiki worked example agrees; bc-calc's own earlier output. | docs/ACCURACY.md |
