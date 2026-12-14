"""Trait multipliers: exact values, agreement rules and the 32-bit versions."""

from __future__ import annotations

from fractions import Fraction

import pytest

from bc_calc import traits
from bc_calc.errors import ReadingsDisagree
from bc_calc.model import Treasures
from bc_calc.rounding import f32
from tests.unit.helpers import ability, synthetic_cat, synthetic_enemy


@pytest.mark.parametrize(
    ("fn", "t", "expected"),
    [
        (traits.strong_attack, 0, Fraction(3, 2)),
        (traits.strong_attack, 300, Fraction(9, 5)),
        (traits.strong_attack, 150, Fraction(33, 20)),
        (traits.massive_attack, 0, Fraction(3)),
        (traits.massive_attack, 300, Fraction(4)),
        (traits.insane_attack, 300, Fraction(6)),
        (traits.strong_defense, 0, Fraction(1, 2)),
        (traits.strong_defense, 300, Fraction(2, 5)),
        (traits.resistant_defense, 0, Fraction(1, 4)),
        (traits.resistant_defense, 300, Fraction(1, 5)),
        (traits.insanely_tough_defense, 0, Fraction(1, 6)),
        (traits.insanely_tough_defense, 300, Fraction(1, 7)),
    ],
)
def test_factor_values(fn, t, expected):
    factor = fn(t)
    assert factor.exact == expected
    assert abs(factor.bcu_f32 - float(expected)) < 1e-6
    assert factor.step.output == expected


@pytest.mark.parametrize("fn", [traits.resistant_defense, traits.insanely_tough_defense])
def test_partial_fruit_for_resistant_and_insanely_tough_raises(fn):
    # BCU is linear in damage taken, battlecatsinfo is linear in effective health.
    with pytest.raises(ReadingsDisagree, match="Q17"):
        fn(150)


def test_fruit_value_is_the_highest_among_shared_traits():
    cat = synthetic_cat(target_traits=frozenset({"red", "black", "relic"}))
    enemy = synthetic_enemy(traits=frozenset({"red", "black", "relic"}))
    t, step = traits.fruit_value(cat, enemy, Treasures(300, 300, {"red": 100, "black": 250}))
    assert t == 250
    assert step.inputs["fruit_relic"] == 0


def test_no_shared_trait_gives_no_shared_traits():
    cat = synthetic_cat(target_traits=frozenset({"red"}))
    assert traits.shared_traits(cat, synthetic_enemy(traits=frozenset({"black"}))) == frozenset()


def test_more_than_one_ability_per_group_raises():
    cat = synthetic_cat(abilities=(ability("strong_against"), ability("massive_damage")))
    with pytest.raises(ReadingsDisagree, match="Q18"):
        traits.check_one_per_group(cat, traits.OFFENSE, "trait attack")


def test_killer_factors_and_bcu_32_bit_values():
    """D58: BCU before cd980f2 (0.05f * 100, 10f / 100, 20f / 100), the wiki and battlecatsinfo."""
    assert traits.witch_killer_attack().exact == 5 == traits.eva_killer_attack().exact
    assert traits.witch_killer_attack().bcu_f32 == 5.0
    assert traits.witch_killer_defense().exact == Fraction(1, 10)
    assert traits.eva_killer_defense().exact == Fraction(1, 5)
    assert traits.witch_killer_defense().bcu_f32 == f32(0.1)
    assert traits.eva_killer_defense().bcu_f32 == f32(0.2)
