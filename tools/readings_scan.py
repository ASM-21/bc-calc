"""Scan a bc-dataset release: how often does bc-calc answer, and why does it refuse?

For every form with stats, at every level from 1 to max_level + max_plus_level,
with attack and health treasures 0 and 300, it computes health and the attack of
every hit and counts how often the sourced readings disagree (ReadingsDisagree,
docs/DECISIONS.md D18). It also counts which forms bc-calc can give burst damage
for against a hypothetical enemy with the form's own target traits, and why the
others raise.

The summary is written to docs/scans/readings-<region>-<game_version>.json
(schemas/readings_scan.schema.json). Numbers in the docs about it come from that
file through `make claims`. The release zip is not committed; the summary
records which tables it was made from.

Examples:
  python tools/readings_scan.py path/to/bc-dataset-en-15.6.1.zip
  python tools/readings_scan.py a.zip b.zip --out-dir /tmp/scans

Exit codes: 0 ok, 2 the dataset could not be read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc import __version__, damage  # noqa: E402
from bc_calc.dataset import Dataset, DatasetError  # noqa: E402
from bc_calc.errors import ReadingsDisagree, UnsupportedMechanic  # noqa: E402
from bc_calc.model import CatForm, Enemy, Levels, Matchup, Treasures  # noqa: E402
from bc_calc.stats import _scaled_stat  # noqa: E402

TREASURES = (0, 300)


def scan(ds: Dataset) -> dict[str, Any]:
    stat_total = 0
    stat_disagree = 0
    disagree_forms = set()
    burst = Counter()
    for unit_id, form in ds.forms():
        data = ds.cat(unit_id, form)
        cat = CatForm.from_dict(data)
        top = (cat.max_level or 1) + (cat.max_plus_level or 0)
        bases = [cat.hp] + [h.attack for h in cat.hits]
        for level in range(1, top + 1):
            base_level = min(level, cat.max_level or level)
            levels = Levels(base_level, level - base_level)
            for treasure in TREASURES:
                for base in bases:
                    stat_total += 1
                    try:
                        _scaled_stat(base, cat, levels, treasure, "stat", "Treasure")
                    except ReadingsDisagree:
                        stat_disagree += 1
                        disagree_forms.add((unit_id, form))
        enemy = Enemy(hp=1, hit_attacks=(0,), traits=cat.target_traits, abilities=frozenset())
        matchup = Matchup(cat, Levels(cat.max_level or 1), Treasures(300, 300), enemy)
        try:
            damage.burst(matchup)
            burst["answered"] += 1
        except ReadingsDisagree:
            burst["readings_disagree"] += 1
        except UnsupportedMechanic as exc:
            text = str(exc)
            if "per-hit ability flags" in text:
                burst["needs_ability_hits"] += 1
            else:
                burst["unmodeled_ability"] += 1
    forms = len(ds.forms())
    return {
        "forms": forms,
        "stat_calculations": stat_total,
        "stat_readings_disagree": stat_disagree,
        "forms_with_a_disagreement": len(disagree_forms),
        "burst_answered": burst["answered"],
        "burst_needs_ability_hits": burst["needs_ability_hits"],
        "burst_unmodeled_ability": burst["unmodeled_ability"],
        "burst_readings_disagree": burst["readings_disagree"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("zips", nargs="+", help="bc-dataset release zip(s)")
    parser.add_argument("--out-dir", default=str(ROOT / "docs" / "scans"))
    args = parser.parse_args(argv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for path in args.zips:
        try:
            ds = Dataset.open(path)
        except DatasetError as exc:
            print(f"readings_scan: {exc}", file=sys.stderr)
            return 2
        source = ds.input_source()
        source.pop("column_status")
        source.pop("column_independence_unproven")
        source.pop("data_credit")
        zip_sha = (hashlib.sha256(Path(path).read_bytes()).hexdigest()
                   if Path(path).is_file() else None)
        summary = {
            "schema_version": "1.1.0",
            "release_zip": Path(path).name,
            "release_zip_sha256": zip_sha,
            "bc_calc_version": __version__,
            "scanned_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "treasures": list(TREASURES),
            "input_source": source,
            "counts": scan(ds),
        }
        out = out_dir / f"readings-{ds.region}-{ds.game_version}.json"
        out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"readings_scan: wrote {out}: {summary['counts']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
