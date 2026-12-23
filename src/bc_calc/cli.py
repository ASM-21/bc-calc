"""bc-calc command line: stats, dps, burst, explain, formulas.

Exit codes (also in docs/CLI.md):
  0  ok
  2  bad arguments or input (for example a level above the unit's maximum)
  3  the dataset is missing, damaged or in a format this bc-calc does not read
  4  bc-calc gives no number on purpose: the calculation needs a mechanic it does
     not model, a value the dataset does not publish, or the sources disagree
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

from bc_calc import __version__, registry
from bc_calc.dataset import BCDATA_CREDIT, CAT_COLUMNS, ENEMY_COLUMNS, Dataset, DatasetError
from bc_calc.errors import BcCalcError, InputError, UnsupportedMechanic
from bc_calc.labels import (
    CROSS_CHECKED_UNPROVEN,
    CROSS_CHECKED_UNPROVEN_WIKI,
    STATUS_EXPLANATION,
    Status,
)
from bc_calc.model import IGNORED_FOR_DAMAGE
from bc_calc.query import QUERY_SCHEMA_VERSION, evaluate
from bc_calc.result import Result, exact_text, source_line

EXIT_OK, EXIT_INPUT, EXIT_DATASET, EXIT_UNSUPPORTED = 0, 2, 3, 4
SAMPLE = "fixtures/bc-dataset-sample-en"
SAFETY = ("bc-calc never asks for, stores or sends transfer codes, confirmation codes or "
          "any account data.")
# fieryhenry's credit, in his words, in --help and --version (docs/DECISIONS.md D51, D55).
# Plain text results keep the short `input:` line; JSON carries it in input_source.data_credit.
CREDIT_LINE = f"Data credit: {BCDATA_CREDIT}."

STATS_EXAMPLES = f"""examples:
  bc-calc stats --dataset {SAMPLE} --unit 0 --form 0 --level 10
  bc-calc stats --dataset {SAMPLE} --unit 2 --form 2 --level 20 --plus 10 --json
"""
DPS_EXAMPLES = f"""examples:
  bc-calc dps --dataset {SAMPLE} --unit 2 --form 0 --level 20 --enemy-traits black --interval 40
  bc-calc dps --dataset {SAMPLE} --unit 0 --form 0 --level 10 --enemy 0 \\
      --animation-frames 18 --explain
"""
BURST_EXAMPLES = f"""examples:
  bc-calc burst --dataset {SAMPLE} --unit 6 --form 0 --level 20 --enemy-traits red
  bc-calc burst --dataset {SAMPLE} --unit 3 --form 2 --level 20 --print-query > my-query.json
"""
EXPLAIN_EXAMPLES = """examples:
  bc-calc explain --query fixtures/SYNTHETIC_cat_hp_query.json
  bc-calc explain --query my-query.json --json
"""
FORMULAS_EXAMPLES = """examples:
  bc-calc formulas
  bc-calc formulas --json
