# Limitations

What bc-calc does not model, and why. Anything on this page makes bc-calc raise `UnsupportedMechanic` (or its subclass `ReadingsDisagree`) instead of returning a number. A missing number is on purpose: bc-calc never returns a plausible value for something it does not model.

Sources, statuses and open questions are in `src/bc_calc/formulas.json` and docs/OPEN_QUESTIONS.md. On the command line, a refusal exits with code 4 and says what to do (docs/CLI.md).

## Not modeled in v1 (UnsupportedMechanic)

| Mechanic | What happens | Why |
|---|---|---|
| Combos | Not an input. | Not v1 (spec section 4). The two sources also disagree on the rounding of the combo attack step (Q12). |
| Talents | Not an input. | Moved to v1.1 (D9). Not read in Stage 1 (Q13). |
| Orbs | Not an input. | Not v1 (spec section 4). |
| Waves, mini-waves, surges, mini-surges, explosions | Any such ability on the cat raises. | Not v1 (spec section 4). |
| Barriers, shields and other enemy defenses | Barrier, Aku shield, toxic, critical, strengthen, savage blow, waves, surges, explosions and any enemy ability bc-calc does not know raise. Enemy immunities, base destroyer, warp, burrow, revive, survive, kamikaze, weaken, curse and dodge are ignored with a note (D60). | Not v1 (spec section 4). |
| Colossus, Behemoth and Sage slayers and Metal Killer | Raise against an enemy with that trait (Colossus, Behemoth, Sage, Metal); ignored with a note against any other enemy (D60). Metal Killer is ignored for damage taken. | Not sourced yet. Witch Killer and EVA Angel Killer are modeled since D58 (x5 attack; 1/10 and 1/5 damage taken). |
| Status effects from either side (weaken, curse, dodge) | Ignored with a note: every number is for a hit that lands, from a cat and an enemy that are not weakened or cursed (D60). | They change later hits, or whether a hit lands, never the damage formula of the hit itself. |
| Attacks only | Ignored with a note when the enemy has a trait the cat targets; raises otherwise, since the cat would not start an attack on it (D60). | BCU Entity.checkTouch. |
| Witch Killer or EVA Angel Killer together with a trait ability on a shared trait, a critical hit or a Metal enemy, on the same hit | Raises `ReadingsDisagree`. | Battle Cats Ultimate applies each step in turn; battlecatsinfo applies the killer alone (Q26). No current form targets Witch or EVA Angel enemies with a trait ability, and no killer form has critical, so this affects no form in the 15.6.1 en data. |
| Witch Killer and EVA Angel Killer combos | Not an input. | Combos are not v1. With a combo the wiki gives x25 attack. |
| Savage blow, strengthen, Metal (on the cat), other abilities | Any ability name bc-calc does not know raises. Zombie Killer, Soulstrike, Barrier Breaker, Shield Piercing, curse, weaken, dodge and base destroyer on the cat are ignored with a note (D60). | Not sourced for v1. |
| Crown multipliers other than 100% | Enemy stats raise. | The two sources combine crowns and magnification differently (Q5). |
| Alien and starred-alien enemies, and the Cat God bosses (star 2 to 4) | Their magnified stats raise. | Their treasure factor enters the two sources' rounding at different points (Q4, Q5). |
| Attack interval without an animation length | DPS and attack interval raise unless the caller supplies the animation length or the interval. | No reachable data source has the attack animation length yet (Q3, D6 and D10). |
| Full battle simulation | Not attempted. | DPS assumes the cat attacks without interruption: no walking, knockback, waves, surges or other battle events. |
| Talent orbs, combos and Cat Base upgrades on stats | Not inputs. | Not v1. |
| Unit file cells 117 and 118 (rows of 118 and 119 cells from game version 15.6.0) | Not read and not known. If one of them holds something that changes damage or timing, bc-calc cannot raise for it, because bc-dataset does not publish them and so bc-calc cannot tell which forms have them. | Nobody has sourced their meaning (Q25; bc-dataset OQ-33). |

