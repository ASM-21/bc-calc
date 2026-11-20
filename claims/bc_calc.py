"""Claim producers for bc-calc: counts from the formula registry, the test tiers and
the readings scans of bc-dataset releases.

Every number about formulas, test cases or scans in README.md and docs/ comes from
here (CLAUDE.md A6). `make claims` rewrites the markers; `make verify` fails when a
marker is stale.
"""

from __future__ import annotations

import json
from pathlib import Path

from bc_calc import registry
from bc_calc.cli import EXIT_UNSUPPORTED
from tests.corpus import counts, load_tier

ROOT = Path(__file__).resolve().parent.parent
SCANS = ROOT / "docs" / "scans"


def _status(label: str):
    return lambda: str(registry.status_counts()[label])


def _tier(tier: str):
    return lambda: str(counts()[tier])


def _scan_files() -> dict[str, dict]:
    out = {}
    for path in sorted(SCANS.glob("readings-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out[data["input_source"]["region"]] = data
    return out


def _scan(region: str, key: str):
    return lambda: f"{_scan_files()[region]['counts'][key]:,}"


def _scan_version(region: str):
    return lambda: _scan_files()[region]["input_source"]["game_version"]


def _scan_share(region: str):
    def share() -> str:
        c = _scan_files()[region]["counts"]
        return f"{100 * c['stat_readings_disagree'] / c['stat_calculations']:.1f}%"
    return share


def _readme_interval() -> str:
    """The attack interval README's DPS example uses: battlecatsinfo's value for unit 0 form 0."""
    case = json.loads((ROOT / "tests" / "reference" / "R0026.json").read_text(encoding="utf-8"))
    cat = case["query"]["cat"]
    if (case["query"]["quantity"], cat["unit_id"], cat["form"]) != ("attack_interval", 0, 0):
        raise ValueError("tests/reference/R0026.json is no longer unit 0 form 0's interval")
    return str(case["reference_value"])


def _cli_default_treasure() -> str:
    from bc_calc.cli import build_parser

    defaults = set()
    for action in build_parser()._subparsers._group_actions[0].choices["stats"]._actions:
        if action.dest in ("attack_treasure", "health_treasure"):
            defaults.add(action.default)
    if len(defaults) != 1:
        raise ValueError(f"attack and health treasure defaults differ: {sorted(defaults)}")
    return str(defaults.pop())


def _cli_default_fruit() -> str:
    from bc_calc.cli import build_parser
    from bc_calc.model import Treasures

    stats = build_parser()._subparsers._group_actions[0].choices["burst"]
    fruit_args = [a for a in stats._actions if a.dest == "fruit"]
    if len(fruit_args) != 1 or fruit_args[0].default != []:
        raise ValueError("the --fruit default is no longer empty")
    return str(Treasures(0, 0).fruit_for("red"))


CLAIMS = {
    "cli-default-fruit": _cli_default_fruit,
    "cli-exit-no-number": lambda: str(EXIT_UNSUPPORTED),
    "readme-dps-interval-frames": _readme_interval,
    "cli-default-treasure": _cli_default_treasure,
    "formulas-total": lambda: str(len(registry.formulas())),
    "formulas-verified-in-game": _status("verified-in-game"),
    "formulas-cross-checked": _status("cross-checked"),
    "formulas-cross-checked-star": _status("cross-checked*"),
    "formulas-single-source": _status("single-source"),
    "formulas-unverified": _status("unverified"),
    "cases-golden": _tier("golden"),
    "cases-reference": _tier("reference"),
    "cases-regression": _tier("regression"),
    "cases-wiki": _tier("wiki"),
    "cases-reference-attack-interval": lambda: str(sum(
        1 for c in load_tier("reference") if c.query["quantity"] == "attack_interval")),
    "cases-vectors": lambda: str(sum(counts().values())),
}
def _input_column_labels() -> dict[str, str]:
    """Label as shown to people (cross-checked* when independence is unproven) of each
    bc-dataset column bc-calc reads, as table.column, from the committed registry copy."""
    import yaml

    from bc_calc.dataset import CAT_COLUMNS, ENEMY_COLUMNS

    registry_copy = yaml.safe_load(
        (ROOT / "docs" / "inputs" / "bc-dataset" / "columns.yml").read_text(encoding="utf-8"))
    rows = {(c["table"], c["name"]): c for c in registry_copy["columns"]}
    out = {}
    for key in dict.fromkeys(CAT_COLUMNS + ENEMY_COLUMNS):
        row = rows[key]
        label = row["verification"]
        if label == "cross-checked":
            label = "cross-checked*" if row.get("independence_unproven", True) else label
        out[f"{key[0]}.{key[1]}"] = label
    return out


def _input_columns() -> dict[str, int]:
    """Counts of those labels."""
    out = {"total": 0, "cross-checked*": 0, "cross-checked": 0, "single-source": 0, "other": 0}
    for label in _input_column_labels().values():
        out["total"] += 1
        out[label if label in out else "other"] += 1
    return out


def _input_columns_named(label: str) -> str:
    names = [f"`{name}`" for name, have in _input_column_labels().items() if have == label]
    return ", ".join(names) if names else "none"


CLAIMS["input-columns-total"] = lambda: str(_input_columns()["total"])
CLAIMS["input-columns-cross-checked-star"] = lambda: str(_input_columns()["cross-checked*"])
CLAIMS["input-columns-cross-checked"] = lambda: str(_input_columns()["cross-checked"])
CLAIMS["input-columns-single-source"] = lambda: str(_input_columns()["single-source"])
CLAIMS["input-columns-other"] = lambda: str(_input_columns()["other"])
CLAIMS["input-columns-cross-checked-star-names"] = lambda: _input_columns_named("cross-checked*")
CLAIMS["input-columns-cross-checked-names"] = lambda: _input_columns_named("cross-checked")

def _inputs_version(region: str):
    """Game version of the region in the bc-dataset inputs (docs/inputs/bc-dataset/LATEST.json)."""
    def version() -> str:
        latest = json.loads((ROOT / "docs" / "inputs" / "bc-dataset" / "LATEST.json")
                            .read_text(encoding="utf-8"))
        return latest["regions"][region]["game_version"]
    return version


def _sample_version() -> str:
    from bc_calc.dataset import Dataset

    return Dataset.open(ROOT / "fixtures" / "bc-dataset-sample-en").game_version


CLAIMS["sample-en-version"] = _sample_version

for _region in ("en", "jp", "kr", "tw"):
    CLAIMS[f"inputs-{_region}-version"] = _inputs_version(_region)
    CLAIMS[f"scan-{_region}-version"] = _scan_version(_region)
    CLAIMS[f"scan-{_region}-share"] = _scan_share(_region)
    for _key in ("forms", "stat_calculations", "stat_readings_disagree",
                 "forms_with_a_disagreement", "burst_answered", "burst_needs_ability_hits",
                 "burst_unmodeled_ability", "burst_readings_disagree"):
        CLAIMS[f"scan-{_region}-{_key.replace('_', '-')}"] = _scan(_region, _key)
