"""Generate the formula pages from src/bc_calc/formulas.json.

Writes docs/FORMULAS.md (the index with a status column), one page per formula in
docs/formulas/<id>.md, and the per-formula table between the generated markers in
docs/ACCURACY.md. Worked examples are computed here by bc-calc itself from the
inputs listed in EXAMPLES, so no number on these pages is typed by hand
(spec section 7, CLAUDE.md A6).

Examples:
  python tools/formula_docs.py            check: fail if a generated page is stale
  python tools/formula_docs.py --write    rewrite the pages

Exit codes: 0 ok, 1 a page is stale or missing (check mode).
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from bc_calc import registry  # noqa: E402
from bc_calc.dataset import BCDATA_CREDIT, Dataset  # noqa: E402
from bc_calc.labels import BASIS_EXPLANATION, STATUS_EXPLANATION, Basis, Status  # noqa: E402
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate  # noqa: E402
from bc_calc.result import Result  # noqa: E402
from tests.corpus import TIERS, load_tier  # noqa: E402

DOCS = ROOT / "docs"
PAGES = DOCS / "formulas"
SAMPLE = ROOT / "fixtures" / "bc-dataset-sample-en"
ACC_BEGIN = "<!-- generated:formula-table begin (tools/formula_docs.py) -->"
ACC_END = "<!-- generated:formula-table end -->"
Q_LINK = "../OPEN_QUESTIONS.md"
TREASURES = {"attack": 300, "health": 300, "fruit": {}}


def _sample_queries() -> dict[str, tuple[dict[str, Any], str]]:
    """Example queries, each with a sentence saying where its inputs come from."""
    ds = Dataset.open(SAMPLE)
    real = ("Inputs: real bc-dataset rows from the vendored sample "
            f"(fixtures/bc-dataset-sample-en/, {ds.region} {ds.game_version}; "
            f"credit: {BCDATA_CREDIT}).")
    cat0 = ds.cat(0, 0)
    unit2 = ds.cat(2, 0)
    enemy4 = ds.enemy(4)
    enemy4.update(star=0, abilities=[])
    stated = ["enemy 4 has no star and no ability bc-calc does not model."]
    red = {"name": "a hypothetical enemy with the red trait", "enemy_id": None, "hp": 1,
           "hits": [{"attack": 0}], "traits": ["red"], "star": 0, "abilities": []}
    metal = dict(red, name="a hypothetical enemy with the metal trait", traits=["metal"])
    ref = json.loads((ROOT / "tests" / "reference" / "R0026.json").read_text())["query"]["cat"]
    base = {"schema_version": QUERY_SCHEMA_VERSION, "treasures": TREASURES}

    def with_ability(cat: dict[str, Any], name: str, chance: int | None = None,
                     traits: list[str] | None = None) -> dict[str, Any]:
        out = copy.deepcopy(cat)
        out["abilities"] = [{"name": name, "chance_pct": chance}]
        out["name"] = f"unit {cat['unit_id']} form {cat['form']} with a SYNTHETIC {name}"
        for hit in out["hits"]:
            hit["abilities_apply"] = True
        if traits is not None:
            out["target_traits"] = traits
        return out

    synthetic = ("Inputs: real bc-dataset rows from the vendored sample, plus a SYNTHETIC "
                 "ability added to a form that does not have it, because no form whose stats "
                 "are in the committed sample has this ability. The arithmetic is real; the "
                 "unit is not. "
                 f"Credit for the real rows: {BCDATA_CREDIT}.")
    qs: dict[str, tuple[dict[str, Any], str]] = {
        "cat_hp": ({**base, "quantity": "cat_hp", "cat": cat0,
                    "levels": {"base": 10, "plus": 0}}, real),
        "cat_attack": ({**base, "quantity": "cat_attack", "cat": cat0, "hit_index": 0,
                        "levels": {"base": 10, "plus": 0}}, real),
        "hit_vs_red": ({**base, "quantity": "hit_damage", "cat": unit2, "enemy": red,
                        "levels": {"base": 20, "plus": 0}}, real
                       + " The enemy is hypothetical: only its red trait is used."),
        "burst_vs_red": ({**base, "quantity": "burst", "cat": unit2, "enemy": red,
                          "levels": {"base": 20, "plus": 0}}, real
                         + " The enemy is hypothetical: only its red trait is used."),
        "dps": ({**base, "quantity": "dps", "cat": dict(cat0, attack_animation_frames=ref[
            "attack_animation_frames"]), "enemy": dict(red, traits=[]),
                 "levels": {"base": 10, "plus": 0}},
                real + " The attack animation length (18 frames) is the one reference case "
                "R0026 derives from battlecatsinfo's data; bc-dataset does not publish it."),
        "dps_supplied": ({**base, "quantity": "dps", "cat": dict(cat0,
                         attack_interval_frames=37), "enemy": dict(red, traits=[]),
                          "levels": {"base": 10, "plus": 0}},
                         real + " The attack interval (37 frames) is supplied as a caller "
                         "would supply it; here it is the value of reference case R0026."),
        "enemy": ({"schema_version": QUERY_SCHEMA_VERSION, "quantity": "enemy_hp",
                   "enemy": enemy4, "assumptions": stated,
                   "magnification": {"hp_pct": 250, "attack_pct": 250, "crown_pct": 100}},
                  real + " The magnification (250%) is an example stage value."),
        "enemy_attack": ({"schema_version": QUERY_SCHEMA_VERSION, "quantity": "enemy_attack",
                          "enemy": enemy4, "assumptions": stated,
                          "magnification": {"hp_pct": 250, "attack_pct": 250,
                                            "crown_pct": 100}},
                         real + " The magnification (250%) is an example stage value."),
        "taken_strong": ({**base, "quantity": "damage_taken", "cat": unit2, "enemy": enemy4,
                          "assumptions": stated,
                          "magnification": {"hp_pct": 100, "attack_pct": 100,
                                            "crown_pct": 100},
                          "levels": {"base": 20, "plus": 0}}, real),
        "massive": ({**base, "quantity": "hit_damage", "enemy": red,
                     "cat": with_ability(cat0, "massive_damage", traits=["red"]),
                     "levels": {"base": 10, "plus": 0}}, synthetic),
        "insane": ({**base, "quantity": "hit_damage", "enemy": red,
                    "cat": with_ability(cat0, "insane_damage", traits=["red"]),
                    "levels": {"base": 10, "plus": 0}}, synthetic),
        "resistant": ({**base, "quantity": "damage_taken", "enemy": enemy4,
                       "assumptions": stated,
                       "cat": with_ability(cat0, "resistant", traits=["red"]),
                       "levels": {"base": 10, "plus": 0}}, synthetic),
        "insanely_tough": ({**base, "quantity": "damage_taken", "enemy": enemy4,
                            "assumptions": stated,
                            "cat": with_ability(cat0, "insanely_tough", traits=["red"]),
                            "levels": {"base": 10, "plus": 0}}, synthetic),
        "critical": ({**base, "quantity": "burst", "enemy": dict(red, traits=[]),
                      "cat": with_ability(cat0, "critical", chance=50),
                      "levels": {"base": 10, "plus": 0}}, synthetic),
        "critical_hit": ({**base, "quantity": "hit_damage", "enemy": dict(red, traits=[]),
                          "cat": with_ability(cat0, "critical", chance=50), "critical": True,
                          "levels": {"base": 10, "plus": 0}}, synthetic
                         + " The hit is asked for as a critical hit (`critical: true`)."),
        "metal": ({**base, "quantity": "hit_damage", "cat": cat0, "enemy": metal,
                   "levels": {"base": 10, "plus": 0}}, real
                  + " The enemy is hypothetical: only its metal trait is used."),
    }
    return qs


# Which example shows each formula best (the first query whose steps use it).
PREFERRED = {
    "massive_attack": "massive", "insane_attack": "insane", "resistant_defense": "resistant",
    "insanely_tough_defense": "insanely_tough", "critical_hit": "critical_hit",
    "expected_critical": "critical", "metal_hit": "metal", "strong_defense": "taken_strong",
    "damage_taken": "taken_strong", "attack_interval_supplied": "dps_supplied",
    "enemy_attack": "enemy_attack",
}
NO_EXAMPLE = {
    "tba_frames": "No worked example: bc-dataset applies this step itself when it builds "
                  "unit_form_stats.time_between_attacks_frames, so bc-calc reads the result "
                  "and does not repeat the step (docs/DECISIONS.md I6).",
}


def _source_link(src: dict[str, Any]) -> str:
    url, commit, path, lines = src["url"], src["commit"], src["path"], src["lines"]
    if src["tier"] == "S3":
        return f"[{path}]({url}) (permanent revision link)"
    if commit and url.startswith("https://github.com/"):
        anchor = ""
        if lines and re.fullmatch(r"[0-9]+(-[0-9]+)?", lines):
            a, _, b = lines.partition("-")
            anchor = f"#L{a}" + (f"-L{b}" if b else "")
        link = f"{url}/blob/{commit}/{path}{anchor}"
        text = f"`{path}`" + (f" lines {lines}" if lines else "")
        return f"[{text}]({link}) at `{commit[:8]}`"
    return f"{url} `{path}`" + (f" lines {lines}" if lines else "")


def _tier_counts() -> tuple[dict[str, dict[str, int]], dict[str, int]]:
    per: dict[str, dict[str, int]] = {fid: {t: 0 for t in TIERS} for fid in registry.formulas()}
    totals = {t: 0 for t in TIERS}
    for tier in TIERS:
        for case in load_tier(tier):
            totals[tier] += 1
            try:
                result = evaluate(case.query)
            except Exception:  # noqa: S112 (an error case uses no formula to the end)
                continue
            for fid in result.formula_ids:
                per[fid][tier] += 1
    return per, totals


def _unit_tests() -> dict[str, list[str]]:
    """Formula id -> unit test files of the modules that emit it."""
    out: dict[str, list[str]] = {}
    for module in sorted((ROOT / "src" / "bc_calc").glob("*.py")):
        text = module.read_text(encoding="utf-8")
        test = ROOT / "tests" / "unit" / f"test_{module.stem}.py"
        for fid in registry.formulas():
            if f'"{fid}"' in text and test.exists():
                out.setdefault(fid, []).append(test.relative_to(ROOT).as_posix())
    return out


def _example(fid: str, queries: dict[str, tuple[dict[str, Any], str]]) -> list[str]:
    if fid in NO_EXAMPLE:
        return [NO_EXAMPLE[fid]]
    order = [PREFERRED[fid]] if fid in PREFERRED else []
    order += [k for k in queries if k not in order]
    for key in order:
        query, where = queries[key]
        result: Result = evaluate(query)
        steps = list(result.steps) + (list(result.expected.steps) if result.expected else [])
        for i, step in enumerate(steps):
            if step.formula_id == fid:
                shown = steps[: i + 1]
                lines = [where, "", f"Query: `{query['quantity']}` ({key}). Steps up to this "
                         "formula, as `bc-calc explain` prints them:", "", "```text"]
                lines += [s.explain(n) for n, s in enumerate(shown, start=1)]
                lines += ["```", ""]
                return lines
    return ["No worked example: no example query reaches this formula."]


def _status_text(f: registry.Formula) -> str:
    return f"`{f.status_label}`: {f.status_note}"


def build() -> dict[Path, str]:
    queries = _sample_queries()
    per, totals = _tier_counts()
    unit = _unit_tests()
    files: dict[Path, str] = {}
    index = [
        "# Formulas",
        "",
        "Every formula bc-calc implements, with its verification status. Generated by "
        "`tools/formula_docs.py` from `src/bc_calc/formulas.json`; do not edit by hand.",
        "",
        "Statuses (CLAUDE.md A3):",
        "",
    ]
    index += [f"- `{s}`: {STATUS_EXPLANATION[s]}" for s in Status]
    index += [f"- `cross-checked*`: {registry.CROSS_CHECKED_UNPROVEN}",
              f"- `cross-checked*` with a wiki source: {registry.CROSS_CHECKED_UNPROVEN_WIKI}", "",
              "| Formula | Title | Status | Basis | Golden | Reference | Wiki | Regression |",
              "|---|---|---|---|---|---|---|---|"]
    acc = ["| Formula | Status | Golden | Reference | Wiki | Regression |",
           "|---|---|---|---|---|---|"]
    for fid, f in registry.formulas().items():
        raw = f.raw
        c = per[fid]
        index.append(f"| [`{fid}`](formulas/{fid}.md) | {f.title} | `{f.status_label}` | "
                     f"`{f.basis}` | {c['golden']} | {c['reference']} | {c['wiki']} | "
                     f"{c['regression']} |")
        acc.append(f"| [`{fid}`](formulas/{fid}.md) | `{f.status_label}` | {c['golden']} | "
                   f"{c['reference']} | {c['wiki']} | {c['regression']} |")
        page = [f"# `{fid}`: {f.title}", "",
                "Generated by `tools/formula_docs.py` from `src/bc_calc/formulas.json`. "
                "Index: [FORMULAS.md](../FORMULAS.md).", "",
                f"**Status:** {_status_text(f)}", "",
                f"**Basis:** `{f.basis}`: {BASIS_EXPLANATION[Basis(f.basis)]}", "",
                "## Statement", "", raw["statement"], "",
                "## Equation", "", "```text", raw["equation"], "```", "",
                "## Inputs", ""]
        if raw["inputs"]:
            page += ["| Input | Unit | Meaning |", "|---|---|---|"]
            page += [f"| `{i['name']}` | {i['unit'] or 'none'} | {i['description']} |"
                     for i in raw["inputs"]]
        else:
            page.append("None.")
        page += ["", f"Output unit: {raw['output_unit'] or 'none'}.", "",
                 "## Rounding", "", raw["rounding"], "",
                 "## Worked example", ""]
        page += _example(fid, queries)
        page += ["## Sources", ""]
        if raw["sources"]:
            for s in raw["sources"]:
                line = (f"- {s['tier']}, {s['name']} (licence {s['licence']}): "
                        f"{_source_link(s)}")
                if s.get("note"):
                    line += f". {s['note']}"
                page.append(line)
        else:
            page.append("- None: the value comes from the caller, who is the source.")
        page += ["", "## Known limits", ""]
        page += [f"- {lim}" for lim in raw["limits"]] or ["- None recorded."]
        page += ["", "## Open questions", ""]
        page += ([f"- [{q}]({Q_LINK}) in docs/OPEN_QUESTIONS.md" for q in raw["open_questions"]]
                 or ["- None."])
        if raw.get("wiki_check"):
            page += ["", "## What a wiki read could settle", "", raw["wiki_check"]]
        page += ["", "## Tests", "",
                 f"- Golden cases using it: {c['golden']} (in-game observations).",
                 f"- Reference cases using it: {c['reference']} (another program agrees).",
                 f"- Wiki example cases using it: {c['wiki']} (a wiki page's worked example "
                 "agrees; not an in-game observation).",
                 f"- Regression cases using it: {c['regression']} (bc-calc's own earlier "
                 "output; proves nothing about the game).",
                 ]
        page += [f"- Unit tests: `{t}`" for t in unit.get(fid, [])]
        page.append("- `tests/unit/test_registry.py` checks that the code uses this id.")
        files[PAGES / f"{fid}.md"] = "\n".join(page) + "\n"
    index += ["", f"Cases per tier in total: golden {totals['golden']}, reference "
              f"{totals['reference']}, wiki {totals['wiki']}, regression "
              f"{totals['regression']}. A case counts for "
              "a formula when its calculation uses that formula."]
    files[DOCS / "FORMULAS.md"] = "\n".join(index) + "\n"
    acc_path = DOCS / "ACCURACY.md"
    text = acc_path.read_text(encoding="utf-8")
    if ACC_BEGIN not in text or ACC_END not in text:
        raise SystemExit("formula_docs: docs/ACCURACY.md lacks the generated markers")
    head, rest = text.split(ACC_BEGIN, 1)
    _, tail = rest.split(ACC_END, 1)
    files[acc_path] = head + ACC_BEGIN + "\n" + "\n".join(acc) + "\n" + ACC_END + tail
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--write", action="store_true", help="rewrite the generated pages")
    args = parser.parse_args(argv)
    files = build()
    stale = []
    expected_pages = {p for p in files if p.parent == PAGES}
    extra = [p for p in PAGES.glob("*.md") if p not in expected_pages] if PAGES.exists() else []
    for path, text in files.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != text:
            if args.write:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            else:
                stale.append(path.relative_to(ROOT).as_posix())
    for path in extra:
        if args.write:
            path.unlink()
        else:
            stale.append(path.relative_to(ROOT).as_posix() + " (no such formula)")
    if stale:
        print("formula_docs: stale: " + ", ".join(stale)
              + ". What to do: run python tools/formula_docs.py --write and commit.",
              file=sys.stderr)
        return 1
    print(f"formula_docs: {'wrote' if args.write else 'ok'} ({len(expected_pages)} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
