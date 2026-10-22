"""One test group per rounding rule and per arithmetic reading (spec section 5)."""

from __future__ import annotations

from fractions import Fraction

import pytest

from bc_calc.errors import InputError, ReadingsDisagree
from bc_calc.rounding import (
    agree,
    f32,
    f32_add,
    f32_mul,
    js_round_eps,
    round_half_up,
    truncate,
)


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (Fraction(5, 2), 3),
        (Fraction(7, 2), 4),
        (Fraction(249999, 100000), 2),
        (Fraction(-1, 2), 0),
        (Fraction(-3, 2), -1),
        (0, 0),
        (Fraction(272, 5), 54),  # 54.4
    ],
)
def test_round_half_up_sends_halves_up(x, expected):
    assert round_half_up(x) == expected


def test_round_half_up_uses_the_exact_value_of_a_float():
    # 0.5 - 2**-54 is just below a half, so it rounds down even though it prints as 0.5.
    assert round_half_up(0.5 - 2.0**-54) == 0
    assert round_half_up(0.5) == 1


@pytest.mark.parametrize(
    ("x", "expected"),
    [(Fraction(29, 10), 2), (Fraction(-29, 10), -2), (Fraction(5, 1), 5), (Fraction(1, 3), 0)],
)
def test_truncate_goes_toward_zero(x, expected):
    assert truncate(x) == expected


def test_truncate_refuses_values_beyond_32_bit_integers():
    with pytest.raises(InputError, match="32-bit"):
        truncate(2**31)


def test_f32_rounds_to_the_nearest_32_bit_float():
    assert f32(0.1) == 0.10000000149011612
    assert f32(1.0) == 1.0
    # 32-bit arithmetic loses what 64-bit keeps: 1 + 2**-30 is 1 in float32.
    assert f32_add(1.0, 2.0**-30) == 1.0
    assert f32_mul(3, f32(0.1)) == f32(0.30000000447034836)


def test_js_round_eps_adds_number_epsilon_first():
    # Two ulps below 2.5 stays below 2.5 after adding 2**-52, so it rounds to 2.
    assert js_round_eps(2.5 - 2.0**-50) == 2
    # One ulp below 2.5 plus 2**-52 lands on a tie, which IEEE rounds to 2.5: 3.
    assert js_round_eps(2.5 - 2.0**-51) == 3
    assert js_round_eps(2.5) == 3
    # EPSILON lifts a value one ulp below a half at small magnitudes.
    assert js_round_eps(0.49999999999999994) == 1


def test_agree_returns_the_common_value():
    assert agree("x", {"a": 3, "b": 3}, "Q9") == 3


def test_agree_raises_readings_disagree_naming_each_reading():
    with pytest.raises(ReadingsDisagree) as info:
        agree("x", {"a": 3, "b": 4}, "Q9")
    assert info.value.readings == {"a": 3, "b": 4}
    assert info.value.question == "Q9"
