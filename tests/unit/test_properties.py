"""Property tests over grids of inputs (spec section 8). Fixed grids, no randomness.

Readings that disagree raise ReadingsDisagree; those points are skipped, since
they have no value to compare.
"""

from __future__ import annotations

import itertools

from bc_calc import damage, stats
from bc_calc.errors import ReadingsDisagree
from bc_calc.model import Levels, Treasures
from tests.unit.helpers import ability, matchup, synthetic_cat, synthetic_enemy

GROWTHS = [
    (20, 20, 20, 20, 20, 20) + (10,) * 14,
    (20, 20, 20) + (10,) * 17,
    (20, 20, 20, 20, 20, 20, 10, 10) + (5,) * 12,
]


def _value(fn, *args):
    try:
        return fn(*args).value
    except ReadingsDisagree:
        return None


def test_stats_never_decrease_with_level():
    for growth, base, t in itertools.product(GROWTHS, (1, 7, 100, 3900), (0, 150, 300)):
        cat = synthetic_cat(hp=base, growth_pct=growth)
        last = 0
        for level in range(1, 201):
            value = _value(stats.cat_hp, cat, Levels(level), Treasures(t, t))
            if value is None:
                continue
            assert value >= last, (growth, base, t, level)
            last = value


def test_stats_never_decrease_with_treasure_and_are_never_negative():
    for growth, base, level in itertools.product(GROWTHS, (1, 8, 5000), (1, 30, 130)):
        cat = synthetic_cat(hp=base, growth_pct=growth)
        last = 0
        for t in range(0, 301, 10):
            value = _value(stats.cat_hp, cat, Levels(level), Treasures(t, t))
            if value is None:
                continue
            assert value >= last >= 0
            last = value


def test_trait_multipliers_never_lower_damage_and_more_fruit_never_hurts():
    for name in ("strong_against", "massive_damage", "insane_damage"):
        last = 0
        for fruit in range(0, 301, 25):
            cat = synthetic_cat(target_traits=frozenset({"red"}), abilities=(ability(name),))
            m = matchup(cat, synthetic_enemy(traits=frozenset({"red"})), fruit={"red": fruit})
            value = damage.hit_damage(m).value
            assert value >= 70 and value >= last
            last = value


def test_defensive_abilities_never_raise_damage_taken():
    for name in ("strong_against", "resistant", "insanely_tough"):
        for fruit in (0, 300):
            cat = synthetic_cat(target_traits=frozenset({"red"}), abilities=(ability(name),))
            m = matchup(cat, synthetic_enemy(traits=frozenset({"red"})), fruit={"red": fruit})
            value = _value(damage.damage_taken, m)
            assert value is None or 0 <= value <= 100


def test_expected_value_lies_between_guaranteed_and_all_critical():
    for chance in (1, 5, 50, 99):
        cat = synthetic_cat(abilities=(ability("critical", chance),))
        result = damage.burst(matchup(cat))
        assert result.expected is not None
        assert result.value <= result.expected.value <= 2 * result.value