"""


def _add_common(p: argparse.ArgumentParser, needs_enemy: bool, needs_timing: bool) -> None:
    src = p.add_argument_group("inputs from bc-dataset (or use --query)")
    src.add_argument("--dataset", metavar="PATH",
                     help="bc-dataset release zip, extracted release folder, or folder of "
                          "table CSVs")
    src.add_argument("--unit", type=int, metavar="ID", help="unit_id (0 is the Cat)")
    src.add_argument("--form", type=int, metavar="N", default=None,
                     help="form index: 0 normal, 1 evolved, 2 true, 3 ultra")
    src.add_argument("--level", type=int, metavar="N", help="base level")
    src.add_argument("--plus", type=int, metavar="N", default=0, help="plus level (default 0)")
    src.add_argument("--attack-treasure", type=int, default=300, metavar="N",
                     help="attack treasure, 0 to 300 (default 300, shown in the output)")
    src.add_argument("--health-treasure", type=int, default=300, metavar="N",
                     help="health treasure, 0 to 300 (default 300, shown in the output)")
    src.add_argument("--fruit", action="append", default=[], metavar="TRAIT=N",
                     help="fruit treasure for a trait, for example red=300 (repeatable; "
                          "default 0, shown in the output when an enemy is involved)")
    src.add_argument("--ability-hits", metavar="LIST",
                     help="hits (from 0) the form's abilities apply to, for example 0 or "
                          "0,2; bc-dataset does not publish this (needed for critical)")
    if needs_enemy:
        en = p.add_argument_group("enemy (pick one)")
        en.add_argument("--enemy", type=int, metavar="ID", help="enemy_id from the dataset")
        en.add_argument("--enemy-traits", metavar="LIST",
                        help="a hypothetical enemy with these traits and no abilities, for "
                             "example red,floating (its health does not matter here)")
        en.add_argument("--plain-enemy", action="store_true",
                        help="state that the --enemy has no star and no ability bc-calc does "
                             "not model, where the dataset cannot say (for example past the "
                             "cut of a sample; check the wiki). A full release says it itself")
    if needs_timing:
        tm = p.add_argument_group("attack timing (one is needed; bc-dataset has neither)")
        tm.add_argument("--interval", type=int, metavar="FRAMES",
                        help="attack interval in frames from another tool, used as given")
        tm.add_argument("--animation-frames", type=int, metavar="FRAMES",
                        help="length of the attack animation in frames")
    out = p.add_argument_group("output")
    out.add_argument("--query", metavar="FILE",
                     help="read the whole query from a JSON file instead (schemas/"
                          "query.schema.json); '-' reads standard input")
    out.add_argument("--json", action="store_true", help="print JSON results")
    out.add_argument("--explain", action="store_true", help="print every step")
    out.add_argument("--print-query", action="store_true",
                     help="print the JSON query instead of running it")


class _VersionAction(argparse.Action):
    """--version: the version, then the data credit on its own line (D55)."""

    def __call__(self, parser, namespace, values, option_string=None):  # noqa: ANN001
        print(f"bc-calc {__version__}\n{CREDIT_LINE}")
        parser.exit(EXIT_OK)


def _epilog(examples: str) -> str:
    return f"{examples}\n{CREDIT_LINE}\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bc-calc",
        description="Battle Cats stats, damage and DPS with every step explained and every "
                    "formula labeled by how well it is verified. " + SAFETY,
        epilog="Exit codes: 0 ok; 2 bad input; 3 dataset missing or damaged; 4 no number on "
               "purpose (unsupported mechanic, unpublished value, or sources disagree). "
               "Docs: docs/CLI.md. " + CREDIT_LINE,
    )
    parser.add_argument("--version", action=_VersionAction, nargs=0,
                        help="show the version and the data credit, and exit")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    fmt = argparse.RawDescriptionHelpFormatter

    p = sub.add_parser("stats", help="cat health and attack at a level, with treasures",
                       description="Cat health and the attack of each hit at a level, with "
                                   "treasures.", epilog=_epilog(STATS_EXAMPLES),
                       formatter_class=fmt)
    _add_common(p, needs_enemy=False, needs_timing=False)

    p = sub.add_parser("dps", help="sustained damage per second against an enemy",
                       description="Damage per second against an enemy, attacking without "
                                   "interruption. Needs an attack interval or animation "
                                   "length, because bc-dataset does not publish one.",
                       epilog=_epilog(DPS_EXAMPLES), formatter_class=fmt)
    _add_common(p, needs_enemy=True, needs_timing=True)

    p = sub.add_parser("burst", help="damage of one full attack against an enemy",
                       description="Damage of one full attack (all hits) against an enemy.",
                       epilog=_epilog(BURST_EXAMPLES), formatter_class=fmt)
    _add_common(p, needs_enemy=True, needs_timing=False)

    p = sub.add_parser("explain", help="run a JSON query and print every step",
                       description="Run a query from a JSON file (schemas/query.schema.json) "
                                   "and print every step.",
                       epilog=_epilog(EXPLAIN_EXAMPLES), formatter_class=fmt)
    p.add_argument("--query", required=True, metavar="FILE",
                   help="JSON query file; '-' reads standard input")
    p.add_argument("--json", action="store_true", help="print the JSON result")

    p = sub.add_parser("formulas", help="list every formula with its status",
                       description="List every formula with its verification status.",
                       epilog=_epilog(FORMULAS_EXAMPLES), formatter_class=fmt)
    p.add_argument("--json", action="store_true", help="print JSON")
    return parser


# Building queries ----------------------------------------------------------------------


def _ints(text: str, what: str) -> list[int]:
    try:
        return [int(x) for x in text.split(",") if x.strip() != ""]
    except ValueError:
        raise InputError(f"{what} must be whole numbers separated by commas, got {text!r}.") \
            from None


def _fruit(items: Sequence[str]) -> dict[str, int]:
    fruit: dict[str, int] = {}
    for item in items:
        trait, sep, value = item.partition("=")
        if not sep:
            raise InputError(f"--fruit takes TRAIT=N, for example red=300; got {item!r}.")
        trait = trait.strip()
        if trait in fruit:
            raise InputError(f"--fruit gives {trait!r} more than once; give each trait once.")
        numbers = _ints(value, f"--fruit {trait}") if value.strip() else [0]
        if len(numbers) != 1:
            raise InputError(f"--fruit {trait} takes one whole number, for example "
                             f"{trait}=300; got {value!r}.")
        fruit[trait] = numbers[0]
    return fruit


def _read_query(path: str) -> dict[str, Any]:
    try:
        text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise InputError(f"cannot read the query file {path}: {exc.strerror}.") from None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"{path} is not valid JSON (line {exc.lineno}): {exc.msg}.") from None
    if not isinstance(data, dict):
        raise InputError(f"{path} must hold one JSON object (a query).")
    return data


def _base_query(args: argparse.Namespace, quantity: str,
                ds: Dataset) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    for name in ("unit", "form", "level"):
        if getattr(args, name) is None:
            raise InputError(f"--{name} is needed with --dataset (or pass --query FILE).")
    cat = ds.cat(args.unit, args.form)
    assumptions: list[str] = []
    if args.ability_hits is not None:
        chosen = set(_ints(args.ability_hits, "--ability-hits"))
        bad = sorted(i for i in chosen if not 0 <= i < len(cat["hits"]))
        if bad:
            raise InputError(f"--ability-hits names hit(s) {bad}, but the form has "
                             f"{len(cat['hits'])} hit(s), numbered from 0.")
        for i, hit in enumerate(cat["hits"]):
            hit["abilities_apply"] = i in chosen
        assumptions.append(
            f"abilities apply to hit(s) {', '.join(str(i) for i in sorted(chosen)) or 'none'} "
            f"of unit {args.unit} form {args.form} (per-hit flags are not in bc-dataset)."
        )
    query: dict[str, Any] = {
        "schema_version": QUERY_SCHEMA_VERSION,
        "quantity": quantity,
        "cat": cat,
        "levels": {"base": args.level, "plus": args.plus},
        "treasures": {"attack": args.attack_treasure, "health": args.health_treasure,
                      "fruit": _fruit(args.fruit)},
        "assumptions": assumptions,
    }
    columns = list(CAT_COLUMNS)
    if hasattr(args, "enemy"):
        columns += _add_enemy(args, query, ds, assumptions)
    if hasattr(args, "interval"):
        if args.interval is not None and args.animation_frames is not None:
            raise InputError("give --interval or --animation-frames, not both.")
        cat["attack_interval_frames"] = args.interval
        cat["attack_animation_frames"] = args.animation_frames
    query["input_source"] = ds.input_source(columns)
    return query, columns


def _add_enemy(args: argparse.Namespace, query: dict[str, Any], ds: Dataset,
               assumptions: list[str]) -> list[tuple[str, str]]:
    if args.enemy is not None and args.enemy_traits is not None:
        raise InputError("give --enemy or --enemy-traits, not both.")
    if args.enemy is not None:
        enemy = ds.enemy(args.enemy)
        columns = list(ENEMY_COLUMNS)
        if enemy["star"] is not None:
            columns.append(("enemies", "star_code"))
        if enemy["abilities"] is not None:
            columns.append(("enemy_abilities", "ability"))
        if args.plain_enemy:
            unmodeled = [a for a in enemy["abilities"] or [] if a not in IGNORED_FOR_DAMAGE]
            if enemy["star"] or unmodeled:
                found = []
                if enemy["star"]:
                    found.append(f"star_code {enemy['star']}")
                if unmodeled:
                    found.append("abilities " + ", ".join(unmodeled))
                raise InputError(
                    f"--plain-enemy says enemy {args.enemy} has no star and no ability, but "
                    f"{ds.label} lists {' and '.join(found)} for it (D57). Drop --plain-enemy."
                )
            stated = []
            if enemy["star"] is None:
                enemy["star"] = 0
                stated.append("no star")
            if enemy["abilities"] is None:
                enemy["abilities"] = []
                stated.append("no ability bc-calc does not model")
            if stated:
                assumptions.append(
                    f"enemy {args.enemy} has {' and '.join(stated)} (stated with "
                    "--plain-enemy: the dataset cannot say, D57)."
                )
        query["enemy"] = enemy
        return columns
    if args.plain_enemy:
        raise InputError("--plain-enemy goes with --enemy ID.")
    traits = [t.strip() for t in (args.enemy_traits or "").split(",") if t.strip()]
    query["enemy"] = {
        "name": "a hypothetical enemy with " + (", ".join(traits) or "no") + " trait(s)",
        "enemy_id": None, "hp": 1, "hits": [{"attack": 0}], "traits": traits, "star": 0,
        "abilities": [],
    }
    assumptions.append("the enemy is hypothetical: only its traits are used; it has no "
                       "abilities.")
    return []


# Output ---------------------------------------------------------------------------------


def _num(value: Any) -> str:
    if isinstance(value, Fraction) and value.denominator != 1:
        return f"{float(value):.2f}"
    return exact_text(value)


def _status(result: Result) -> str:
    return result.status_label


def _table(rows: list[list[str]]) -> str:
    widths = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    lines = []
    for row in rows:
        cells = [c.rjust(w) if i == 1 else c.ljust(w) for i, (c, w) in
                 enumerate(zip(row, widths, strict=True))]
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines)


def _header(query: dict[str, Any]) -> list[str]:
    lines = []
    cat = query.get("cat")
    if cat is not None and "levels" in query:
        name = cat.get("name") or (f"unit {cat.get('unit_id')} form {cat.get('form')}"
                                   if cat.get("unit_id") is not None else "cat")
        lv = query["levels"]
        tr = query.get("treasures", {})
        treasures = f"treasures attack {tr.get('attack')}, health {tr.get('health')}"
        if query.get("enemy") is not None:
            # Fruit treasures change trait damage (Strong Against up to x1.8 instead of
            # x1.5), so show them whenever an enemy is involved, including the default 0.
            fruit = tr.get("fruit") or {}
            treasures += ", fruit " + (", ".join(f"{k} {v}" for k, v in sorted(fruit.items()))
                                       or "0 for every trait")
        lines.append(f"{name}: level {lv['base'] + lv.get('plus', 0)} (base {lv['base']}, "
                     f"plus {lv.get('plus', 0)}); {treasures}")
    enemy = query.get("enemy")
    if enemy is not None:
        name = enemy.get("name") or f"enemy {enemy.get('enemy_id')}"
        traits = ", ".join(enemy.get("traits", [])) or "none"
        lines.append(f"against {name} (traits: {traits})")
    if query.get("input_source"):
        lines.append(f"input: {source_line(query['input_source'])}")
    return lines


def _footer(results: list[Result]) -> list[str]:
    lines = []
    seen: set[str] = set()
    for r in results:
        label = _status(r)
        if label not in seen:
            seen.add(label)
            lines.append(f"{label}: {r.status_note}")
    notes = list(dict.fromkeys(n for r in results for n in r.notes))
    lines.extend(f"note: {n}" for n in notes)
    return lines


def _print_results(query: dict[str, Any], named: list[tuple[str, Result]],
                   args: argparse.Namespace) -> None:
    results = [r for _, r in named]
    if args.json:
        payload: Any = ([r.to_dict() for r in results] if len(results) > 1
                        else results[0].to_dict())
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    if getattr(args, "explain", False):
        for label, r in named:
            print(f"== {label}")
            print(r.explain())
            print()
        return
    print("\n".join(_header(query)))
    print()
    rows = [["result", "value", "unit", "status", "basis"]]
    for label, r in named:
        rows.append([label, _num(r.value), r.unit, _status(r), str(r.basis)])
        if r.expected is not None:
            rows.append([f"{label}, expected ({_num(r.expected.probability_pct)}% chance)",
                         _num(r.expected.value), r.unit, _status(r), "modeled"])
    print(_table(rows))
    print()
    print("\n".join(_footer(results)))
    print("Run with --explain to see every step.")


# Commands -------------------------------------------------------------------------------


def _query_from_args(args: argparse.Namespace, quantity: str) -> dict[str, Any]:
    if args.query is not None:
        query = _read_query(args.query)
        query.setdefault("schema_version", QUERY_SCHEMA_VERSION)
        query["quantity"] = quantity
        return query
    if args.dataset is None:
        raise InputError("give --dataset PATH with --unit, --form and --level, or --query FILE.")
    ds = Dataset.open(args.dataset)
    query, _ = _base_query(args, quantity, ds)
    return query


def cmd_stats(args: argparse.Namespace) -> int:
    query = _query_from_args(args, "cat_hp")
    if args.print_query:
        print(json.dumps(query, indent=2, ensure_ascii=False))
        return EXIT_OK
    named = [("health", evaluate(query))]
    for i in range(len(query["cat"]["hits"])):
        named.append((f"attack, hit {i}", evaluate({**query, "quantity": "cat_attack",
                                                    "hit_index": i})))
    _print_results(query, named, args)
    return EXIT_OK


def _timed(args: argparse.Namespace, quantity: str, label: str) -> int:
    query = _query_from_args(args, quantity)
    if args.print_query:
        print(json.dumps(query, indent=2, ensure_ascii=False))
        return EXIT_OK
    _print_results(query, [(label, evaluate(query))], args)
    return EXIT_OK


def cmd_explain(args: argparse.Namespace) -> int:
    query = _read_query(args.query)
    result = evaluate(query)
    if args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(result.explain())
    return EXIT_OK


def cmd_formulas(args: argparse.Namespace) -> int:
    formulas = registry.formulas().values()
    if args.json:
        print(json.dumps([{"id": f.id, "title": f.title, "status": str(f.status),
                           "independence_unproven": f.independence_shown_unproven,
                           "status_label": f.status_label, "basis": str(f.basis)}
                          for f in formulas], indent=2))
        return EXIT_OK
    rows = [["formula", "status", "title"]]
    rows += [[f.id, f.status_label, f.title] for f in formulas]
    widths = [max(len(r[i]) for r in rows) for i in range(3)]
    for row in rows:
        print("  ".join(c.ljust(w) for c, w in zip(row, widths, strict=True)).rstrip())
    print()
    for status in Status:
        print(f"{status}: {STATUS_EXPLANATION[status]}")
    print(f"cross-checked*: {CROSS_CHECKED_UNPROVEN}")
    print(f"cross-checked* (with a wiki source): {CROSS_CHECKED_UNPROVEN_WIKI}")
    print("Formula pages: docs/FORMULAS.md")
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return EXIT_INPUT
    handlers = {
        "stats": cmd_stats,
        "dps": lambda a: _timed(a, "dps", "DPS"),
        "burst": lambda a: _timed(a, "burst", "burst damage"),
        "explain": cmd_explain,
        "formulas": cmd_formulas,
    }
    try:
        return handlers[args.command](args)
    except DatasetError as exc:
        print(f"bc-calc: dataset problem: {exc}", file=sys.stderr)
        return EXIT_DATASET
    except UnsupportedMechanic as exc:
        print(f"bc-calc: no number on purpose: {exc}", file=sys.stderr)
        return EXIT_UNSUPPORTED
    except InputError as exc:
        print(f"bc-calc: input problem: {exc}", file=sys.stderr)
        return EXIT_INPUT
    except BcCalcError as exc:  # pragma: no cover (every subclass is handled above)
        print(f"bc-calc: {exc}", file=sys.stderr)
        return EXIT_INPUT


if __name__ == "__main__":
    sys.exit(main())
