"""The bc-dataset loader.

Real data: fixtures/bc-dataset-sample-en/, a vendored copy of bc-dataset's committed
samples (PROVENANCE.json there). The values asserted below are what that file holds;
they test the loader's mapping, not the game.

Tests marked dev_zip read a full bc-dataset release zip named by the environment
variable BC_DATASET_RELEASE_ZIP and are skipped without it (docs/DECISIONS.md D32).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import shutil
import zipfile
from pathlib import Path

import pytest

from bc_calc.dataset import CAT_COLUMNS, ENEMY_COLUMNS, Dataset, DatasetError
from bc_calc.errors import InputError, UnsupportedMechanic
from bc_calc.model import CatForm, Enemy
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate
from tests.corpus import ROOT, validator

SAMPLE = ROOT / "fixtures" / "bc-dataset-sample-en"


def test_fixture_matches_its_provenance():
    prov = json.loads((SAMPLE / "PROVENANCE.json").read_text(encoding="utf-8"))
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(SAMPLE.glob("*.csv"))}
    assert files == prov["files_sha256"]


LATEST = json.loads((ROOT / "docs" / "inputs" / "bc-dataset" / "LATEST.json")
                    .read_text(encoding="utf-8"))


def test_open_sample_folder():
    """The sample is the en build named in the inputs' LATEST.json (tools/vendor_sample.py)."""
    ds = Dataset.open(SAMPLE)
    want = (LATEST["regions"]["en"]["game_version"], LATEST["schema_version"])
    assert (ds.region, ds.game_version, ds.schema_version) == ("en", *want)
    assert ds.partial is True  # 20 rows, while _versions lists the full tables
    assert ds.origin == "bc-dataset-sample-en"


def test_cat_block_maps_columns():
    cat = Dataset.open(SAMPLE).cat(0, 0)
    assert cat["hp"] == 100
    assert cat["hits"] == [{"attack": 8, "foreswing_frames": 8, "abilities_apply": None}]
    assert cat["time_between_attacks_frames"] == 30
    assert cat["growth_pct"][:7] == [20, 20, 20, 20, 20, 20, 10]
    assert len(cat["growth_pct"]) == 20
    assert (cat["max_level"], cat["max_plus_level"]) == (20, 90)
    assert cat["attack_animation_frames"] is None  # not published (Q3)
    CatForm.from_dict(cat)  # valid for the model


def test_target_traits_and_abilities():
    cat = Dataset.open(SAMPLE).cat(2, 0)
    assert cat["target_traits"] == ["red"]
    assert cat["abilities"] == [{"name": "strong_against", "chance_pct": None}]


def test_enemy_block_reads_star_and_abilities():
    """D57: star from enemies.star_code; abilities from enemy_abilities. The sample is cut
    from the top of each table, in enemy_id order: its enemy_abilities rows start at enemy 32
    and end at enemy 83, so enemies below 83 have known abilities (none below 32)."""
    ds = Dataset.open(SAMPLE)
    enemy = ds.enemy(0)
    assert enemy["hp"] == 90 and enemy["hits"] == [{"attack": 8}]
    assert enemy["traits"] == ["traitless"]
    assert enemy["star"] == 0 and enemy["abilities"] == []
    assert Enemy.from_dict(enemy).abilities == frozenset()
    assert ds.enemy_abilities(34) == ["base_destroyer", "wave"]
    assert ds.enemy_abilities(33) == []
    assert ds.enemy_abilities(83) is None  # the last ID: its rows may be cut
    assert ds.enemy_abilities(500) is None  # past the cut


def test_enemy_unknowns_stay_null_without_the_tables(tmp_path):
    ds = _copy(tmp_path)
    (ds / "enemy_abilities.csv").unlink()
    _rewrite(ds / "enemies.csv", lambda rows: [r[:-1] for r in rows])  # drop star_code
    enemy = Dataset.open(ds).enemy(0)
    assert enemy["star"] is None and enemy["abilities"] is None  # Q22, Q23


def test_partial_enemy_abilities_out_of_order_answers_nothing(tmp_path):
    ds = _copy(tmp_path)
    _rewrite(ds / "enemy_abilities.csv", lambda rows: [rows[0], *reversed(rows[1:])])
    assert Dataset.open(ds).enemy_abilities(0) is None


def test_missing_ids_are_input_errors():
    ds = Dataset.open(SAMPLE)
    with pytest.raises(InputError, match="partial sample"):
        ds.cat(19, 0)  # unit 19 is in units but its stats rows are not in the sample
    with pytest.raises(InputError, match="enemy_id 999"):
        ds.enemy(999)


