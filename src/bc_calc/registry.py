"""The formula registry: every formula bc-calc implements, with sources and status.

The registry lives in formulas.json next to this module and follows
schemas/formula_registry.schema.json. It is the single place where a formula's
status is set; results, docs and the status table all read it from here.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cache
from importlib import resources
from typing import Any

from bc_calc.labels import (
    CROSS_CHECKED_UNPROVEN,
    CROSS_CHECKED_UNPROVEN_WIKI,
    SINGLE_SOURCE_BCINFO,
    STATUS_EXPLANATION,
    Basis,
    Status,
)


@dataclass(frozen=True)
class Formula:
    id: str
    title: str
    status: Status
    basis: Basis
    independence_unproven: bool
    raw: dict[str, Any]

    @property
    def independence_shown_unproven(self) -> bool:
        """True when the status is cross-checked on sources whose independence is not shown."""
        return self.status is Status.CROSS_CHECKED and self.independence_unproven

    @property
    def status_label(self) -> str:
        """The status as shown to people: cross-checked* when independence is unproven."""
        if self.status is Status.CROSS_CHECKED and self.independence_unproven:
            return "cross-checked*"
        return str(self.status)

    @property
    def status_note(self) -> str:
        if self.status is Status.CROSS_CHECKED and self.independence_unproven:
            if any(s["tier"] == "S3" for s in self.raw["sources"]):
                return CROSS_CHECKED_UNPROVEN_WIKI
            return CROSS_CHECKED_UNPROVEN
        names = {s["name"] for s in self.raw["sources"]}
        # The note names Battle Cats Ultimate as the one source, so it needs BCU cited too.
        if (self.status is Status.SINGLE_SOURCE and "battlecatsinfo" in names
                and any(n.startswith("Battle Cats Ultimate") for n in names)):
            return SINGLE_SOURCE_BCINFO
        return STATUS_EXPLANATION[self.status]


@cache
def registry_data() -> dict[str, Any]:
    """The parsed formulas.json."""
    text = resources.files("bc_calc").joinpath("formulas.json").read_text(encoding="utf-8")
    return json.loads(text)


@cache
def formulas() -> dict[str, Formula]:
    """All formulas by id, in registry order."""
    out: dict[str, Formula] = {}
    for entry in registry_data()["formulas"]:
        out[entry["id"]] = Formula(
            id=entry["id"],
            title=entry["title"],
            status=Status(entry["status"]),
            basis=Basis(entry["basis"]),
            independence_unproven=bool(entry["independence_unproven"]),
            raw=entry,
        )
    return out


def get(formula_id: str) -> Formula:
    """One formula by id. A missing id is a programming error, not a user error."""
    try:
        return formulas()[formula_id]
    except KeyError:
        raise KeyError(f"formula id {formula_id!r} is not in formulas.json") from None


def status_counts() -> dict[str, int]:
    """Number of formulas per status label, including cross-checked* separately."""
    counts = {"verified-in-game": 0, "cross-checked": 0, "cross-checked*": 0,
              "single-source": 0, "unverified": 0}
    for formula in formulas().values():
        counts[formula.status_label] += 1
    return counts
