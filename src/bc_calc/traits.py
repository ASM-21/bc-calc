"""Trait-based multipliers on offense and defense.

t is the fruit treasure value (0 to 300) of the best shared trait (fruit_value).

Offense (cat hits an enemy that has a trait the cat targets):
- strong_against:  1.5 + t/1000
- massive_damage:  3 + t/300
- insane_damage:   5 + t/300
Defense (enemy with a trait the cat targets hits the cat), share of damage taken:
- strong_against:  0.5 - t/3000
- resistant:       0.25 - t/6000       (battlecatsinfo: 1/(4 + t/300); equal only at t = 0 or 300)
- insanely_tough:  1/6 - t/12600       (battlecatsinfo: 1/(6 + t/300); equal only at t = 0 or 300)

A factor is used only when both sources give the same exact value; otherwise
ReadingsDisagree. Each factor also has a 32-bit float version that follows
BCU's order of operations, used to check the integer steps in damage.py.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from bc_calc.errors import ReadingsDisagree
from bc_calc.model import FRUIT_TRAITS, CatForm, Enemy, Treasures
from bc_calc.result import Step
from bc_calc.rounding import f32, f32_add, f32_div, f32_mul, f32_sub


@dataclass(frozen=True)
class Factor:
    """A multiplier with its exact value, its BCU 32-bit value and the step that explains it."""

    exact: Fraction
    bcu_f32: float
    step: Step


def shared_traits(cat: CatForm, enemy: Enemy) -> frozenset[str]:
    """Traits the cat targets that the enemy has."""
    return cat.target_traits & enemy.traits


def fruit_value(cat: CatForm, enemy: Enemy, treasures: Treasures) -> tuple[int, Step]:
    """Highest fruit treasure value among the shared traits (BCU Treasure.getFruit).

    Traits without a fruit treasure count as 0, in both sources.
    """
    shared = shared_traits(cat, enemy)
    values = {trait: (treasures.fruit_for(trait) if trait in FRUIT_TRAITS else 0)
              for trait in sorted(shared)}
    best = max(values.values(), default=0)
    step = Step("Fruit treasure of the shared traits (highest)", "fruit_value",
                {"shared_traits": ",".join(sorted(shared)) or "none",
                 **{f"fruit_{k}": v for k, v in values.items()}}, best)
    return best, step


def _fruit32(t: int) -> float:
    """BCU getFruit: max fruit value times 0.01f."""
    return f32_mul(t, f32(0.01))


def _check(name: str, bcu: Fraction, bcinfo: Fraction, t: int) -> None:
    if bcu != bcinfo:
        raise ReadingsDisagree(
            f"{name} factor at fruit treasure {t}",
            {"BCU": str(bcu), "battlecatsinfo": str(bcinfo)},
            "Q17",
        )


def strong_attack(t: int) -> Factor:
    exact = Fraction(3, 2) * (1 + Fraction(2, 30) * Fraction(t, 100))  # BCU's form
    _check("Strong Against attack", exact, Fraction(3, 2) + Fraction(t, 1000), t)
    # BCU EUnit.getOrbGood: 1.5f * (1 + 0.2f / 3 * fruit)
    value32 = f32_mul(1.5, f32_add(1.0, f32_mul(f32_div(0.2, 3), _fruit32(t))))
    return Factor(exact, value32, Step("Strong Against attack factor", "strong_attack",
                                       {"fruit_treasure": t}, exact))


def massive_attack(t: int) -> Factor:
    exact = 3 + Fraction(1, 3) * Fraction(t, 100)  # BCU's form
    _check("Massive Damage attack", exact, 3 + Fraction(t, 300), t)
    # BCU EUnit.getOrbMassive: 3 + 1f / 3 * fruit
    value32 = f32_add(3.0, f32_mul(f32_div(1.0, 3), _fruit32(t)))
    return Factor(exact, value32, Step("Massive Damage factor", "massive_attack",
                                       {"fruit_treasure": t}, exact))


def insane_attack(t: int) -> Factor:
    exact = 5 + Fraction(1, 3) * Fraction(t, 100)  # BCU's form
    _check("Insane Damage attack", exact, 5 + Fraction(t, 300), t)
    # BCU Treasure.getMASSIVESATK: 5 + 1f / 3 * fruit
    value32 = f32_add(5.0, f32_mul(f32_div(1.0, 3), _fruit32(t)))
    return Factor(exact, value32, Step("Insane Damage factor", "insane_attack",
                                       {"fruit_treasure": t}, exact))


def strong_defense(t: int) -> Factor:
    exact = Fraction(1, 2) - Fraction(1, 30) * Fraction(t, 100)  # BCU's form
    _check("Strong Against defense", exact, Fraction(1, 2) - Fraction(t, 3000), t)
    # BCU Treasure.getGOODDEF: 0.5f - 0.1f / 3 * fruit
    value32 = f32_sub(0.5, f32_mul(f32_div(0.1, 3), _fruit32(t)))
    return Factor(exact, value32, Step("Strong Against damage-taken factor", "strong_defense",
                                       {"fruit_treasure": t}, exact))


def resistant_defense(t: int) -> Factor:
    exact = Fraction(1, 4) - Fraction(1, 60) * Fraction(t, 100)  # BCU's form
    _check("Resistant", exact, 1 / (4 + Fraction(t, 300)), t)
    # BCU Treasure.getRESISTDEF: 0.25f - 0.05f / 3 * fruit
    value32 = f32_sub(0.25, f32_mul(f32_div(0.05, 3), _fruit32(t)))
    return Factor(exact, value32, Step("Resistant damage-taken factor", "resistant_defense",
                                       {"fruit_treasure": t}, exact))


def insanely_tough_defense(t: int) -> Factor:
    exact = Fraction(1, 6) - Fraction(1, 126) * Fraction(t, 100)  # BCU's form
    _check("Insanely Tough", exact, 1 / (6 + Fraction(t, 300)), t)
    # BCU Treasure.getRESISTSDEF: 1f / 6 - 1f / 126 * fruit
    value32 = f32_sub(f32_div(1.0, 6), f32_mul(f32_div(1.0, 126), _fruit32(t)))
    return Factor(exact, value32, Step("Insanely Tough damage-taken factor",
                                       "insanely_tough_defense", {"fruit_treasure": t}, exact))


# In BCU's order (EEnemy.getDamage lines 98-122; EUnit.getDamage lines 306-330).
# BCU applies every one the cat has, in turn; battlecatsinfo applies only one
# (unit.mjs lines 1515-1521 and 1672-1679). So a cat with more than one ability
# from the same group raises ReadingsDisagree (docs/OPEN_QUESTIONS.md Q18).
OFFENSE: tuple[tuple[str, Callable[[int], Factor]], ...] = (
    ("strong_against", strong_attack),
    ("massive_damage", massive_attack),
    ("insane_damage", insane_attack),
)
DEFENSE: tuple[tuple[str, Callable[[int], Factor]], ...] = (
    ("strong_against", strong_defense),
    ("resistant", resistant_defense),
    ("insanely_tough", insanely_tough_defense),
)


def check_one_per_group(cat: CatForm, group: tuple[tuple[str, Callable[[int], Factor]], ...],
                        what: str) -> None:
    names = [name for name, _ in group if cat.ability(name)]
    if len(names) > 1:
        raise ReadingsDisagree(
            f"{cat.label} has more than one {what} ability ({', '.join(names)})",
            {"BCU": "applies each in turn", "battlecatsinfo": "applies only one"},
            "Q18",
        )