def test_input_source_is_valid_and_labels_columns():
    ds = Dataset.open(SAMPLE)
    source = ds.input_source(CAT_COLUMNS + ENEMY_COLUMNS)
    query = {"schema_version": QUERY_SCHEMA_VERSION, "quantity": "cat_hp",
             "cat": ds.cat(0, 0), "levels": {"base": 10, "plus": 0},
             "treasures": {"attack": 300, "health": 300}, "input_source": source}
    errors = list(validator("query.schema.json").iter_errors(query))
    assert not errors, errors[0].message
    assert source["source_commit"] == LATEST["regions"]["en"]["source_commit"]
    # The sample's _columns slice holds only units.* rows, and bc-dataset labels them all
    # single-source (its D-53); the six cross-checked* stat columns are not in the slice.
    assert source["column_status"]["units.max_level"] == "single-source"
    assert source["column_independence_unproven"]["units.max_level"] is False
    assert set(source["column_independence_unproven"]) == set(source["column_status"])
    for name, label in source["column_status"].items():
        assert label == "single-source"
        assert source["column_independence_unproven"][name] is False
    result = evaluate(query)
    assert result.value == 700
    assert result.input_source["partial"] is True
    assert validator("result.schema.json").is_valid(result.to_dict())


def test_dataset_cat_with_unknown_enemy_raises_until_stated():
    ds = Dataset.open(SAMPLE)
    query = {"schema_version": QUERY_SCHEMA_VERSION, "quantity": "hit_damage",
             "cat": ds.cat(0, 0), "levels": {"base": 10, "plus": 0},
             "treasures": {"attack": 300, "health": 300}, "enemy": ds.enemy(0)}
    query["enemy"].update(star=None, abilities=None)  # as if the release could not say
    with pytest.raises(UnsupportedMechanic, match="Q23"):
        evaluate(query)
    query["enemy"].update(star=0, abilities=[])
    query["assumptions"] = ["enemy 0 has no star and no unmodeled ability."]
    result = evaluate(query)
    assert result.value == 55
    assert any(n.startswith("Stated by the caller") for n in result.notes)


# Fail-closed checks on damaged or unexpected input ---------------------------------------


def _copy(tmp_path: Path) -> Path:
    dest = tmp_path / "ds"
    shutil.copytree(SAMPLE, dest)
    return dest


def _rewrite(path: Path, fn) -> None:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    rows = fn(rows)
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    path.write_text(out.getvalue(), encoding="utf-8")


def test_missing_table_fails(tmp_path):
    ds = _copy(tmp_path)
    (ds / "units.csv").unlink()
    with pytest.raises(DatasetError, match="table units is missing"):
        Dataset.open(ds)


def test_missing_column_fails(tmp_path):
    ds = _copy(tmp_path)
    def drop_max_level(rows):
        i = rows[0].index("max_level")
        return [r[:i] + r[i + 1:] for r in rows]

    _rewrite(ds / "units.csv", drop_max_level)
    with pytest.raises(DatasetError, match="lacks column"):
        Dataset.open(ds)


def test_unsupported_schema_version_fails(tmp_path):
    ds = _copy(tmp_path)
    _rewrite(ds / "_versions.csv",
             lambda rows: [rows[0]] + [r[:-1] + ["2.0.0"] for r in rows[1:]])
    with pytest.raises(DatasetError, match="schema_version"):
        Dataset.open(ds)


def test_full_table_with_wrong_hash_fails(tmp_path):
    ds = _copy(tmp_path)

    def set_rows(rows):
        head = rows[0]
        i_table, i_rows = head.index("table"), head.index("rows")
        for r in rows[1:]:
            if r[i_table] == "units":
                r[i_rows] = "20"  # claim the 20-row sample is the full table
        return rows

    _rewrite(ds / "_versions.csv", set_rows)
    with pytest.raises(DatasetError, match="does not match its _versions hash"):
        Dataset.open(ds)


def test_more_rows_than_listed_fails(tmp_path):
    ds = _copy(tmp_path)

    def set_rows(rows):
        head = rows[0]
        for r in rows[1:]:
            if r[head.index("table")] == "units":
                r[head.index("rows")] = "3"
        return rows

    _rewrite(ds / "_versions.csv", set_rows)
    with pytest.raises(DatasetError, match="has 20 rows but _versions lists 3"):
        Dataset.open(ds)


def test_mixed_region_fails(tmp_path):
    ds = _copy(tmp_path)
    _rewrite(ds / "units.csv", lambda rows: rows[:2] + [["jp"] + rows[2][1:]] + rows[3:])
    with pytest.raises(DatasetError, match="mixes regions"):
        Dataset.open(ds)


def test_bad_number_fails(tmp_path):
    ds = _copy(tmp_path)
    _rewrite(ds / "unit_form_stats.csv",
             lambda rows: [rows[0], rows[1][:4] + ["lots"] + rows[1][5:]] + rows[2:])
    with pytest.raises(DatasetError, match="not a whole number"):
        Dataset.open(ds).cat(0, 0)


def test_not_a_zip_and_missing_path(tmp_path):
    bad = tmp_path / "bc-dataset-en.zip"
    bad.write_text("not a zip", encoding="utf-8")
    with pytest.raises(DatasetError, match="not a zip"):
        Dataset.open(bad)
    with pytest.raises(DatasetError, match="does not exist"):
        Dataset.open(tmp_path / "nothing-here")


