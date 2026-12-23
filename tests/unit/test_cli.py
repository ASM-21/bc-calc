"""The bc-calc command line: output, JSON, exit codes and error messages.

Uses the vendored real sample (fixtures/bc-dataset-sample-en/) and SYNTHETIC queries.
"""

from __future__ import annotations

import json

import pytest

from bc_calc import registry
from bc_calc.cli import EXIT_DATASET, EXIT_INPUT, EXIT_OK, EXIT_UNSUPPORTED, main
from tests.corpus import ROOT, validator

SAMPLE = str(ROOT / "fixtures" / "bc-dataset-sample-en")
CAT0 = ["--dataset", SAMPLE, "--unit", "0", "--form", "0", "--level", "10"]


def run(capsys, *argv: str) -> tuple[int, str, str]:
    code = main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def test_stats_table(capsys):
    code, out, _ = run(capsys, "stats", *CAT0)
    assert code == EXIT_OK
    assert "health           700  hp" in out
    assert "attack, hit 0     55  damage" in out
    assert "single-source" in out and "not a second source" in out  # D43
    assert "partial tables (a sample)" in out


def test_stats_json_is_a_valid_result_list(capsys):
    code, out, _ = run(capsys, "stats", *CAT0, "--json")
    assert code == EXIT_OK
    results = json.loads(out)
    check = validator("result.schema.json")
    for result in results:
        assert check.is_valid(result)
    assert [r["value"] for r in results] == [700, 55]
    assert all(r["status"] == "single-source" and not r["independence_unproven"] for r in results)
    assert results[0]["input_source"]["region"] == "en"


def test_print_query_is_a_valid_query(capsys):
    code, out, _ = run(capsys, "dps", *CAT0, "--enemy", "0",
                       "--animation-frames", "18", "--print-query")
    assert code == EXIT_OK
    query = json.loads(out)
    errors = list(validator("query.schema.json").iter_errors(query))
    assert not errors, errors[0].message
    assert query["enemy"]["star"] == 0 and query["enemy"]["abilities"] == []  # D57
    # The sample's _columns table is cut before the enemy columns, so no label shows here;
    # a full release labels enemies.star_code and enemy_abilities.ability too.


def test_explain_shows_steps(capsys):
    code, out, _ = run(capsys, "stats", *CAT0, "--explain")
    assert code == EXIT_OK
    assert "[level_multiplier]" in out and "[rule_truncate]" in out


def test_dps_reads_the_enemy_from_the_dataset(capsys):
    """D57: enemy 0 is in the sample above the cut of enemy_abilities (first row: enemy 32),
    and its star_code is 0, so no statement is needed."""
    code, out, err = run(capsys, "dps", *CAT0, "--enemy", "0", "--animation-frames", "18")
    assert code == EXIT_OK, err
    assert "Stated by the caller" not in out
    code, out, _ = run(capsys, "dps", *CAT0, "--enemy", "0", "--plain-enemy",
                       "--animation-frames", "18")
    assert code == EXIT_OK
    assert "Stated by the caller" not in out  # nothing left to state: the data says it


def test_dps_needs_timing(capsys):
    code, _, err = run(capsys, "dps", *CAT0, "--enemy-traits", "red")
    assert code == EXIT_UNSUPPORTED
    assert "animation" in err


def test_burst_with_trait_enemy(capsys):
    code, out, _ = run(capsys, "burst", "--dataset", SAMPLE, "--unit", "2", "--form", "0",
                       "--level", "20", "--enemy-traits", "red", "--json")
    assert code == EXIT_OK
    result = json.loads(out)
    assert any(s["formula_id"] == "strong_attack" for s in result["steps"])


