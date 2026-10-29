"""tools/compare_reference.py on SYNTHETIC rows (plumbing only, not BCU output)."""

from tools import compare_reference

SAMPLE = "fixtures/bc-dataset-sample-en"
ROWS = "tests/tools/fixtures/SYNTHETIC_bcu_values.csv"


def test_compare_reports_same_different_and_refused(capsys):
    code = compare_reference.main(["--dataset", SAMPLE, ROWS])
    out = capsys.readouterr().out
    assert code == 1
    assert "BCU 700, bc-calc 700: same" in out
    assert "BCU 54, bc-calc 55: DIFFERENT" in out
    assert "refused or bad row" in out
    assert "3 row(s), 1 different" in out


def test_template_has_every_column(tmp_path, capsys):
    assert compare_reference.main(["--dataset", SAMPLE,
                                   "docs/CROSSCHECK_BCU_TEMPLATE.csv"]) == 0
    bad = tmp_path / "bad.csv"
    bad.write_text("unit_id,form\n0,0\n", encoding="utf-8")
    assert compare_reference.main(["--dataset", SAMPLE, str(bad)]) == 2
