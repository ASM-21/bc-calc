"""One entry point for plain-data queries (schemas/query.schema.json).

The CLI's JSON input, golden cases, reference cases, regression cases and test
vectors all use this shape, so they all run through evaluate().
"""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from typing import Any

from bc_calc import damage, enemy, stats, timing
from bc_calc.errors import InputError
from bc_calc.model import CatForm, Enemy, Levels, Magnification, Matchup, Treasures
from bc_calc.result import Result

QUERY_SCHEMA_VERSION = "1.2.0"
# Earlier minor versions of the same major version are still read (additive changes only).
READABLE_QUERY_VERSIONS = ("1.0.0", "1.1.0", "1.2.0")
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
    if version not in READABLE_QUERY_VERSIONS:
        raise InputError(
            f"query schema_version is {version!r}, but this bc-calc reads "
            f"{', '.join(repr(v) for v in READABLE_QUERY_VERSIONS)}. "
            "What to do: set schema_version to the value above (schemas/query.schema.json)."
        )
    quantity = query.get("quantity")
    if quantity not in QUANTITIES:
        raise InputError(
            f"unknown quantity {quantity!r}. Known quantities: {', '.join(QUANTITIES)}."
        )
    assumptions = query.get("assumptions", [])
    if not isinstance(assumptions, list) or not all(isinstance(a, str) for a in assumptions):
        raise InputError("assumptions must be a list of plain sentences.")
    source = query.get("input_source")
    if source is not None and not isinstance(source, Mapping):
        raise InputError("input_source must be an object (schemas/query.schema.json) or null.")
    try:
        result = _dispatch(quantity, query)
    except KeyError as exc:
        raise InputError(
            f"quantity {quantity!r}: a required field is missing: {exc}. "
            "See schemas/query.schema.json for the fields each part needs."
        ) from None
    except TypeError as exc:
        raise InputError(f"quantity {quantity!r}: malformed input: {exc}.") from None
    notes = tuple(result.notes) + tuple(f"Stated by the caller: {a}" for a in assumptions)
    return dataclasses.replace(result, notes=tuple(dict.fromkeys(notes)),
                               input_source=dict(source) if source is not None else None)


def _part(query: Mapping[str, Any], name: str, quantity: str) -> Mapping[str, Any]:
    value = query.get(name)
    if not isinstance(value, Mapping):
        raise InputError(f"quantity {quantity!r} needs {name!r} (an object).")
    return value


def _matchup(query: Mapping[str, Any], quantity: str) -> Matchup:
    mag = query.get("magnification")
    return Matchup(
        cat=CatForm.from_dict(_part(query, "cat", quantity)),
        levels=Levels.from_dict(_part(query, "levels", quantity)),
        treasures=Treasures.from_dict(_part(query, "treasures", quantity)),
        enemy=Enemy.from_dict(_part(query, "enemy", quantity)),
        magnification=Magnification.from_dict(mag) if mag is not None else Magnification(),
    )


def _magnification(query: Mapping[str, Any], quantity: str) -> Magnification:
    return Magnification.from_dict(_part(query, "magnification", quantity))


def _dispatch(quantity: str, query: Mapping[str, Any]) -> Result:
    hit_index = query.get("hit_index", 0)
    if quantity == "level_multiplier":
        return stats.level_multiplier(CatForm.from_dict(_part(query, "cat", quantity)),
                                      Levels.from_dict(_part(query, "levels", quantity)))
    if quantity in ("cat_hp", "cat_attack"):
        cat = CatForm.from_dict(_part(query, "cat", quantity))
        levels = Levels.from_dict(_part(query, "levels", quantity))
        treasures = Treasures.from_dict(_part(query, "treasures", quantity))
        if quantity == "cat_hp":
            return stats.cat_hp(cat, levels, treasures)
        return stats.cat_attack(cat, levels, treasures, hit_index)
    if quantity == "enemy_hp":
        return enemy.enemy_hp(Enemy.from_dict(_part(query, "enemy", quantity)),
                              _magnification(query, quantity))
    if quantity == "enemy_attack":
        return enemy.enemy_attack(Enemy.from_dict(_part(query, "enemy", quantity)),
                                  _magnification(query, quantity), hit_index)
    if quantity == "attack_interval":
        return timing.attack_interval(CatForm.from_dict(_part(query, "cat", quantity)))
    matchup = _matchup(query, quantity)
    if quantity == "hit_damage":
        return damage.hit_damage(matchup, hit_index, bool(query.get("critical", False)))
    if quantity == "burst":
        return damage.burst(matchup)
    if quantity == "dps":
        return damage.dps(matchup)
    return damage.damage_taken(matchup, hit_index)