@pytest.mark.parametrize(
    ("argv", "code", "text"),
    [
        (["stats", "--dataset", SAMPLE, "--unit", "0", "--form", "0", "--level", "21"],
         EXIT_INPUT, "above the maximum of 20"),
        (["stats", "--dataset", SAMPLE, "--unit", "0", "--form", "0"], EXIT_INPUT, "--level"),
        (["stats", "--dataset", "no/such/path", "--unit", "0", "--form", "0", "--level", "1"],
         EXIT_DATASET, "does not exist"),
        (["stats", "--unit", "0"], EXIT_INPUT, "--dataset"),
        (["stats", *CAT0, "--fruit", "red"], EXIT_INPUT, "TRAIT=N"),
        # These three crashed with a traceback or silently kept one value (health sweep,
        # 2026-12-23).
        (["burst", *CAT0, "--enemy-traits", "red", "--fruit", "red=,"], EXIT_INPUT,
         "takes one whole number"),
        (["burst", *CAT0, "--enemy-traits", "red", "--fruit", "red=10,20"], EXIT_INPUT,
         "takes one whole number"),
        (["burst", *CAT0, "--enemy-traits", "red", "--fruit", "red=10", "--fruit", "red=20"],
         EXIT_INPUT, "more than once"),
        (["stats", *CAT0, "--ability-hits", "3"], EXIT_INPUT, "hit(s) [3]"),
        (["burst", *CAT0, "--enemy-traits", "villain"], EXIT_INPUT, "unknown trait"),
        (["burst", *CAT0, "--plain-enemy"], EXIT_INPUT, "--plain-enemy goes with"),
        (["dps", *CAT0, "--enemy-traits", "red", "--interval", "30",
          "--animation-frames", "18"], EXIT_INPUT, "not both"),
        (["explain", "--query", "no-such-file.json"], EXIT_INPUT, "cannot read"),
    ],
)
def test_errors_are_plain(capsys, argv, code, text):
    got, _, err = run(capsys, *argv)
    assert got == code
    assert text in err
    assert err.startswith("bc-calc: ") and "Traceback" not in err


def test_explain_reads_a_query_file(capsys):
    code, out, _ = run(capsys, "explain", "--query",
                       str(ROOT / "fixtures" / "SYNTHETIC_cat_hp_query.json"))
    assert code == EXIT_OK
    assert out.startswith("cat_hp: 700 hp")


def test_query_option_on_stats(capsys, tmp_path):
    path = tmp_path / "q.json"
    path.write_text((ROOT / "fixtures" / "SYNTHETIC_cat_hp_query.json").read_text())
    code, out, _ = run(capsys, "stats", "--query", str(path))
    assert code == EXIT_OK and "700" in out


def test_formulas_lists_every_formula(capsys):
    code, out, _ = run(capsys, "formulas", "--json")
    assert code == EXIT_OK
    rows = json.loads(out)
    assert [f["id"] for f in rows] == list(registry.formulas())
    for f in rows:
        assert f["status"] in ("verified-in-game", "cross-checked", "single-source", "unverified")
        assert f["independence_unproven"] == (f["status_label"] == "cross-checked*")


def test_no_command_prints_help(capsys):
    code, out, _ = run(capsys)
    assert code == EXIT_INPUT and "usage: bc-calc" in out


@pytest.mark.parametrize("command", ["stats", "dps", "burst", "explain", "formulas"])
def test_help_has_two_examples(capsys, command):
    with pytest.raises(SystemExit) as info:
        main([command, "--help"])
    out = capsys.readouterr().out
    assert info.value.code == 0
    examples = out.split("examples:", 1)[1]
    assert sum(1 for line in examples.splitlines() if line.startswith("  bc-calc ")) >= 2


def test_fruit_treasure_is_shown_when_an_enemy_is_involved(capsys):
    """Fruit changes Strong Against damage (x1.5 to x1.8), and its default (0) differs
    from the attack and health default (300), so the header must show it."""
    unit6 = ["--dataset", SAMPLE, "--unit", "6", "--form", "0", "--level", "20",
             "--enemy-traits", "red"]
    code, out, _ = run(capsys, "burst", *unit6)
    assert code == EXIT_OK
    assert "treasures attack 300, health 300, fruit 0 for every trait" in out
    assert "3240" in out
    code, out, _ = run(capsys, "burst", *unit6, "--fruit", "red=300")
    assert code == EXIT_OK
    assert "treasures attack 300, health 300, fruit red 300" in out
    assert "3888" in out
    code, out, _ = run(capsys, "stats", *CAT0)
    assert "fruit" not in out.splitlines()[0]


