"""Enemy stats under magnification: answered only where both sources' readings agree."""

from __future__ import annotations

import pytest

from bc_calc.enemy import enemy_attack, enemy_hp
from bc_calc.errors import InputError, ReadingsDisagree, UnsupportedMechanic
from bc_calc.model import Magnification
from tests.unit.helpers import synthetic_enemy


def test_whole_number_products_are_answered():
    enemy = synthetic_enemy(hp=1000, hit_attacks=(100,))
    assert enemy_hp(enemy, Magnification(400, 200, 100)).value == 4000
    assert enemy_attack(enemy, Magnification(400, 200, 100)).value == 200


def test_health_fraction_below_one_half_agrees():
    # 33 * 1.5 = 49.5 would disagree; 31 * 1.5 = 46.5 disagrees; 32 * 1.5 = 48 agrees;
    # 101 * 1.1 = 111.1: BCU truncates to 111, battlecatsinfo rounds to 111.
    assert enemy_hp(synthetic_enemy(hp=101), Magnification(110, 100, 100)).value == 111


def test_health_fraction_of_one_half_or_more_raises():
    # 33 * 1.5 = 49.5: BCU truncates to 49, battlecatsinfo rounds to 50.
    with pytest.raises(ReadingsDisagree, match="Q4"):
        enemy_hp(synthetic_enemy(hp=33), Magnification(150, 100, 100))


def test_attack_rounds_half_up_in_both_sources():
    # 33 * 1.5 = 49.5 -> 50 in both.
    assert enemy_attack(synthetic_enemy(hit_attacks=(33,)),
                        Magnification(100, 150, 100)).value == 50


def test_crowns_aliens_and_starred_aliens_are_not_modeled():
    with pytest.raises(UnsupportedMechanic, match="crown"):
        enemy_hp(synthetic_enemy(), Magnification(100, 100, 150))
    with pytest.raises(UnsupportedMechanic, match="alien"):
        enemy_hp(synthetic_enemy(traits=frozenset({"alien"})), Magnification())
    with pytest.raises(UnsupportedMechanic, match="alien"):
        enemy_attack(synthetic_enemy(star=1), Magnification())


def test_bad_enemy_hit_index():
    with pytest.raises(InputError, match="hit_index 1"):
        enemy_attack(synthetic_enemy(), Magnification(), 1)


@pytest.mark.parametrize("name", ["demon", "float", "villain"])
def test_unknown_trait_name_is_an_input_error(name):
    # BCU's identifiers are not accepted; bc-calc uses bc-dataset's names (DECISIONS I4).
    with pytest.raises(InputError, match="unknown trait"):
        synthetic_enemy(traits=frozenset({name}))


def test_unknown_star_raises_for_enemy_stats():
    with pytest.raises(UnsupportedMechanic, match="Q22"):
        enemy_hp(synthetic_enemy(star=None), Magnification())
    with pytest.raises(UnsupportedMechanic, match="Q22"):
        enemy_attack(synthetic_enemy(star=None), Magnification())
