"""The tier loader validates every case file and refuses bad ones."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.corpus import load_tier

QUERY = {"schema_version": "1.0.0", "quantity": "cat_hp"}

GOLDEN = """\
schema_version: "1.0.0"
case_id: G0001
query:
  schema_version: "1.0.0"
  quantity: cat_hp
observed_value: 700
where_seen: SYNTHETIC test case, not an observation
game_version: 15.6.0
region: en
observer: SYNTHETIC
observed_on: 2026-10-22
evidence: SYNTHETIC
issue_url: null
"""


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_empty_tiers_load_as_empty(tmp_path: Path):
    for tier in ("golden", "reference", "regression"):
        assert load_tier(tier, tmp_path) == []


def test_valid_golden_case_loads_with_date_as_string(tmp_path: Path):
    _write(tmp_path, "golden/G0001.yml", GOLDEN)
    (case,) = load_tier("golden", tmp_path)
    assert case.case_id == "G0001"
    assert case.expected_value == 700
    assert case.data["observed_on"] == "2026-10-22"


def test_golden_case_missing_a_field_is_refused(tmp_path: Path):
    _write(tmp_path, "golden/G0001.yml", GOLDEN.replace("region: en\n", ""))
    with pytest.raises(ValueError, match="region"):
        load_tier("golden", tmp_path)


def test_duplicate_case_ids_are_refused(tmp_path: Path):
    _write(tmp_path, "golden/G0001.yml", GOLDEN)
    _write(tmp_path, "golden/G0001_copy.yml", GOLDEN)
    with pytest.raises(ValueError, match="duplicate"):
        load_tier("golden", tmp_path)


def test_regression_case_must_say_regression_only(tmp_path: Path):
    case = {
        "schema_version": "1.0.0",
        "case_id": "X0001",
        "query": QUERY,
        "recorded_value": 700,
        "recorded_error": None,
        "bc_calc_version": "0.1.0",
        "recorded_on": "2026-10-22",
        "regression_only": False,
    }
    _write(tmp_path, "regression/X0001.json", json.dumps(case))
    with pytest.raises(ValueError, match="regression_only"):
        load_tier("regression", tmp_path)