def _help_examples() -> list[str]:
    """Every example command from every --help text, continuation lines joined."""
    from bc_calc import cli

    commands = []
    for text in (cli.STATS_EXAMPLES, cli.DPS_EXAMPLES, cli.BURST_EXAMPLES,
                 cli.EXPLAIN_EXAMPLES, cli.FORMULAS_EXAMPLES):
        joined = text.replace("\\\n", " ")
        commands += [line.strip() for line in joined.splitlines()
                     if line.strip().startswith("bc-calc ")]
    return commands


def test_every_help_example_runs(capsys, monkeypatch, tmp_path):
    """The --help examples are meant to be copied and pasted, so each must exit 0.

    Run from the repo root, in order, so that the burst --print-query example
    writes the my-query.json that the explain example reads.
    """
    import shlex

    monkeypatch.chdir(ROOT)
    commands = _help_examples()
    assert len(commands) >= 10
    for command in commands:
        words = shlex.split(command)[1:]
        target = None
        if ">" in words:
            target = tmp_path / words[words.index(">") + 1]
            words = words[: words.index(">")]
        words = [str(tmp_path / w) if w == "my-query.json" else w for w in words]
        code, out, err = run(capsys, *words)
        assert code == EXIT_OK, f"--help example failed: {command}\n{err}"
        if target is not None:
            target.write_text(out, encoding="utf-8")


def test_stats_header_names_the_unit_by_id_and_form(capsys):
    # docs/CROSSCHECK_BCU.md tells BCU cross-checkers what the header shows.
    code, out, _ = run(capsys, "stats", *CAT0)
    assert code == EXIT_OK
    assert out.splitlines()[0].startswith("unit 0 form 0: level 10")


def test_missing_unit_in_a_sample_says_so_once(capsys):
    code, _, err = run(capsys, "stats", "--dataset", SAMPLE, "--unit", "999", "--form", "0",
                       "--level", "1")
    assert code == EXIT_INPUT
    assert err.count("partial sample") == 1
    assert "may exist in the full release" in err


def test_an_exact_half_is_answered_by_rounding_up_when_readings_agree(capsys):
    # The README FAQ: bc-calc refuses at a .5 boundary only where the readings
    # disagree. Unit 2 form 0 at level 61: 25 x 12.9 = 322.5 exactly, all three
    # readings round it to 323, so bc-calc answers 807 (323 x 2.5 = 807.5, truncated).
    code, out, _ = run(capsys, "stats", "--dataset", SAMPLE, "--unit", "2", "--form", "0",
                       "--level", "20", "--plus", "41", "--explain")
    assert code == EXIT_OK
    assert "product = 322.5 -> 323" in out
    assert "cat_attack: 807 damage" in out


def test_enemy_refusals_do_not_say_bc_dataset_lacks_what_it_publishes(capsys):
    """Delta audit (docs/AUDIT.md): bc-dataset publishes enemy abilities and star_code from
    b584f08. Since D57 bc-calc reads them; a refusal for an unknown star or ability must say
    that the dataset could not give it here, not that bc-dataset never publishes it."""
    from bc_calc.enemy import check_supported
    from bc_calc.errors import UnsupportedMechanic
    from bc_calc.model import Enemy, Magnification

    enemy = Enemy(hp=100, hit_attacks=(1,), traits=frozenset(), abilities=frozenset(), star=None)
    with pytest.raises(UnsupportedMechanic) as exc:
        check_supported(enemy, Magnification())
    assert "does not publish" not in str(exc.value) and "D57" in str(exc.value)


