"""Record or check bc-calc's regression tier (tests/regression/).

Regression cases are bc-calc's own earlier outputs. They catch accidental
changes between versions. They prove nothing about the game.

The queries come from real bc-dataset rows in the vendored sample
(fixtures/bc-dataset-sample-en/): every form with stats, at four levels, for
health and the first hit's attack; burst damage against a hypothetical enemy
with the form's target traits; and every sample enemy's health, which bc-calc
refuses because bc-calc 0.1.0 does not read the enemy's star (docs/DECISIONS.md
D44; recorded as an expected error).

Examples:
  python tools/regression.py            check: fail if a case is missing or its value drifted
  python tools/regression.py --write    rewrite tests/regression/ from the current code

Exit codes: 0 ok, 1 drift or missing cases (check mode).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc import __version__  # noqa: E402
from bc_calc.dataset import CAT_COLUMNS, Dataset  # noqa: E402
from bc_calc.errors import BcCalcError  # noqa: E402
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate  # noqa: E402
from bc_calc.result import json_number  # noqa: E402

SAMPLE = ROOT / "fixtures" / "bc-dataset-sample-en"
OUT = ROOT / "tests" / "regression"
TREASURES = {"attack": 300, "health": 300, "fruit": {}}


def queries() -> list[dict[str, Any]]:
    ds = Dataset.open(SAMPLE)
    source = ds.input_source(CAT_COLUMNS)
    out: list[dict[str, Any]] = []
    for unit_id, form in ds.forms():
        cat = ds.cat(unit_id, form)
        top, plus = cat["max_level"], cat["max_plus_level"]
        levels = sorted({(1, 0), (min(10, top), 0), (top, 0), (top, plus)})
        for base, extra in levels:
            for quantity in ("cat_hp", "cat_attack"):
                q = {"schema_version": QUERY_SCHEMA_VERSION, "quantity": quantity, "cat": cat,
                     "levels": {"base": base, "plus": extra}, "treasures": TREASURES,
                     "input_source": source}
                if quantity == "cat_attack":
                    q["hit_index"] = 0
                out.append(q)
        traits = cat["target_traits"]
        out.append({
            "schema_version": QUERY_SCHEMA_VERSION, "quantity": "burst", "cat": cat,
            "levels": {"base": top, "plus": 0}, "treasures": TREASURES,
            "enemy": {"name": "a hypothetical enemy with the form's target traits",
                      "enemy_id": None, "hp": 1, "hits": [{"attack": 0}], "traits": traits,
                      "star": 0, "abilities": []},
            "assumptions": ["the enemy is hypothetical: only its traits are used; it has no "
                            "abilities."],
            "input_source": source,
        })
    enemy_source = ds.input_source()
    for enemy_id in ds.enemy_ids():
        out.append({"schema_version": QUERY_SCHEMA_VERSION, "quantity": "enemy_hp",
                    "enemy": ds.enemy(enemy_id),
                    "magnification": {"hp_pct": 100, "attack_pct": 100, "crown_pct": 100},
                    "input_source": enemy_source})
    return out


def record(query: dict[str, Any]) -> tuple[Any, str | None]:
    try:
        return json_number(evaluate(query).value), None
    except BcCalcError as exc:
        return None, type(exc).__name__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="rewrite tests/regression/")
    args = parser.parse_args(argv)
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    problems = []
    wanted = {}
    for i, query in enumerate(queries(), start=1):
        case_id = f"X{i:04d}"
        value, error = record(query)
        wanted[case_id] = {
            "schema_version": "1.0.0",
            "case_id": case_id,
            "query": query,
            "recorded_value": value,
            "recorded_error": error,
            "bc_calc_version": __version__,
            "recorded_on": today,
            "regression_only": True,
        }
    if args.write:
        OUT.mkdir(parents=True, exist_ok=True)
        for old in OUT.glob("X*.json"):
            old.unlink()
        for case_id, case in wanted.items():
            (OUT / f"{case_id}.json").write_text(
                json.dumps(case, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8")
        print(f"regression: wrote {len(wanted)} case(s) to tests/regression/")
        return 0
    found = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in OUT.glob("X*.json")}
    for case_id, case in wanted.items():
        have = found.pop(case_id, None)
        if have is None:
            problems.append(f"{case_id}: missing")
            continue
        for key in ("query", "recorded_value", "recorded_error"):
            if have[key] != case[key]:
                problems.append(f"{case_id}: {key} differs (recorded {have[key]!r:.80}, "
                                f"now {case[key]!r:.80})")
    problems.extend(f"{case_id}: no longer generated" for case_id in sorted(found))
    if problems:
        print("regression: drift found (this is bc-calc changing, not evidence about the game):",
              file=sys.stderr)
        for line in problems[:40]:
            print(f"  {line}", file=sys.stderr)
        print("What to do: if the change is intended, run python tools/regression.py --write "
              "and say why in CHANGELOG.md.", file=sys.stderr)
        return 1
    print(f"regression: ok ({len(wanted)} case(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
