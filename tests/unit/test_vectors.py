"""Run the language-neutral vectors through bc-calc itself, the loop docs/PORTING.md shows."""

from __future__ import annotations

import json

from bc_calc.errors import BcCalcError
from bc_calc.query import evaluate
from tests.corpus import ROOT


def test_every_vector_passes():
    data = json.loads((ROOT / "tests" / "vectors" / "vectors.json").read_text(encoding="utf-8"))
    assert data["cases"]
    for case in data["cases"]:
        try:
            got, err = evaluate(case["query"]).to_dict()["value"], None
        except BcCalcError as exc:
            got, err = None, type(exc).__name__
        if case["expected_error"] is not None:
            assert err == case["expected_error"], case["case_id"]
        else:
            assert err is None and abs(got - case["expected_value"]) < 1e-9, case["case_id"]
