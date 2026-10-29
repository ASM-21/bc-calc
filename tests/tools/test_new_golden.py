"""tools/new_golden.py writes a schema-valid golden case (SYNTHETIC observation values)."""

from tests.corpus import load_file, validator
from tools import new_golden

ARGS = ["--dataset", "fixtures/bc-dataset-sample-en", "--unit", "0", "--form", "0",
        "--level", "10", "--attack-treasure", "300", "--health-treasure", "300",
        "--stat", "hp", "--value", "700", "--where", "SYNTHETIC test, not a real observation",
        "--game-version", "15.6.0", "--region", "en", "--observer", "SYNTHETIC",
        "--observed-on", "2026-10-29", "--evidence", "SYNTHETIC test"]


def test_writes_valid_case(tmp_path):
    assert new_golden.main([*ARGS, "--out-dir", str(tmp_path)]) == 0
    case = load_file(tmp_path / "G0001.yml")
    assert validator("golden_case.schema.json").is_valid(case)
    assert case["query"]["quantity"] == "cat_hp" and case["observed_value"] == 700
    assert new_golden.main([*ARGS, "--out-dir", str(tmp_path)]) == 0
    assert (tmp_path / "G0002.yml").exists()


def test_region_must_match(tmp_path, capsys):
    args = [a if a != "en" else "jp" for a in ARGS]
    assert new_golden.main([*args, "--out-dir", str(tmp_path)]) == 2
    assert "region en" in capsys.readouterr().err
