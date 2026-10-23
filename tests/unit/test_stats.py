"""Level multiplier and cat stats (formulas level_total, level_multiplier, treasure_factor,
cat_hp, cat_attack). Numbers here are SYNTHETIC hand-checkable inputs; real-data
agreement is in tests/reference/."""

from __future__ import annotations

from fractions import Fraction

import pytest

from bc_calc import stats
from bc_calc.errors import InputError, ReadingsDisagree
from bc_calc.model import CatHit, Levels, Treasures
from tests.unit.helpers import SYNTHETIC_GROWTH, synthetic_cat


@pytest.mark.parametrize(
    ("level", "expected"),
    [(1, Fraction(1)), (2, Fraction(6, 5)), (10, Fraction(14, 5)), (60, Fraction(64, 5)),
     (61, Fraction(129, 10)), (130, Fraction(99, 5))],
)
def test_level_multiplier_by_hand(level, expected):
    # 0.8 + 0.2 per level up to 60, then 0.1 per level.
    assert stats.level_multiplier(synthetic_cat(), Levels(level)).value == expected


def test_plus_levels_add_to_base_levels():
    cat = synthetic_cat()
    a = stats.level_multiplier(cat, Levels(30, 10)).value
    b = stats.level_multiplier(cat, Levels(40, 0)).value
    assert a == b


def test_level_multiplier_raises_when_first_growth_value_is_not_20():
    cat = synthetic_cat(growth_pct=(10,) + SYNTHETIC_GROWTH[1:])
    with pytest.raises(ReadingsDisagree, match="Q8"):
        stats.level_multiplier(cat, Levels(5))


def test_three_readings_agree_on_the_level_multiplier_for_the_synthetic_row():
    for level in range(1, 201):
        exact = stats.level_multiplier_exact_bcu(SYNTHETIC_GROWTH, level)
        assert exact == stats.level_multiplier_exact_bcinfo(SYNTHETIC_GROWTH, level)
        assert abs(stats.level_multiplier_f32_bcu(SYNTHETIC_GROWTH, level) - float(exact)) < 1e-4
        assert abs(stats.level_multiplier_f64_bcinfo(SYNTHETIC_GROWTH, level) - float(exact)) < 1e-9


def test_cat_hp_and_attack_by_hand():
    cat = synthetic_cat()
    # hp: round(100 * 2.8) = 280; truncate(280 * 2.5) = 700.
    assert stats.cat_hp(cat, Levels(10), Treasures(300, 300)).value == 700
    # attack: round(10 * 2.8) = 28; truncate(28 * 2.5) = 70.
    assert stats.cat_attack(cat, Levels(10), Treasures(300, 300)).value == 70
    # treasure 0: factor 1.
    assert stats.cat_hp(cat, Levels(10), Treasures(0, 0)).value == 280


def test_round_then_truncate_order_matters_and_is_followed():
    # base 7 at level 2: 7 * 1.2 = 8.4 -> 8; 8 * (1 + 1/200) = 8.04 -> 8.
    cat = synthetic_cat(hp=7)
    assert stats.cat_hp(cat, Levels(2), Treasures(0, 1)).value == 8
    # base 5 at level 4: 5 * 1.6 = 8 exactly; treasure 150: 8 * 1.75 = 14.
    cat = synthetic_cat(hp=5)
    assert stats.cat_hp(cat, Levels(4), Treasures(0, 150)).value == 14
    # base 3 at level 2: 3 * 1.2 = 3.6 -> 4 (a truncate-first reading would give 3).
    cat = synthetic_cat(hp=3)
    assert stats.cat_hp(cat, Levels(2), Treasures(0, 0)).value == 4


def test_half_way_values_round_up_when_every_reading_agrees():
    # base 5 at level 61: 5 * 12.9 = 64.5 exactly, and every reading rounds it up to 65.
    cat = synthetic_cat(hp=5)
    result = stats.cat_hp(cat, Levels(61), Treasures(0, 0))
    assert result.value == 65


def test_precision_disagreement_raises_instead_of_guessing():
    # base 5 at level 103: 5 * 17.1 = 85.5 exactly, but BCU's 32-bit multiplier is a hair
    # under 17.1, so BCU gets 85 while exact arithmetic and battlecatsinfo get 86.
    cat = synthetic_cat(hp=5)
    with pytest.raises(ReadingsDisagree) as info:
        stats.cat_hp(cat, Levels(103), Treasures(0, 0))
    assert info.value.readings == {"exact": 86, "BCU 32-bit": 85, "battlecatsinfo 64-bit": 86}
    assert info.value.question == "Q9"


def test_level_above_unit_maximum_names_the_maximum_and_its_source():
    cat = synthetic_cat(max_level=50, max_plus_level=70)
    with pytest.raises(InputError, match="above the maximum of 50.*unitbuy.csv"):
        stats.cat_hp(cat, Levels(51), Treasures(300, 300))
    with pytest.raises(InputError, match="plus level 71 is above the maximum of 70"):
        stats.cat_hp(cat, Levels(50, 71), Treasures(300, 300))


def test_level_beyond_growth_data_is_refused():
    with pytest.raises(InputError, match="200"):
        stats.cat_hp(synthetic_cat(), Levels(150, 51), Treasures(300, 300))


def test_missing_growth_is_an_input_error():
    with pytest.raises(InputError, match="growth"):
        stats.cat_hp(synthetic_cat(growth_pct=None), Levels(1), Treasures(300, 300))


def test_cat_attack_of_each_hit_and_bad_hit_index():
    cat = synthetic_cat(hits=(CatHit(10, 5), CatHit(20, 10)))
    values = [r.value for r in stats.cat_attacks(cat, Levels(10), Treasures(300, 300))]
    assert values == [70, 140]
    with pytest.raises(InputError, match="hit_index 2 does not exist"):
        stats.cat_attack(cat, Levels(10), Treasures(300, 300), 2)


def test_steps_reproduce_the_answer_by_hand():
    result = stats.cat_hp(synthetic_cat(), Levels(10), Treasures(300, 300))
    by_id = {s.formula_id: s for s in result.steps}
    m = by_id["level_multiplier"].output
    scaled = by_id["rule_round_half_up"].output
    factor = by_id["treasure_factor"].output
    assert scaled == round(100 * m)
    assert by_id["rule_truncate"].output == int(scaled * factor) == result.value
    assert "readings agree" in by_id["rule_truncate"].note
