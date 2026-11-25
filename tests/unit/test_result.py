"""Result plumbing: exact number display, JSON conversion and the result schema."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from bc_calc.errors import InputError, ReadingsDisagree, UnsupportedMechanic
from bc_calc.query import evaluate
from bc_calc.result import exact_text, json_number
from tests.corpus import validator

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (7, "7"),
        (Fraction(14, 5), "2.8"),
        (Fraction(-1, 8), "-0.125"),
        (Fraction(6, 1), "6"),
        (Fraction(1, 7), "1/7 (about 0.142857)"),
    ],
)
def test_exact_text(value, text):
    assert exact_text(value) == text


def test_json_number_keeps_integers_and_converts_fractions():
    assert json_number(Fraction(10, 2)) == 5
    assert isinstance(json_number(Fraction(10, 2)), int)
    assert json_number(Fraction(1, 4)) == 0.25
    assert json_number({"a": [Fraction(3, 2)]}) == {"a": [1.5]}


def test_readings_disagree_is_an_unsupported_mechanic_with_a_plain_message():
    err = ReadingsDisagree("enemy health", {"BCU": 10, "battlecatsinfo": 11}, "Q4")
    assert isinstance(err, UnsupportedMechanic)
    text = str(err)
    assert "BCU: 10" in text and "battlecatsinfo: 11" in text and "Q4" in text
    assert "What to do" in text


def test_query_with_wrong_schema_version_is_an_input_error():
    with pytest.raises(InputError, match="schema_version"):
        evaluate({"schema_version": "0.0.1", "quantity": "cat_hp"})


def test_query_with_unknown_quantity_is_an_input_error():
    with pytest.raises(InputError, match="unknown quantity"):
        evaluate({"schema_version": "1.0.0", "quantity": "cat_speed"})


def test_synthetic_fixtures_match_the_query_schema():
    check = validator("query.schema.json")
    paths = sorted((ROOT / "fixtures").glob("SYNTHETIC_*.json"))
    assert paths
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert not list(check.iter_errors(data)), path.name


def test_json_carries_unproven_independence():
    """MA1 (docs/AUDIT.md): status keeps the four A3 values; the asterisk is its own field."""
    # Since D43 every full calculation also uses a single-source formula (level_total), so a
    # cross-checked* result is built from cross-checked* steps directly.
    from bc_calc.result import Result, Step

    steps = (Step("Cat health", "cat_hp", {"hp": 700}, 700),
             Step("Critical hit", "critical_hit", {"damage": 1}, 2))
    result = Result("cat_hp", 700, "hp", steps)
    data = result.to_dict()
    assert data["status"] == "cross-checked"
    assert data["independence_unproven"] is True
    assert result.status_label == "cross-checked*"
    # independence_unproven came in with result schema 1.1.0 and stays (1.2.0 adds data_credit).
    assert tuple(int(x) for x in data["schema_version"].split(".")) >= (1, 1, 0)
    assert validator("result.schema.json").is_valid(data)


def test_independence_flag_is_false_below_cross_checked():
    query = json.loads((ROOT / "fixtures" / "SYNTHETIC_cat_hp_query.json").read_text())
    query.update(quantity="dps", enemy={"hp": 1, "hits": [{"attack": 0}], "traits": [],
                                        "abilities": []})
    query["cat"]["attack_interval_frames"] = 37
    data = evaluate(query).to_dict()
    assert data["status"] == "single-source" and data["independence_unproven"] is False


def test_readme_library_example_runs_with_the_current_query_version(monkeypatch, capsys):
    """Delta audit (docs/AUDIT.md): the README's Python example used query schema 1.0.0 after
    1.1.0 shipped, and no test ran it. It is run here on the shipped sample."""
    import re

    from bc_calc.dataset import Dataset
    from bc_calc.query import QUERY_SCHEMA_VERSION

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    block = next(b for b in re.findall(r"```python\n(.*?)```", readme, re.S) if "evaluate(" in b)
    assert f'"schema_version": "{QUERY_SCHEMA_VERSION}"' in block
    sample = ROOT / "fixtures" / "bc-dataset-sample-en"
    real_open = Dataset.open
    monkeypatch.setattr(Dataset, "open", staticmethod(lambda _path: real_open(sample)))
    exec(compile(block, "README.md", "exec"), {})  # noqa: S102 (the repo's own README example)
    assert "cat_hp: 700 hp" in capsys.readouterr().out
