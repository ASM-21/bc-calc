"""Write a golden case (tests/golden/G####.yml) from one in-game observation.

A golden case is a value a person saw in the game (S4). It is the only kind of
evidence that can make a formula verified-in-game. This tool builds the case's
query from bc-dataset, so the maintainer only types what the player reported.
See docs/CONTRIBUTING_GOLDEN.md.

Examples:
  python tools/new_golden.py --dataset bc-dataset-en-15.6.1.zip --unit 0 --form 0 \\
      --level 10 --attack-treasure 300 --health-treasure 300 --stat hp --value 700 \\
      --where "unit stats screen, Health" --game-version 15.6.0 --region en \\
      --observer someone --observed-on 2026-11-01 --evidence "screenshot G0001.png"
  python tools/new_golden.py ... --print   (show the case without writing it)

Exit codes: 0 written, 2 bad input.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc.dataset import CAT_COLUMNS, Dataset  # noqa: E402
from bc_calc.errors import BcCalcError, InputError  # noqa: E402
from bc_calc.query import QUERY_SCHEMA_VERSION  # noqa: E402


def build(args: argparse.Namespace) -> dict:
    ds = Dataset.open(args.dataset)
    if ds.region != args.region:
        raise InputError(f"the dataset is region {ds.region}, but the observation is "
                         f"{args.region}; use the dataset of the same region.")
    query = {
        "schema_version": QUERY_SCHEMA_VERSION,
        "cat": ds.cat(args.unit, args.form),
        "levels": {"base": args.level, "plus": args.plus},
        "treasures": {"attack": args.attack_treasure, "health": args.health_treasure},
        "input_source": ds.input_source(CAT_COLUMNS),
    }
    if args.stat == "hp":
        query["quantity"] = "cat_hp"
    else:
        query["quantity"] = "cat_attack"
        query["hit_index"] = int(args.stat[-1])
    return {
        "schema_version": "1.0.0",
        "case_id": args.case_id,
        "query": query,
        "observed_value": args.value,
        "where_seen": args.where,
        "game_version": args.game_version,
        "region": args.region,
        "observer": args.observer,
        "observed_on": args.observed_on,
        "evidence": args.evidence,
        "issue_url": args.issue_url,
    }


def next_case_id(folder: Path) -> str:
    used = [int(p.stem[1:]) for p in folder.glob("G[0-9][0-9][0-9][0-9].yml")]
    return f"G{max(used, default=0) + 1:04d}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--unit", type=int, required=True)
    parser.add_argument("--form", type=int, required=True)
    parser.add_argument("--level", type=int, required=True)
    parser.add_argument("--plus", type=int, default=0)
    parser.add_argument("--attack-treasure", type=int, required=True)
    parser.add_argument("--health-treasure", type=int, required=True)
    parser.add_argument("--stat", required=True,
                        choices=["hp", "attack_hit_0", "attack_hit_1", "attack_hit_2"])
    parser.add_argument("--value", type=int, required=True, help="the value the player saw")
    parser.add_argument("--where", required=True, help="where in the game it was read")
    parser.add_argument("--game-version", required=True)
    parser.add_argument("--region", required=True, choices=["en", "jp", "kr", "tw"])
    parser.add_argument("--observer", required=True)
    parser.add_argument("--observed-on", required=True, help="YYYY-MM-DD")
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--issue-url", default=None)
    parser.add_argument("--out-dir", default=str(ROOT / "tests" / "golden"))
    parser.add_argument("--print", action="store_true", help="print instead of writing")
    args = parser.parse_args(argv)
    out_dir = Path(args.out_dir)
    args.case_id = next_case_id(out_dir)
    try:
        case = build(args)
    except BcCalcError as exc:
        print(f"new_golden: {exc}", file=sys.stderr)
        return 2
    text = ("# Golden case: a value a person saw in the game (docs/CONTRIBUTING_GOLDEN.md).\n"
            + yaml.safe_dump(case, sort_keys=True, allow_unicode=True))
    if args.print:
        print(text, end="")
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{args.case_id}.yml"
    path.write_text(text, encoding="utf-8")
    print(f"new_golden: wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
