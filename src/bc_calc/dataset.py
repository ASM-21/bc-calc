"""Read bc-dataset's published tables and turn rows into bc-calc queries.

bc-dataset (https://github.com/ASM-21/bc-dataset) publishes one release zip
per region and game version, for example ``bc-dataset-en-15.6.1.zip``, with
each table as CSV under ``csv/``. This loader reads:

- the release zip itself,
- an extracted release folder (with a ``csv/`` folder inside), or
- a folder of table CSV files, such as bc-dataset's committed samples.

It uses only the Python standard library and reads CSV only (docs/DECISIONS.md
D30). Every table is checked against the release's ``_versions`` table: a table
with the listed row count must have the listed SHA-256, and a table with fewer
rows is loaded as a partial sample and labeled so. Anything else fails closed
with DatasetError.

What bc-dataset does not publish stays unknown here (docs/DECISIONS.md D31):
per-hit ability flags and attack animation length. bc-calc raises when a
calculation needs one of them, unless the caller states it. An enemy's star
value and abilities are read from enemies.star_code and the enemy_abilities
table when the release has them (D57); where it cannot say, for example past
the cut of a sample, they stay unknown and bc-calc raises as before.

Names follow bc-dataset's ID scheme (docs/inputs/bc-dataset/ID_SCHEME.md):
``unit_id`` 0 is the Cat, ``form`` 0 to 3, ``enemy_id`` is the row of t_unit.csv.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from bc_calc.errors import BcCalcError, InputError
from bc_calc.model import GROWTH_BLOCKS

DATASET_NAME = "bc-dataset"
DATASET_REPO = "https://github.com/ASM-21/bc-dataset"
# The credit BCData's maintainer asked for wherever data from it is shown or shipped
# (bc-dataset D-57; docs/DECISIONS.md D51).
BCDATA_CREDIT = ("game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/"
                 "BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)")
SUPPORTED_MAJOR = 1  # bc-dataset table schema_version 1.x.y

TRAITS = ("red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
          "relic", "aku", "witch", "eva", "colossus", "behemoth", "sage")
GROWTH_COLUMNS = tuple(f"growth_pct_lv{10 * i + 1:03d}_{10 * i + 10:03d}"
                       for i in range(GROWTH_BLOCKS))

REQUIRED_COLUMNS: dict[str, tuple[str, ...]] = {
    "_versions": ("region", "game_version", "table", "rows", "csv_sha256", "source_name",
                  "source_repo", "source_commit", "retrieved_utc", "builder_version",
                  "schema_version"),
    "units": ("region", "game_version", "unit_id", "max_level", "max_plus_level")
    + GROWTH_COLUMNS,
    "unit_form_stats": ("region", "game_version", "unit_id", "form", "hp", "attack_1_damage",
                        "attack_2_damage", "attack_3_damage", "foreswing_frames",
                        "attack_2_foreswing_frames", "attack_3_foreswing_frames",
                        "time_between_attacks_frames"),
    "unit_form_abilities": ("region", "game_version", "unit_id", "form", "ability",
                            "chance_pct"),
    "enemies": ("region", "game_version", "enemy_id"),
    "enemy_stats": ("region", "game_version", "enemy_id", "hp", "attack_1_damage",
                    "attack_2_damage", "attack_3_damage"),
}
OPTIONAL_TABLES = ("_columns", "names", "unit_forms", "enemy_abilities")
OPTIONAL_COLUMNS: dict[str, tuple[str, ...]] = {
    "enemy_abilities": ("region", "game_version", "enemy_id", "ability"),
}

# Columns whose suite verification label is copied into input_source.column_status.
UNIT_TARGET_TRAITS = ("red", "floating", "black", "metal", "traitless", "angel", "alien",
                      "zombie", "relic", "aku")
CAT_COLUMNS = (
    [("units", c) for c in ("max_level", "max_plus_level") + GROWTH_COLUMNS]
    + [("unit_form_stats", c) for c in REQUIRED_COLUMNS["unit_form_stats"][4:]]
    + [("unit_form_stats", f"targets_{t}") for t in UNIT_TARGET_TRAITS]
    + [("unit_form_abilities", c) for c in ("ability", "chance_pct")]
)
ENEMY_COLUMNS = (
    [("enemy_stats", c) for c in REQUIRED_COLUMNS["enemy_stats"][3:]]
    + [("enemies", f"trait_{t}") for t in TRAITS]
)
# Read when the release has them (D57): the enemy's star and its abilities.
ENEMY_DATA_COLUMNS = (("enemies", "star_code"), ("enemy_abilities", "ability"))


class DatasetError(BcCalcError):
    """The dataset is missing, damaged, or in a format this bc-calc does not read."""


def _fail(what: str, why: str, todo: str) -> DatasetError:
    return DatasetError(f"{what}. Why: {why}. What to do: {todo}")


@dataclass
class _Table:
    name: str
    rows: list[dict[str, str]]
    sha256: str


@dataclass
class Dataset:
    """One region and game version of bc-dataset, read and checked."""

    origin: str
    region: str
    game_version: str
    schema_version: str
    partial: bool
    versions: dict[str, dict[str, str]]
    tables: dict[str, _Table]
    provenance: dict[str, Any] = field(default_factory=dict)
    _indexes: dict[tuple[str, tuple[str, ...]], dict[tuple[str | None, ...],
                                                     list[dict[str, str]]]] = field(
        default_factory=dict, repr=False)

    # Opening ---------------------------------------------------------------------------

    @classmethod
    def open(cls, path: str | Path) -> Dataset:
        """Open a release zip, an extracted release folder, or a folder of table CSVs."""
        path = Path(path)
        if not path.exists():
            raise _fail(
                f"dataset path {path} does not exist",
                "bc-calc reads bc-dataset's tables from a release zip or a folder",
                "download a bc-dataset release zip (docs/DATASET.md) and pass its path",
            )
        if path.is_file():
            if not zipfile.is_zipfile(path):
                raise _fail(f"{path.name} is not a zip file",
                            "a dataset file must be a bc-dataset release zip",
                            "pass the .zip from a bc-dataset release, or a folder of CSVs")
            with zipfile.ZipFile(path) as zf:
                files = {n: zf.read(n) for n in zf.namelist() if not n.endswith("/")}
            return cls._from_files(files, origin=path.name)
        folder = path / "csv" if (path / "csv").is_dir() else path
        files = {f"csv/{p.name}": p.read_bytes() for p in sorted(folder.glob("*.csv"))}
        prov = path / "PROVENANCE.json"
        if prov.is_file():
            files["PROVENANCE.json"] = prov.read_bytes()
        return cls._from_files(files, origin=path.name)

    @classmethod
    def _from_files(cls, files: Mapping[str, bytes], origin: str) -> Dataset:
        def table(name: str, required: bool) -> _Table | None:
            data = files.get(f"csv/{name}.csv")
            if data is None:
                if required:
                    raise _fail(
                        f"table {name} is missing from {origin}",
                        "bc-calc needs " + ", ".join(REQUIRED_COLUMNS),
                        "use a complete bc-dataset release zip or folder",
                    )
                return None
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                raise _fail(f"table {name} in {origin} is not UTF-8 text",
                            "bc-dataset writes UTF-8 CSV", "download the release again") from None
            reader = csv.DictReader(io.StringIO(text, newline=""))
            header = reader.fieldnames or []
            missing = [c for c in REQUIRED_COLUMNS.get(name, OPTIONAL_COLUMNS.get(name, ()))
                       if c not in header]
            if missing:
                raise _fail(
                    f"table {name} in {origin} lacks column(s) {', '.join(missing)}",
                    "this bc-calc reads bc-dataset table schema 1.x",
                    "use a bc-dataset release with table schema_version 1.x, or update bc-calc",
                )
            return _Table(name, list(reader), hashlib.sha256(data).hexdigest())

        tables: dict[str, _Table] = {}
        for name in REQUIRED_COLUMNS:
            loaded = table(name, required=True)
            assert loaded is not None  # noqa: S101 (required=True never returns None)
            tables[name] = loaded
        for name in OPTIONAL_TABLES:
            loaded = table(name, required=False)
            if loaded is not None:
                tables[name] = loaded

        versions = {row["table"]: row for row in tables["_versions"].rows}
        if not versions:
            raise _fail(f"the _versions table in {origin} is empty",
                        "it names the region, version and source of every table",
                        "download the release again")
        first = next(iter(versions.values()))
        region, game_version = first["region"], first["game_version"]
        schema_version = first["schema_version"]
        try:
            major = int(schema_version.split(".")[0])
        except ValueError:
            major = -1
        if major != SUPPORTED_MAJOR:
            raise _fail(
                f"{origin} has table schema_version {schema_version!r}",
                f"this bc-calc reads bc-dataset table schema {SUPPORTED_MAJOR}.x",
                "use a matching bc-dataset release, or a bc-calc version that reads it",
            )
        partial = False
        for name, tab in tables.items():
            for row in tab.rows:
                if row.get("region", region) != region or \
                        row.get("game_version", game_version) != game_version:
                    raise _fail(
                        f"table {name} in {origin} mixes regions or game versions",
                        f"every row should be {region} {game_version}",
                        "use one release per region and version",
                    )
            if name == "_versions":
                continue
            listed = versions.get(name)
            if listed is None:
                raise _fail(f"table {name} in {origin} is not listed in _versions",
                            "every table must be listed with its row count and hash",
                            "download the release again")
            listed_rows = int(listed["rows"])
            if len(tab.rows) == listed_rows:
                if tab.sha256 != listed["csv_sha256"]:
                    raise _fail(
                        f"table {name} in {origin} does not match its _versions hash",
                        "the file may be damaged or edited",
                        "download the release again; never edit the tables by hand",
                    )
            elif len(tab.rows) < listed_rows:
                partial = True
            else:
                raise _fail(
                    f"table {name} in {origin} has {len(tab.rows)} rows but _versions lists "
                    f"{listed_rows}",
                    "the file may be damaged or edited",
                    "download the release again",
                )
        provenance: dict[str, Any] = {}
        if "PROVENANCE.json" in files:
            try:
                provenance = json.loads(files["PROVENANCE.json"].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise _fail(f"PROVENANCE.json in {origin} is not valid JSON",
                            "it records where the release came from",
                            "download the release again") from None
        return cls(origin=origin, region=region, game_version=game_version,
                   schema_version=schema_version, partial=partial, versions=versions,
                   tables=tables, provenance=provenance)

    # Provenance ------------------------------------------------------------------------

    def input_source(self, columns: Iterable[tuple[str, str]] = ()) -> dict[str, Any]:
        """The query's input_source block (schemas/query.schema.json)."""
        units = self.versions.get("units", next(iter(self.versions.values())))
        status: dict[str, str] = {}
        unproven: dict[str, bool] = {}
        rows = {(r["table"], r["name"]): r
                for r in self.tables["_columns"].rows} if "_columns" in self.tables else {}
        for key in columns:
            row = rows.get(key, {})
            label = row.get("verification", "")
            if label in ("verified-in-game", "cross-checked", "single-source", "unverified"):
                name = f"{key[0]}.{key[1]}"
                status[name] = label
                unproven[name] = label == "cross-checked" and _independence_unproven(row)
        return {
            "dataset": DATASET_NAME,
            "dataset_repo": self.provenance.get("dataset_repo", DATASET_REPO),
            "region": self.region,
            "game_version": self.game_version,
            "dataset_schema_version": self.schema_version,
            "builder_version": units.get("builder_version") or None,
            "source_name": units.get("source_name") or None,
            "source_repo": units.get("source_repo") or None,
            "source_commit": units.get("source_commit") or None,
            "retrieved_utc": units.get("retrieved_utc") or None,
            "origin": self.origin,
            "partial": self.partial,
            "tables": {name: tab.sha256 for name, tab in sorted(self.tables.items())},
            "column_status": dict(sorted(status.items())),
            "column_independence_unproven": dict(sorted(unproven.items())),
            "data_credit": BCDATA_CREDIT,
        }

    @property
    def label(self) -> str:
        text = f"{DATASET_NAME} {self.region} {self.game_version} ({self.origin})"
        return text + (", a partial sample" if self.partial else "")

    # Lookups ---------------------------------------------------------------------------

    def _rows(self, table: str, **key: int) -> list[dict[str, str]]:
        names = tuple(sorted(key))
        cache_key = (table, names)
        index = self._indexes.get(cache_key)
        if index is None:
            index = {}
            for row in self.tables[table].rows:
                index.setdefault(tuple(row.get(k) for k in names), []).append(row)
            self._indexes[cache_key] = index
        return index.get(tuple(str(key[k]) for k in names), [])

    def _one(self, table: str, what: str, **key: int) -> dict[str, str]:
        rows = self._rows(table, **key)
        if not rows:
            hint = (" It holds only some rows, so the id may exist in the full release."
                    if self.partial else "")
            raise InputError(
                f"{what} is not in {self.label}.{hint} What to do: check the id against "
                "bc-dataset's ID scheme (unit_id 0 is the Cat; forms count from 0)."
            )
        if len(rows) > 1:
            raise _fail(f"{what} appears {len(rows)} times in table {table}",
                        "a primary key must be unique", "download the release again")
        return rows[0]

    def unit_name(self, unit_id: int, form: int) -> str | None:
        if "names" not in self.tables:
            return None
        rows = [r for r in self._rows("names", unit_id=unit_id, form=form)
                if r.get("entity_type") == "unit_form"]
        return rows[0]["name"] if rows and rows[0]["name"] else None

    def enemy_name(self, enemy_id: int) -> str | None:
        if "names" not in self.tables:
            return None
        rows = [r for r in self._rows("names", enemy_id=enemy_id)
                if r.get("entity_type") == "enemy"]
        return rows[0]["name"] if rows and rows[0]["name"] else None

    def forms(self) -> list[tuple[int, int]]:
        """Every (unit_id, form) with stats, in table order."""
        return [(int(r["unit_id"]), int(r["form"])) for r in self.tables["unit_form_stats"].rows]

    def enemy_ids(self) -> list[int]:
        return [int(r["enemy_id"]) for r in self.tables["enemy_stats"].rows]

    def cat(self, unit_id: int, form: int) -> dict[str, Any]:
        """The query's cat block for one form. Per-hit ability flags stay unknown (null)."""
        what = f"unit_id {unit_id} form {form}"
        stats = self._one("unit_form_stats", what, unit_id=unit_id, form=form)
        unit = self._one("units", f"unit_id {unit_id}", unit_id=unit_id)
        if "unit_forms" in self.tables and not self._rows("unit_forms", unit_id=unit_id,
                                                           form=form):
            raise InputError(f"{what} is not a listed form in {self.label} "
                             "(bc-dataset's unit_forms table).")
        hits = [{"attack": _int(stats, "attack_1_damage"),
                 "foreswing_frames": _int(stats, "foreswing_frames"),
                 "abilities_apply": None}]
        # Hit count rule: BCU DefaultData.getAtkCount (line 25 at 8920447e).
        if _int(stats, "attack_2_damage") != 0:
            hits.append({"attack": _int(stats, "attack_2_damage"),
                         "foreswing_frames": _int(stats, "attack_2_foreswing_frames"),
                         "abilities_apply": None})
            if _int(stats, "attack_3_damage") != 0:
                hits.append({"attack": _int(stats, "attack_3_damage"),
                             "foreswing_frames": _int(stats, "attack_3_foreswing_frames"),
                             "abilities_apply": None})
        abilities = []
        for row in self._rows("unit_form_abilities", unit_id=unit_id, form=form):
            chance = row.get("chance_pct") or ""
            abilities.append({"name": row["ability"],
                              "chance_pct": int(chance) if chance else None})
        name = self.unit_name(unit_id, form)
        return {
            "name": name,
            "unit_id": unit_id,
            "form": form,
            "hp": _int(stats, "hp"),
            "hits": hits,
            "time_between_attacks_frames": _int(stats, "time_between_attacks_frames"),
            "attack_animation_frames": None,
            "attack_interval_frames": None,
            "growth_pct": [_int(unit, c) for c in GROWTH_COLUMNS],
            "max_level": _int(unit, "max_level"),
            "max_plus_level": _int(unit, "max_plus_level"),
            "target_traits": [t for t in UNIT_TARGET_TRAITS if _bool(stats, f"targets_{t}")],
            "abilities": abilities,
        }

    def enemy_star(self, enemy_id: int) -> int | None:
        """bc-dataset's star_code for this enemy, or None if the release has no such column
        or the cell is empty (D57)."""
        row = self._one("enemies", f"enemy_id {enemy_id}", enemy_id=enemy_id)
        value = (row.get("star_code") or "").strip()
        if not value:
            return None
        try:
            star = int(value)
        except ValueError:
            raise _fail(f"enemies.star_code of enemy_id {enemy_id} in {self.origin} is "
                        f"{value!r}", "it is a whole number from 0 to 4",
                        "download the release again") from None
        return star

    def enemy_abilities(self, enemy_id: int) -> list[str] | None:
        """Names of the enemy's abilities from bc-dataset's enemy_abilities table, or None
        when the table cannot say (D57).

        A complete table answers for every enemy: no row means no ability. A partial
        table (a sample cut from the top) answers only for enemy IDs below the last ID it
        holds, and only if its rows are in enemy_id order; the last ID's rows may have
        been cut, and any other enemy may have rows past the cut.
        """
        tab = self.tables.get("enemy_abilities")
        if tab is None:
            return None
        rows = self._rows("enemy_abilities", enemy_id=enemy_id)
        listed = self.versions.get("enemy_abilities")
        complete = listed is not None and len(tab.rows) == int(listed["rows"])
        if not complete:
            ids = [int(r["enemy_id"]) for r in tab.rows]
            if not ids or ids != sorted(ids) or enemy_id >= ids[-1]:
                return None
        return sorted({r["ability"] for r in rows})

    def enemy(self, enemy_id: int) -> dict[str, Any]:
        """The query's enemy block. Star and abilities are null where the release cannot
        say (D57)."""
        what = f"enemy_id {enemy_id}"
        stats = self._one("enemy_stats", what, enemy_id=enemy_id)
        traits_row = self._one("enemies", what, enemy_id=enemy_id)
        hits = [{"attack": _int(stats, "attack_1_damage")}]
        if _int(stats, "attack_2_damage") != 0:
            hits.append({"attack": _int(stats, "attack_2_damage")})
            if _int(stats, "attack_3_damage") != 0:
                hits.append({"attack": _int(stats, "attack_3_damage")})
        return {
            "name": self.enemy_name(enemy_id),
            "enemy_id": enemy_id,
            "hp": _int(stats, "hp"),
            "hits": hits,
            "traits": [t for t in TRAITS if _bool(traits_row, f"trait_{t}")],
            "star": self.enemy_star(enemy_id),
            "abilities": self.enemy_abilities(enemy_id),
        }


