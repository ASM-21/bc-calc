"""Copy bc-dataset's committed en sample into fixtures/bc-dataset-sample-en/.

The fixture is a byte-for-byte copy of docs/inputs/bc-dataset/samples/en/*.csv
(the orchestrator's snapshot of bc-dataset, with its own PROVENANCE.json), plus a
PROVENANCE.json written here from that snapshot's PROVENANCE.json and the
sample's _versions table (docs/DECISIONS.md D32). Nothing in the tables is edited.

Examples:
  python tools/vendor_sample.py            check: fail if the fixture differs from the inputs
  python tools/vendor_sample.py --write    copy the inputs' sample and rewrite PROVENANCE.json

Exit codes: 0 ok, 1 the fixture differs from the inputs (check mode), 2 inputs missing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from bc_calc.dataset import BCDATA_CREDIT as CREDIT  # noqa: E402

INPUTS = ROOT / "docs" / "inputs" / "bc-dataset"
SAMPLE_IN = INPUTS / "samples" / "en"
FIXTURE = ROOT / "fixtures" / "bc-dataset-sample-en"
NOTICE = ("Unofficial fan project. Not affiliated with or endorsed by PONOS Corp. The Battle Cats, "
          "its names and its game data are the property of PONOS.")
NOT_READ = ("bc-calc does not read the stage, enemy_abilities and unit_group tables or "
            "enemies.star_code.")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _tables() -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(SAMPLE_IN.glob("*.csv"))}


def provenance(tables: dict[str, bytes], copied_utc: str) -> dict[str, Any]:
    """PROVENANCE.json for the fixture, from the inputs' PROVENANCE.json and _versions."""
    prov = json.loads((INPUTS / "PROVENANCE.json").read_text(encoding="utf-8"))
    versions = list(csv.DictReader(io.StringIO(tables["_versions.csv"].decode("utf-8"))))
    first = versions[0]
    commit = prov["source_commit"]
    return {
        "copied_from": (f"docs/inputs/bc-dataset/samples/en/ (orchestrator snapshot of bc-dataset "
                        f"{commit[:7]}, copied {prov['copied_utc']}; PROVENANCE.json there)"),
        "copied_utc": copied_utc,
        "credit": CREDIT,
        "files_sha256": {name: _sha(data) for name, data in tables.items()},
        "licence": "bc-dataset is Apache-2.0. The game data inside is the property of PONOS.",
        "notice": NOTICE,
        "source_commit": commit,
        "source_path": "samples/en/",
        "source_published": bool(prov.get("published")),
        "source_repo": "https://github.com/ASM-21/bc-dataset",
        "source_tag": prov.get("tag"),
        "upstream": {
            "game_version": first["game_version"],
            "region": first["region"],
            "retrieved_utc": first["retrieved_utc"],
            "source_commit": first["source_commit"],
            "source_name": first["source_name"],
            "source_repo": first["source_repo"],
        },
        "what": (f"A vendored copy of bc-dataset's committed samples for region "
                 f"{first['region']}: the first rows of each table of the {first['region']} "
                 f"{first['game_version']} build (bc-dataset {commit[:7]}, table schema "
                 f"{first['schema_version']}). Real bc-dataset output, used by bc-calc's tests "
                 "and README examples. Not a full table: bc-calc labels results from it partial. "
                 + NOT_READ),
    }


def check() -> list[str]:
    """Differences between the fixture and the inputs' sample (empty when they agree)."""
    problems = []
    tables = _tables()
    have = {p.name for p in FIXTURE.glob("*.csv")}
    for name in sorted(set(tables) | have):
        if name not in have:
            problems.append(f"{name} is in the inputs' sample but not in the fixture")
        elif name not in tables:
            problems.append(f"{name} is in the fixture but not in the inputs' sample")
        elif (FIXTURE / name).read_bytes() != tables[name]:
            problems.append(f"{name} differs from the inputs' sample")
    prov_path = FIXTURE / "PROVENANCE.json"
    if not prov_path.is_file():
        problems.append("fixture PROVENANCE.json is missing")
    else:
        have_prov = json.loads(prov_path.read_text(encoding="utf-8"))
        want = provenance(tables, have_prov.get("copied_utc", ""))
        if have_prov != want:
            keys = sorted(k for k in set(want) | set(have_prov) if want.get(k) != have_prov.get(k))
            problems.append("fixture PROVENANCE.json is stale in: " + ", ".join(keys))
    return problems


def write() -> None:
    tables = _tables()
    for p in FIXTURE.glob("*.csv"):
        if p.name not in tables:
            p.unlink()
    for name, data in tables.items():
        (FIXTURE / name).write_bytes(data)
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    text = json.dumps(provenance(tables, stamp), indent=2, ensure_ascii=False, sort_keys=True)
    (FIXTURE / "PROVENANCE.json").write_text(text + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="copy and rewrite PROVENANCE.json")
    args = parser.parse_args(argv)
    if not SAMPLE_IN.is_dir() or not (INPUTS / "PROVENANCE.json").is_file():
        print(f"vendor_sample: {SAMPLE_IN} or its PROVENANCE.json is missing", file=sys.stderr)
        return 2
    if args.write:
        FIXTURE.mkdir(parents=True, exist_ok=True)
        write()
        print(f"vendor_sample: wrote {FIXTURE.relative_to(ROOT)}")
        return 0
    problems = check()
    for line in problems:
        print(f"vendor_sample: {line}", file=sys.stderr)
    if problems:
        print("vendor_sample: run `python tools/vendor_sample.py --write`", file=sys.stderr)
        return 1
    print("vendor_sample: fixture matches docs/inputs/bc-dataset/samples/en/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
