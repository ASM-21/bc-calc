"""Loader for the three test tiers (docs/SPEC.md section 8).

- golden/     values a person saw in the game (S4). YAML, schemas/golden_case.schema.json.
- reference/  values from an independent implementation. JSON,
              schemas/reference_case.schema.json.
- wiki/       worked examples from wiki page revisions (S3). JSON,
              schemas/wiki_case.schema.json. Not in-game observations.
- regression/ bc-calc's own earlier outputs. JSON, schemas/regression_case.schema.json.
              They detect drift and prove nothing about the game.

Every file is validated against its schema when loaded, so a malformed case
fails loudly instead of being skipped.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
SCHEMAS = ROOT / "schemas"

TIERS = {
    "golden": ("golden", "*.yml", "golden_case.schema.json", "observed_value"),
    "reference": ("reference", "*.json", "reference_case.schema.json", "reference_value"),
    "wiki": ("wiki", "*.json", "wiki_case.schema.json", "wiki_value"),
    "regression": ("regression", "*.json", "regression_case.schema.json", "recorded_value"),
}


class _StringTimestampLoader(yaml.SafeLoader):
    """SafeLoader that keeps dates as strings, as JSON would."""


_StringTimestampLoader.yaml_implicit_resolvers = {
    key: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


@dataclass(frozen=True)
class Case:
    tier: str
    path: Path
    data: dict[str, Any]

    @property
    def case_id(self) -> str:
        return self.data["case_id"]

    @property
    def query(self) -> dict[str, Any]:
        return self.data["query"]

    @property
    def expected_value(self) -> float | int | None:
        return self.data[TIERS[self.tier][3]]

    @property
    def expected_error(self) -> str | None:
        return self.data.get("recorded_error")


def _registry() -> Registry:
    resources = []
    for path in sorted(SCHEMAS.glob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        if "$id" in schema:
            resources.append((schema["$id"], Resource.from_contents(schema, DRAFT202012)))
    return Registry().with_resources(resources)


def validator(schema_file: str) -> Draft202012Validator:
    schema = json.loads((SCHEMAS / schema_file).read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=_registry())


def load_file(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".yml", ".yaml"):
        return yaml.load(text, Loader=_StringTimestampLoader)  # noqa: S506 (safe loader subclass)
    return json.loads(text)


def load_tier(tier: str, root: Path = TESTS) -> list[Case]:
    """Load and validate every case in one tier. Raises ValueError on a bad file."""
    folder, pattern, schema_file, _ = TIERS[tier]
    check = validator(schema_file)
    cases = []
    seen: set[str] = set()
    for path in sorted((root / folder).glob(pattern)):
        data = load_file(path)
        errors = sorted(check.iter_errors(data), key=lambda e: list(e.path))
        if errors:
            first = errors[0]
            where = "/".join(str(p) for p in first.path) or "(top level)"
            raise ValueError(f"{path}: {where}: {first.message}")
        if data["case_id"] in seen:
            raise ValueError(f"{path}: duplicate case_id {data['case_id']}")
        seen.add(data["case_id"])
        cases.append(Case(tier=tier, path=path, data=data))
    return cases


def counts(root: Path = TESTS) -> dict[str, int]:
    """Number of cases per tier."""
    return {tier: len(load_tier(tier, root)) for tier in TIERS}
