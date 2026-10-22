"""Integer rules and arithmetic readings.

The game's own arithmetic precision is unknown (docs/OPEN_QUESTIONS.md Q9).
The two sourced implementations differ: Battle Cats Ultimate (BCU) works in
32-bit floats, battlecatsinfo in 64-bit doubles. bc-calc computes every
integer step under each sourced reading, plus exact arithmetic (what a person
gets by hand from the explanation), and answers only when all of them give the
same integer. Otherwise it raises ReadingsDisagree.

Rules (one function each, formula ids in formulas.json):
- round_half_up:   rule_round_half_up    (Java Math.round and JavaScript Math.round)
- truncate:        rule_truncate         (Java (int) cast and JavaScript ~~)
"""

from __future__ import annotations

import math
import struct
from collections.abc import Mapping
from fractions import Fraction

from bc_calc.errors import InputError, ReadingsDisagree

INT32_MAX = 2**31 - 1
JS_EPSILON = 2.0**-52  # JavaScript Number.EPSILON


def round_half_up(x: Fraction | float | int) -> int:
    """Nearest integer, halves go up (toward positive infinity).

    This is how Java's Math.round and JavaScript's Math.round treat the exact
    value they are given.
    """
    return math.floor(Fraction(x) + Fraction(1, 2))


def truncate(x: Fraction | float | int) -> int:
    """Drop the fractional part, toward zero (Java (int) cast, JavaScript ~~)."""
    value = Fraction(x)
    if abs(value) > INT32_MAX:
        raise InputError(
            f"a value of {float(value):.6g} is beyond what the game's 32-bit integers hold; "
            "bc-calc does not guess how such values behave. Check the inputs."
        )
    return math.trunc(value)


# 32-bit float arithmetic, as Java float does it. Each operation is done in
# double and rounded once to float32, which gives the exact float32 result for
# + - * / (double has more than twice float's precision plus two bits).


def f32(x: float | int) -> float:
    """Round to the nearest 32-bit float."""
    return struct.unpack("f", struct.pack("f", float(x)))[0]


def f32_mul(a: float | int, b: float | int) -> float:
    return f32(f32(a) * f32(b))


def f32_add(a: float | int, b: float | int) -> float:
    return f32(f32(a) + f32(b))


def f32_sub(a: float | int, b: float | int) -> float:
    return f32(f32(a) - f32(b))


def f32_div(a: float | int, b: float | int) -> float:
    return f32(f32(a) / f32(b))


def js_round_eps(x: float) -> int:
    """battlecatsinfo's round(): Math.round(x + Number.EPSILON), in doubles."""
    return round_half_up(x + JS_EPSILON)


def agree(what: str, readings: Mapping[str, int], question: str) -> int:
    """Return the common value of all readings, or raise ReadingsDisagree."""
    values = set(readings.values())
    if len(values) != 1:
        raise ReadingsDisagree(what, readings, question)
    return values.pop()


def readings_note(readings: Mapping[str, int]) -> str:
    return "readings agree: " + ", ".join(readings)
