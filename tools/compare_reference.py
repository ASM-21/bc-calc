"""Compare values someone read from Battle Cats Ultimate (BCU) with bc-calc.

Input: a CSV with one row per value read in BCU (docs/CROSSCHECK_BCU.md and the
template docs/CROSSCHECK_BCU_TEMPLATE.csv), and a bc-dataset release for the
same region. Columns:

  unit_id, form, base_level, plus_level, attack_treasure, health_treasure,
  stat (hp, or attack_hit_0 / attack_hit_1 / attack_hit_2), bcu_value,
  bcu_version, observer, read_on (YYYY-MM-DD)

It prints one line per row: same, different, or bc-calc refused (and why).
With --write-cases it also saves the rows that bc-calc answers as reference
cases in tests/reference/ (tool "Battle Cats Ultimate"), whether they agree or
not, so a disagreement becomes a failing test to look into.

Examples:
  python tools/compare_reference.py --dataset bc-dataset-en-15.6.1.zip my-bcu-values.csv
  python tools/compare_reference.py --dataset fixtures/bc-dataset-sample-en \\
      tests/tools/fixtures/SYNTHETIC_bcu_values.csv

Exit codes: 0 every answered row agrees, 1 at least one row differs,
2 bad input (file, columns or dataset).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc.dataset import CAT_COLUMNS, Dataset  # noqa: E402
from bc_calc.errors import BcCalcError, InputError  # noqa: E402
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate  # noqa: E402

COLUMNS = ("unit_id", "form", "base_level", "plus_level", "attack_treasure",
           "health_treasure", "stat", "bcu_value", "bcu_version", "observer", "read_on")
BCU_URL = "https://github.com/battlecatsultimate/BCU-java-PC"


def query_for(ds: Dataset, row: dict[str, str]) -> dict:
    stat = row["stat"].strip()
    query = {
        "schema_version": QUERY_SCHEMA_VERSION,
        "cat": ds.cat(int(row["unit_id"]), int(row["form"])),
        "levels": {"base": int(row["base_level"]), "plus": int(row["plus_level"])},
        "treasures": {"attack": int(row["attack_treasure"]),
                      "health": int(row["health_treasure"])},
        "input_source": ds.input_source(CAT_COLUMNS),
    }
    if stat == "hp":
        query["quantity"] = "cat_hp"
    elif stat.startswith("attack_hit_") and stat[-1].isdigit():
        query["quantity"] = "cat_attack"
        query["hit_index"] = int(stat[-1])
    else:
        raise InputError(f"stat must be hp or attack_hit_0, attack_hit_1 or attack_hit_2, "
                         f"got {stat!r}.")
    return query


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("csv_file")
    parser.add_argument("--dataset", required=True, help="bc-dataset release zip or folder")
    parser.add_argument("--write-cases", action="store_true",
                        help="save answered rows as reference cases in tests/reference/")
    args = parser.parse_args(argv)
    try:
        ds = Dataset.open(args.dataset)
        with open(args.csv_file, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                raise InputError(f"{args.csv_file} lacks column(s) {', '.join(missing)}; "
                                 "start from docs/CROSSCHECK_BCU_TEMPLATE.csv.")
            rows = list(reader)
    except (BcCalcError, OSError) as exc:
        print(f"compare_reference: {exc}", file=sys.stderr)
        return 2
    differ = 0
    next_id = 1 + max((int(p.stem[1:]) for p in (ROOT / "tests" / "reference").glob("R*.json")),
                      default=0)
    for n, row in enumerate(rows, start=2):
        where = f"line {n}: unit {row['unit_id']} form {row['form']} {row['stat']}"
        try:
            query = query_for(ds, row)
            bcu = int(row["bcu_value"])
            value = evaluate(query).value
        except (BcCalcError, ValueError) as exc:
            print(f"{where}: bc-calc refused or bad row: {exc}")
            continue
        same = value == bcu
        differ += not same
        print(f"{where}: BCU {bcu}, bc-calc {value}: {'same' if same else 'DIFFERENT'}")
        if args.write_cases:
            case = {
                "schema_version": "1.0.0", "case_id": f"R{next_id:04d}", "query": query,
                "reference_value": bcu, "tool": "Battle Cats Ultimate",
                "tool_version": row["bcu_version"], "tool_url": BCU_URL,
                "tool_license": "unverified",
                "where": f"read in BCU by {row['observer']} on {row['read_on']}",
                "inputs_from": f"{ds.label}, unit_id {row['unit_id']} form {row['form']}",
                "recorded_on": row["read_on"],
            }
            path = ROOT / "tests" / "reference" / f"R{next_id:04d}.json"
            path.write_text(json.dumps(case, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            next_id += 1
    print(f"compare_reference: {len(rows)} row(s), {differ} different")
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main())