def test_release_zip_layout(tmp_path):
    zpath = tmp_path / "bc-dataset-en-0.0.0.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        for p in sorted(SAMPLE.glob("*.csv")):
            zf.write(p, f"csv/{p.name}")
        zf.writestr("PROVENANCE.json", json.dumps({"dataset_repo": "https://example.invalid"}))
    ds = Dataset.open(zpath)
    assert ds.origin == "bc-dataset-en-0.0.0.zip"
    assert ds.input_source()["dataset_repo"] == "https://example.invalid"
    assert ds.cat(0, 0)["hp"] == 100


def test_hit_count_rule(tmp_path):
    """A hit counts when its damage is not 0 (BCU DefaultData.getAtkCount)."""
    ds = _copy(tmp_path)

    def three_hits(rows):
        head = rows[0]
        r = rows[1]
        r[head.index("attack_2_damage")] = "5"
        r[head.index("attack_2_foreswing_frames")] = "10"
        r[head.index("attack_3_damage")] = "6"
        r[head.index("attack_3_foreswing_frames")] = "12"
        return rows

    _rewrite(ds / "unit_form_stats.csv", three_hits)
    hits = Dataset.open(ds).cat(0, 0)["hits"]
    assert [(h["attack"], h["foreswing_frames"]) for h in hits] == [(8, 8), (5, 10), (6, 12)]


# Full release zip (dev only) ---------------------------------------------------------------


def _release_zip() -> Path:
    value = os.environ.get("BC_DATASET_RELEASE_ZIP")
    if not value or not Path(value).is_file():
        pytest.skip("set BC_DATASET_RELEASE_ZIP to a bc-dataset release zip to run this")
    return Path(value)


@pytest.mark.dev_zip
def test_full_release_loads_every_form_and_enemy():
    ds = Dataset.open(_release_zip())
    assert ds.partial is False  # every table matched its _versions hash
    for unit_id, form in ds.forms():
        CatForm.from_dict(ds.cat(unit_id, form))
    for enemy_id in ds.enemy_ids():
        Enemy.from_dict(ds.enemy(enemy_id))


@pytest.mark.dev_zip
def test_full_release_labels_match_bc_datasets_shown_label():
    """bc-dataset 1.3.3 publishes verification_shown (cross-checked* when independence is
    unproven). bc-calc's status and flag for each column it reads must give the same label."""
    ds = Dataset.open(_release_zip())
    source = ds.input_source(CAT_COLUMNS + ENEMY_COLUMNS)
    shown = {f"{r['table']}.{r['name']}": r.get("verification_shown")
             for r in ds.tables["_columns"].rows}
    assert len(source["column_status"]) == len(dict.fromkeys(CAT_COLUMNS + ENEMY_COLUMNS))
    for name, label in source["column_status"].items():
        mine = "cross-checked*" if source["column_independence_unproven"][name] else label
        if shown[name] is not None:
            assert mine == shown[name], name


def _relabel(rows, flags):
    """Set chosen _columns rows to cross-checked with the given independence flag
    (None drops the field from every row)."""
    head = rows[0]
    i_t, i_n, i_v = head.index("table"), head.index("name"), head.index("verification")
    for r in rows[1:]:
        key = (r[i_t], r[i_n])
        if key in flags:
            r[i_v] = "cross-checked"
            if flags[key] is not None:
                r[head.index("independence_unproven")] = flags[key]
    if None in flags.values():
        i_f = head.index("independence_unproven")
        rows = [r[:i_f] + r[i_f + 1:] for r in rows]
    return rows


def test_the_per_column_independence_field_is_read(tmp_path):
    """bc-dataset 1.2.0 and later publish independence_unproven per column (its D-41)."""
    ds = _copy(tmp_path)
    flags = {("units", "max_level"): "false", ("units", "max_plus_level"): "true"}
    _rewrite(ds / "_columns.csv", lambda rows: _relabel(rows, flags))  # partial: no hash check
    source = Dataset.open(ds).input_source(CAT_COLUMNS)
    assert source["column_status"]["units.max_level"] == "cross-checked"
    assert source["column_independence_unproven"]["units.max_level"] is False
    assert source["column_independence_unproven"]["units.max_plus_level"] is True


def test_without_the_field_cross_checked_columns_fall_back_to_unproven(tmp_path):
    """Inputs older than bc-dataset 1.2.0 have no per-column field (D41 fallback)."""
    ds = _copy(tmp_path)
    _rewrite(ds / "_columns.csv", lambda rows: _relabel(rows, {("units", "max_level"): None}))
    source = Dataset.open(ds).input_source(CAT_COLUMNS)
    assert source["column_independence_unproven"]["units.max_level"] is True
    assert source["column_independence_unproven"]["units.max_plus_level"] is False
