"""One entry point for plain-data queries (schemas/query.schema.json).

The CLI's JSON input, golden cases, reference cases, regression cases and test
vectors all use this shape, so they all run through evaluate().
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from bc_calc.errors import InputError, UnsupportedMechanic
from bc_calc.result import Result

QUERY_SCHEMA_VERSION = "1.0.0"
QUANTITIES = (
    "level_multiplier",
    "cat_hp",
    "cat_attack",
    "enemy_hp",
    "enemy_attack",
    "attack_interval",
    "hit_damage",
    "burst",
    "dps",
    "damage_taken",
)


def evaluate(query: Mapping[str, Any]) -> Result:
    """Run one query and return its Result.

    Raises InputError for malformed input and UnsupportedMechanic for anything
    bc-calc does not model.
    """
    if not isinstance(query, Mapping):
        raise InputError("a query must be a JSON object; see schemas/query.schema.json")
    version = query.get("schema_version")
    if version != QUERY_SCHEMA_VERSION:
        raise InputError(
            f"query schema_version is {version!r}, but this bc-calc reads "
            f"{QUERY_SCHEMA_VERSION!r}. "
            "What to do: set schema_version to the value above (schemas/query.schema.json)."
        )
    quantity = query.get("quantity")
    if quantity not in QUANTITIES:
        raise InputError(
            f"unknown quantity {quantity!r}. Known quantities: {', '.join(QUANTITIES)}."
        )
    raise UnsupportedMechanic(f"quantity {quantity!r} is not implemented in this version yet.")
