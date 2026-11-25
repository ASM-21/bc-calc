"""Rebuild or check the 13 attack-cycle wiki cases (tests/wiki/W0022 to W0034).

Each case pairs a value the Battle Cats Wiki shows (the attack cycle) with the cat's
row in a bc-dataset release. The page values below were read through Andrew's browser
(docs/RECON.md section 12; Attack Timings on 2026-11-11, the cat pages on 2026-11-06).
The attack animation length is the page's last hit plus its backswing, since no data
source bc-calc reads publishes it. Like every wiki case, these are agreement with the
wiki's arithmetic, never in-game observations (docs/DECISIONS.md D37, D48).

--write needs a bc-dataset release zip (dev-only builds are never committed). It takes
each cat block from the release, refuses when the release's foreswings or time between
attacks no longer match the page, and rewrites the case with the release's input_source.

Examples:
  python tools/wiki_cycle_cases.py
  python tools/wiki_cycle_cases.py --dataset bc-dataset-en-15.6.1.zip --write

Exit codes: 0 ok, 1 a case does not match the page, 2 the dataset could not be read.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc.dataset import BCDATA_CREDIT, CAT_COLUMNS, Dataset, DatasetError  # noqa: E402
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate  # noqa: E402

WIKI = ROOT / "tests" / "wiki"
# case id: (unit_id, form, the page's hit times in frames, backswing, Attack CD, cycle)
PAGE = {
    "W0022": (25, 0, (121,), 30, 479, 600),
    "W0023": (25, 2, (5, 10, 20), 73, 0, 93),
    "W0024": (2, 0, (8,), 8, 19, 27),
    "W0025": (49, 0, (15,), 10, 15, 30),
    "W0026": (197, 0, (66,), 38, 39, 105),
    "W0027": (280, 0, (52,), 74, 0, 126),
    "W0028": (287, 0, (30,), 41, 75, 105),
    "W0029": (294, 0, (23,), 28, 71, 94),
    "W0030": (294, 1, (25,), 11, 69, 94),
    "W0031": (340, 0, (41,), 40, 39, 81),
    "W0032": (419, 0, (52, 57), 18, 97, 154),
    "W0033": (678, 0, (40,), 51, 133, 173),
    "W0034": (798, 0, (32,), 22, 99, 131),
}


def _load(case_id: str) -> dict[str, Any]:
    return json.loads((WIKI / f"{case_id}.json").read_text(encoding="utf-8"))


def page_problems(case_id: str, case: dict[str, Any]) -> list[str]:
    """Where a case no longer matches the page values above."""
    unit_id, form, hits, backswing, cooldown, cycle = PAGE[case_id]
    cat = case["query"]["cat"]
    tba = cat["time_between_attacks_frames"]
    out = []
    if (cat["unit_id"], cat["form"]) != (unit_id, form):
        out.append(f"is unit {cat['unit_id']} form {cat['form']}, not {unit_id} form {form}")
    if tuple(h["foreswing_frames"] for h in cat["hits"]) != hits:
        out.append(f"hits at {[h['foreswing_frames'] for h in cat['hits']]}, page {list(hits)}")
    if (tba - 1 if tba > 0 else 0) != cooldown:
        out.append(f"time between attacks {tba} gives cooldown {max(tba - 1, 0)}, page {cooldown}")
    if cat["attack_animation_frames"] != hits[-1] + backswing:
        out.append(f"animation {cat['attack_animation_frames']}, page {hits[-1] + backswing}")
    if case["wiki_value"] != cycle:
        out.append(f"wiki_value {case['wiki_value']}, page {cycle}")
    return out


def rebuild(case_id: str, ds: Dataset, zip_name: str, zip_sha: str | None,
            commit: str) -> dict[str, Any]:
    case = copy.deepcopy(_load(case_id))
    unit_id, form, hits, backswing, _, _ = PAGE[case_id]
    cat = ds.cat(unit_id, form)
    cat["name"] = case["query"]["cat"]["name"]  # the page's (en) name, not a localized one
    cat["attack_animation_frames"] = hits[-1] + backswing
    case["query"]["cat"] = cat
    case["query"]["input_source"] = ds.input_source(CAT_COLUMNS)
    case["query"]["schema_version"] = QUERY_SCHEMA_VERSION
    tba = cat["time_between_attacks_frames"]
    zip_text = f"{zip_name}, SHA-256 {zip_sha}" if zip_sha else zip_name
    case["inputs_from"] = (
        f"Cat row (unit_id {unit_id}, form {form}) from bc-dataset {commit[:7]} "
        f"{ds.region} {ds.game_version}, a dev-only build ({zip_text}); {BCDATA_CREDIT}. "
        f"Its foreswing {list(hits)} and time between attacks {tba} match the page (the "
        f"page's cooldown is {max(tba - 1, 0)}, that is time between attacks minus 1, or 0). "
        f"Attack animation length = last hit {hits[-1]} + backswing {backswing} as the page "
        "shows, since no dataset publishes it.")
    return case


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dataset", help="bc-dataset release zip to take the cat rows from")
    parser.add_argument("--commit", default=None,
                        help="bc-dataset commit of the release (default: the inputs' snapshot)")
    parser.add_argument("--write", action="store_true", help="rewrite the 13 case files")
    args = parser.parse_args(argv)
    problems: list[str] = []
    if args.write:
        if not args.dataset:
            parser.error("--write needs --dataset")
        try:
            ds = Dataset.open(args.dataset)
        except DatasetError as exc:
            print(f"wiki_cycle_cases: {exc}", file=sys.stderr)
            return 2
        path = Path(args.dataset)
        sha = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        commit = args.commit or json.loads(
            (ROOT / "docs" / "inputs" / "bc-dataset" / "PROVENANCE.json")
            .read_text(encoding="utf-8"))["source_commit"]
        cases = {cid: rebuild(cid, ds, path.name, sha, commit) for cid in PAGE}
    else:
        cases = {cid: _load(cid) for cid in PAGE}
    for cid, case in cases.items():
        problems += [f"{cid}: {p}" for p in page_problems(cid, case)]
        value = evaluate(case["query"]).value
        if value != case["wiki_value"]:
            problems.append(f"{cid}: bc-calc gives {value}, the wiki {case['wiki_value']}")
    if problems:
        for line in problems:
            print(f"wiki_cycle_cases: {line}", file=sys.stderr)
        print("wiki_cycle_cases: nothing written; report the difference (docs/MAINTAINING.md)",
              file=sys.stderr)
        return 1
    if args.write:
        for cid, case in cases.items():
            (WIKI / f"{cid}.json").write_text(
                json.dumps(case, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                encoding="utf-8")
        print(f"wiki_cycle_cases: wrote {len(cases)} case(s) from {Path(args.dataset).name}")
        return 0
    print(f"wiki_cycle_cases: ok ({len(cases)} case(s) match the page)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
