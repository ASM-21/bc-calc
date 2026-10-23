"""Runs every golden, reference and regression case through bc_calc.query.evaluate.

Golden cases are the only evidence about the game. Reference cases show agreement
with another implementation. Regression cases only detect drift.
"""

from __future__ import annotations

import math

import pytest

from bc_calc.errors import BcCalcError
from bc_calc.query import evaluate
from tests.corpus import TIERS, Case, counts, load_tier

ALL_CASES = [case for tier in TIERS for case in load_tier(tier)]


def _same(actual: float, expected: float) -> bool:
    if isinstance(actual, int) and isinstance(expected, int):
        return actual == expected
    return math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12)


def test_every_tier_loads_and_validates():
    found = counts()
    assert set(found) == {"golden", "reference", "wiki", "regression"}
    assert all(n >= 0 for n in found.values())


@pytest.mark.parametrize("case", ALL_CASES, ids=lambda c: f"{c.tier}-{c.case_id}")
def test_case(case: Case):
    expected_error = case.expected_error
    if expected_error is not None:
        with pytest.raises(BcCalcError) as info:
            evaluate(case.query)
        assert type(info.value).__name__ == expected_error
        return
    result = evaluate(case.query)
    value = result.to_dict()["value"]
    assert _same(value, case.expected_value), (
        f"{case.tier} case {case.case_id} ({case.path.name}): bc-calc gives {value}, "
        f"the case says {case.expected_value}.\n{result.explain()}"
    )