## Values bc-calc does not get from bc-dataset (raise until you state them)

Per-hit ability flags are not published by bc-dataset. Enemy abilities and star values are read from the dataset when it has them (docs/DECISIONS.md D57); a sample answers only for enemies before its cut.

| Value | What happens | What to do |
|---|---|---|
| Attack animation length | DPS and attack interval raise. | Pass `--interval` (an attack interval from another tool) or `--animation-frames`. Q3. |
| Per-hit ability flags | Burst and DPS raise for a form with critical. | Pass `--ability-hits`, for example `0`, after checking which hits the form's abilities apply to. Q21. |
| Enemy abilities, where the dataset cannot say | A damage calculation against that enemy raises. This happens only with a partial sample (an enemy past its cut) or a dataset without the `enemy_abilities` table. | Check the enemy on the wiki; if it has no ability bc-calc does not model, pass `--plain-enemy`. Q23, D57. |
| Enemy star value, where the dataset cannot say | Enemy health and attack raise for that enemy. | The same `--plain-enemy`, if the enemy is not starred. Q22, D57. |
| Stage magnification | Not part of bc-dataset's v1. | Give it in a JSON query (`magnification`). |

Anything you state is copied into the result's notes, so a reader can see what the number rests on.

## Answered only where the sources agree (ReadingsDisagree)

| Case | When it raises | Open question |
|---|---|---|
| Level multiplier when the first growth value is not 20 | Always, for such a unit. | Q8 |
| A level-scaled or treasure-scaled stat at a rounding boundary | When 32-bit (BCU), 64-bit (battlecatsinfo) and exact arithmetic give different whole numbers. In a scratch scan of real base stats at levels 1 to 130 this was about one calculation in a hundred. | Q9 |
| Enemy health under magnification | When base health times magnification has a fractional part of one half or more (BCU truncates, battlecatsinfo rounds). | Q4 |
| A critical hit (and a critical hit on a Metal enemy) | When BCU's double arithmetic, (int)(damage x 0.01 x 200), gives one less than exactly double: damage values such as 29, 58, 116 and 205, about 2% of values from 1 to 2,000,000. The wiki only says "2x damage". | Q9 |
| Strong Against and Resistant damage taken at full fruit treasure | When the exact product is a whole number: BCU's 32-bit factors are just under 0.4 and 0.2, so BCU gets one less. That is every enemy hit divisible by 5. | Q9 |
| Resistant and Insanely Tough with fruit treasure other than 0 or 300 | Always. The wiki pages checked on 2026-11-11 give only the full-fruit values, so this stays. | Q17 |
| A cat with more than one of Strong, Massive and Insane Damage (or of Strong, Resistant and Insanely Tough) | When a trait is shared. | Q18 |

## Recognised but ignored for damage

Knockback, freeze and slow, on a cat or an enemy, do not enter the damage or attack-interval code bc-calc follows (BCU `EEnemy.getDamage`, `Entity.critCalc`, `DefaultData.getItv`). bc-calc ignores them and adds a note to the result, because they still change how a real battle goes.

The same holds for cat abilities that only protect the cat or give money: the immunities (wave, knockback, freeze, slow, weaken, warp, curse, toxic, surge, explosion, boss wave), wave block, extra money and survive (D33).

## The data itself

bc-calc's real data is bc-dataset's: en <!-- claim:inputs-en-version -->15.6.1<!-- /claim -->, kr <!-- claim:inputs-kr-version -->15.6.1<!-- /claim -->, tw <!-- claim:inputs-tw-version -->15.6.1<!-- /claim --> and jp <!-- claim:inputs-jp-version -->15.7.2<!-- /claim -->, built from BCData on fieryhenry's Forgejo, the newest versions BCData held when bc-dataset built them. The game can be a version ahead (Q14); a unit added or changed since then is missing or out of date. bc-calc does not check bc-dataset's values; bc-dataset's own column labels travel with each result.
