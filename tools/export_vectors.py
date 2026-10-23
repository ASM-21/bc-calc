"""Export every golden, reference and regression case as language-neutral test vectors.

A port of bc-calc to another language passes when it returns expected_value
(or raises expected_error) for every vector (docs/PORTING.md). Each vector keeps
its tier, so a port can see which cases are evidence about the game (golden),
agreement with another program (reference) or bc-calc's own earlier output
(regression, which proves nothing about the game).

Examples:
  python tools/export_vectors.py           check: fail if tests/vectors/vectors.json is stale
  python tools/export_vectors.py --write   rewrite tests/vectors/vectors.json

Exit codes: 0 ok, 1 the vectors file is stale (check mode).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from bc_calc import __version__  # noqa: E402
from tests.corpus import TIERS, load_tier  # noqa: E402

OUT = ROOT / "tests" / "vectors" / "vectors.json"


def build() -> str:
    cases = []
    for tier in TIERS:
        for case in load_tier(tier):
            # input_source and assumptions only label a result; they never change its
            # value, so vectors leave them out to stay small (docs/PORTING.md).
            query = {k: v for k, v in case.query.items()
                     if k not in ("input_source", "assumptions")}
            cases.append({
                "case_id": case.case_id,
                "tier": tier,
                "query": query,
                "expected_value": case.expected_value,
                "expected_error": case.expected_error,
            })
    # One case per line: valid JSON, small, and readable in a diff.
    head = json.dumps({"bc_calc_version": __version__, "schema_version": "1.0.0"},
                      sort_keys=True)[:-1]
    lines = [json.dumps(c, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
             for c in cases]
    return head + ', "cases": [\n' + ",\n".join(lines) + "\n]}\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="rewrite tests/vectors/vectors.json")
    args = parser.parse_args(argv)
    text = build()
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text, encoding="utf-8")
        print(f"export_vectors: wrote {OUT.relative_to(ROOT).as_posix()}")
        return 0
    current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    if current != text:
        print("export_vectors: tests/vectors/vectors.json is stale. What to do: run "
              "python tools/export_vectors.py --write and commit.", file=sys.stderr)
        return 1
    print("export_vectors: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
