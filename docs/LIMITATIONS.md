# Limitations

What bc-calc does not model, and why. Anything on this page makes bc-calc raise `UnsupportedMechanic` (or its subclass `ReadingsDisagree`) instead of returning a number. A missing number is on purpose: bc-calc never returns a plausible value for something it does not model.

Sources, statuses and open questions are in `src/bc_calc/formulas.json` and docs/OPEN_QUESTIONS.md. This page is written in milestone M2 and completed in M4.

## Not modeled in v1 (UnsupportedMechanic)

| Mechanic | What happens | Why |
|---|---|---|
| Combos | Not an input. | Not v1 (spec section 4). The two sources also disagree on the rounding of the combo attack step (Q12). |
| Talents | Not an input. | Moved to v1.1 (Andrew's decision 7, D9). Not read in Stage 1 (Q13). |
| Orbs | Not an input. | Not v1 (spec section 4). |
| Waves, mini-waves, surges, mini-surges, explosions | Any such ability on the cat raises. | Not v1 (spec section 4). |
| Barriers, shields and other enemy defenses | Any enemy ability other than knockback, freeze or slow raises. | Not v1 (spec section 4). |
| Witch, Eva, Baron, Behemoth, Sage and Villain killers | Any such ability raises. | Not v1. The two sources also disagree on Witch and Eva Killer defense (Q6, Q7). |
| Savage blow, base destroyer, other abilities | Any ability name bc-calc does not know raises. | Not sourced for v1. |
| Crown multipliers other than 100% | Enemy stats raise. | The two sources combine crowns and magnification differently (Q5). |
| Alien and starred-alien enemies | Their magnified stats raise. | Their treasure factor enters the two sources' rounding at different points (Q4, Q5). |
| Attack interval without an animation length | DPS and attack interval raise unless the caller supplies the animation length or the interval. | No reachable data source has the attack animation length yet (Q3, Andrew's decision 3). |
| Full battle simulation | Not attempted. | DPS assumes the cat attacks without interruption: no walking, knockback, waves, surges or other battle events. |

## Answered only where the sources agree (ReadingsDisagree)

| Case | When it raises | Open question |
|---|---|---|
| Level multiplier when the first growth value is not 20 | Always, for such a unit. | Q8 |
| A level-scaled or treasure-scaled stat at a rounding boundary | When 32-bit (BCU), 64-bit (battlecatsinfo) and exact arithmetic give different whole numbers. In a scratch scan of real base stats at levels 1 to 130 this was about one calculation in a hundred. | Q9 |
| Enemy health under magnification | When base health times magnification has a fractional part of one half or more (BCU truncates, battlecatsinfo rounds). | Q4 |
| Strong Against and Resistant damage taken at full fruit treasure | When the exact product is a whole number: BCU's 32-bit factors are just under 0.4 and 0.2, so BCU gets one less. That is every enemy hit divisible by 5. | Q9 |
| Resistant and Insanely Tough with fruit treasure other than 0 or 300 | Always. | Q17 |
| A cat with more than one of Strong, Massive and Insane Damage (or of Strong, Resistant and Insanely Tough) | When a trait is shared. | Q18 |

## Recognised but ignored for damage

Knockback, freeze and slow, on a cat or an enemy, do not enter the damage or attack-interval code bc-calc follows (BCU `EEnemy.getDamage`, `Entity.critCalc`, `DefaultData.getItv`). bc-calc ignores them and adds a note to the result, because they still change how a real battle goes.
