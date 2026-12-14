"""Enemy stats under stage magnification.

The two sources round differently (docs/OPEN_QUESTIONS.md Q4, Q5):
- BCU:            hp = truncate(base * magnification); attack = round_half_up(base * magnification)
- battlecatsinfo: hp = truncate(round_half_up(base * magnification) * crown)
                  attack = truncate(round_half_up(base * magnification) * crown)

Andrew's decision 4 (2026-10-21): support only the cases where both readings
agree, and raise for the rest. In v1 that also means: crown multiplier 100%
only, and no alien or starred-alien enemies (their treasure factor enters the
two readings at different points).
"""

from __future__ import annotations

from fractions import Fraction

from bc_calc.errors import InputError, UnsupportedMechanic
from bc_calc.model import Enemy, Magnification
from bc_calc.result import Result, Step
from bc_calc.rounding import (
    agree,
    f32,
    f32_mul,
    js_round_eps,
    readings_note,
    round_half_up,
    truncate,
)


def check_supported(enemy: Enemy, magnification: Magnification) -> None:
    if enemy.star is None:
        raise UnsupportedMechanic(
            f"{enemy.label}: its star value is unknown to bc-calc. The dataset does not give "
            "it (no enemies.star_code, docs/DECISIONS.md D57), and a starred enemy's stats "
            "get a treasure factor that bc-calc v1 does not apply "
            "(docs/OPEN_QUESTIONS.md Q22). What to do: check the enemy on the wiki; if it is "
            "not a starred alien or other starred enemy, state that with --plain-enemy (CLI) "
            "or set enemy.star to 0."
        )
    if magnification.crown_pct != 100:
        raise UnsupportedMechanic(
            f"crown multiplier {magnification.crown_pct}%: bc-calc v1 supports only 100%, "
            "because the two sources combine crowns with magnification differently and nobody "
            "has checked which the game does (docs/OPEN_QUESTIONS.md Q5)."
        )
    if enemy.star > 1:
        raise UnsupportedMechanic(
            f"{enemy.label} has star_code {enemy.star}, one of the Cat God bosses, whose stats "
            "get a Mystery Mask treasure factor that bc-calc v1 does not apply "
            "(docs/OPEN_QUESTIONS.md Q22)."
        )
    if "alien" in enemy.traits or enemy.star > 0:
        raise UnsupportedMechanic(
            f"{enemy.label} is an alien or starred alien. Their treasure factor enters the two "
            "sources' rounding at different points, so bc-calc v1 does not compute their "
            "magnified stats (docs/OPEN_QUESTIONS.md Q4, Q5)."
        )


def _bcu_magnification_f32(pct: int) -> float:
    """BCU EStage: (pct) * crown(1.0) * 0.01f, in 32-bit floats; non-alien factor 1."""
    crown = f32_mul(100, f32(0.01))
    return f32_mul(f32_mul(pct, crown), f32(0.01))


def enemy_hp(enemy: Enemy, magnification: Magnification) -> Result:
    """Enemy health at this stage magnification."""
    check_supported(enemy, magnification)
    pct = magnification.hp_pct
    mag = Fraction(pct, 100)
    product = enemy.hp * mag
    readings = {
        "BCU exact": truncate(product),
        "BCU 32-bit": truncate(f32_mul(enemy.hp, _bcu_magnification_f32(pct))),
        "battlecatsinfo exact": truncate(round_half_up(product)),
        "battlecatsinfo 64-bit": truncate(js_round_eps(enemy.hp * 1 * (pct / 100)) * 1),
    }
    value = agree("enemy health under magnification", readings, "Q4")
    steps = (
        Step("Health magnification", "enemy_magnification", {"hp_pct": pct}, mag),
        Step("Base health times magnification", "enemy_hp",
             {"base_hp": enemy.hp, "magnification": mag, "product": product}, value,
             readings_note(readings)),
    )
    return Result("enemy_hp", value, "hp", steps)


def enemy_attack(enemy: Enemy, magnification: Magnification, hit_index: int = 0) -> Result:
    """Attack of one enemy hit at this stage magnification."""
    check_supported(enemy, magnification)
    if not 0 <= hit_index < len(enemy.hit_attacks):
        raise InputError(
            f"hit_index {hit_index} does not exist; {enemy.label} has "
            f"{len(enemy.hit_attacks)} hit(s), numbered from 0."
        )
    base = enemy.hit_attacks[hit_index]
    pct = magnification.attack_pct
    mag = Fraction(pct, 100)
    product = base * mag
    readings = {
        "BCU exact": round_half_up(product),
        "BCU 32-bit": truncate(f32_mul(round_half_up(f32_mul(base, _bcu_magnification_f32(pct))),
                                       1.0)),
        "battlecatsinfo exact": truncate(round_half_up(product)),
        "battlecatsinfo 64-bit": truncate(js_round_eps(base * 1 * (pct / 100)) * 1),
    }
    value = agree("enemy attack under magnification", readings, "Q4")
    steps = (
        Step("Attack magnification", "enemy_magnification", {"attack_pct": pct}, mag),
        Step(f"Base attack of hit {hit_index} times magnification, rounded half up",
             "enemy_attack", {"base_attack": base, "magnification": mag, "product": product},
             value, readings_note(readings)),
    )
    return Result("enemy_attack", value, "damage", steps)