def test_plain_enemy_refuses_to_contradict_the_dataset(capsys, tmp_path):
    """D57: --plain-enemy cannot override what the release says about the enemy."""
    import shutil

    ds = tmp_path / "ds"
    shutil.copytree(SAMPLE, ds)
    path = ds / "enemies.csv"
    lines = path.read_text(encoding="utf-8").splitlines()
    header = lines[0].split(",")
    star = header.index("star_code")
    cells = lines[1].split(",")
    cells[star] = "1"
    lines[1] = ",".join(cells)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    argv = ["dps", "--dataset", str(ds), "--unit", "0", "--form", "0", "--level", "10",
            "--enemy", "0", "--animation-frames", "18"]
    code, _, err = run(capsys, *argv)
    assert code == EXIT_OK, err  # a star changes the enemy's own stats, not damage taken
    code, _, err = run(capsys, *argv, "--plain-enemy")
    assert code == EXIT_INPUT and "star_code 1" in err


# The BCData credit in CLI output (docs/DECISIONS.md D55) ---------------------------------

def _flat(text: str) -> str:
    """Help text is wrapped to the terminal; compare with whitespace collapsed."""
    return " ".join(text.split())


@pytest.mark.parametrize("argv", [["--help"], ["stats", "--help"], ["dps", "--help"],
                                  ["burst", "--help"], ["explain", "--help"],
                                  ["formulas", "--help"]])
def test_every_help_carries_the_bcdata_credit(capsys, argv):
    from bc_calc.dataset import BCDATA_CREDIT

    with pytest.raises(SystemExit) as stop:
        main(argv)
    assert stop.value.code == 0
    assert BCDATA_CREDIT in _flat(capsys.readouterr().out)


def test_version_prints_the_version_and_the_bcdata_credit(capsys):
    from bc_calc import __version__
    from bc_calc.dataset import BCDATA_CREDIT

    with pytest.raises(SystemExit) as stop:
        main(["--version"])
    assert stop.value.code == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == f"bc-calc {__version__}"
    assert BCDATA_CREDIT in lines[1]


def test_json_results_and_printed_queries_carry_the_bcdata_credit(capsys):
    from bc_calc.dataset import BCDATA_CREDIT

    code, out, _ = run(capsys, "stats", *CAT0, "--json")
    assert code == EXIT_OK
    for result in json.loads(out):
        assert result["input_source"]["data_credit"] == BCDATA_CREDIT
        assert validator("result.schema.json").is_valid(result)
    code, out, _ = run(capsys, "stats", *CAT0, "--print-query")
    assert code == EXIT_OK
    query = json.loads(out)
    assert query["input_source"]["data_credit"] == BCDATA_CREDIT
    assert validator("query.schema.json").is_valid(query)


def test_text_results_keep_the_short_input_line(capsys):
    """D55: plain text results name BCData in the input line; the full credit is not repeated."""
    from bc_calc.dataset import BCDATA_CREDIT

    code, out, _ = run(capsys, "stats", *CAT0)
    assert code == EXIT_OK
    assert BCDATA_CREDIT not in _flat(out)
    line = next(x for x in out.splitlines() if x.startswith("input: "))
    assert "upstream BCData (fieryhenry), Forgejo at " in line


def test_a_result_from_an_older_query_file_still_carries_the_credit():
    """A query saved before query schema 1.2.0 has no data_credit; its JSON result has it."""
    from bc_calc.dataset import BCDATA_CREDIT, Dataset
    from bc_calc.query import evaluate

    source = Dataset.open(SAMPLE).input_source()
    del source["data_credit"]
    query = {"schema_version": "1.1.0", "quantity": "cat_hp", "cat": Dataset.open(SAMPLE).cat(0, 0),
             "levels": {"base": 10, "plus": 0}, "treasures": {"attack": 300, "health": 300},
             "input_source": source}
    data = evaluate(query).to_dict()
    assert data["input_source"]["data_credit"] == BCDATA_CREDIT
    assert validator("result.schema.json").is_valid(data)