def _independence_unproven(row: Mapping[str, str]) -> bool:
    """For a column bc-dataset labels cross-checked: are its sources shown to be independent?

    bc-dataset table schema 1.2.0 and later publish a per-column independence_unproven
    field in _columns (true or false), and bc-calc reads it. Older inputs have no such
    field; their cross-checked columns rest on BCU and battlecatsinfo, whose independence
    is not shown, so the fallback is True (docs/DECISIONS.md D41). Only an explicit
    "false" clears the flag.
    """
    value = row.get("independence_unproven")
    if value is None or value.strip() == "":
        return True
    return value.strip().lower() != "false"


def _int(row: Mapping[str, str], column: str) -> int:
    value = row.get(column)
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise _fail(f"column {column} holds {value!r}, not a whole number",
                    "bc-dataset writes integers in this column",
                    "download the release again") from None


def _bool(row: Mapping[str, str], column: str) -> bool:
    value = row.get(column)
    if value is None:
        raise _fail(f"column {column} is missing",
                    "this bc-calc reads bc-dataset table schema 1.x",
                    "use a bc-dataset release with table schema_version 1.x")
    if value not in ("true", "false"):
        raise _fail(f"column {column} holds {value!r}, not true or false",
                    "bc-dataset writes booleans as true or false",
                    "download the release again")
    return value == "true"
