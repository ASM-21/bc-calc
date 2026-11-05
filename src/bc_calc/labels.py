"""Verification status and basis labels (CLAUDE.md A3), with one-line explanations."""

from __future__ import annotations

from enum import StrEnum


class Status(StrEnum):
    """How well a formula is verified. Ordered from strongest to weakest."""

    VERIFIED_IN_GAME = "verified-in-game"
    CROSS_CHECKED = "cross-checked"
    SINGLE_SOURCE = "single-source"
    UNVERIFIED = "unverified"

    @property
    def rank(self) -> int:
        """0 for the strongest status, 3 for the weakest."""
        return list(Status).index(self)


class Basis(StrEnum):
    """Where an output comes from."""

    SOURCE = "source"
    DERIVED = "derived"
    MODELED = "modeled"

    @property
    def rank(self) -> int:
        """0 for source, 2 for modeled."""
        return list(Basis).index(self)


STATUS_EXPLANATION = {
    Status.VERIFIED_IN_GAME: "Matches a value a person saw in the game, stored in tests/golden/.",
    Status.CROSS_CHECKED: "Two independent sources agree.",
    Status.SINGLE_SOURCE: "Only one source supports it so far.",
    Status.UNVERIFIED: "Plausible, but no source supports it yet; disabled.",
}

CROSS_CHECKED_UNPROVEN_WIKI = (
    "Battle Cats Ultimate and the Battle Cats Wiki agree, but nothing shows the wiki worked "
    "its formulas out independently of Battle Cats Ultimate (docs/DECISIONS.md D40)."
)

SINGLE_SOURCE_BCINFO = (
    "One source: Battle Cats Ultimate. battlecatsinfo agrees, but it took most of its "
    "formulas from Battle Cats Ultimate, so it is not a second source (docs/DECISIONS.md D43)."
)

CROSS_CHECKED_UNPROVEN = (
    "Two sources agree, but their independence is not shown (docs/DECISIONS.md D40)."
)

BASIS_EXPLANATION = {
    Basis.SOURCE: "Read directly from an input or upstream file.",
    Basis.DERIVED: "Computed step by step from sourced inputs and formulas.",
    Basis.MODELED: "An average over chance-based abilities, not a guaranteed value.",
}


def weakest_status(statuses: list[Status]) -> Status:
    """The weakest status in the list (unverified if the list is empty)."""
    if not statuses:
        return Status.UNVERIFIED
    return max(statuses, key=lambda s: s.rank)


def strongest_basis_claim(bases: list[Basis]) -> Basis:
    """The least direct basis in the list: modeled beats derived beats source."""
    if not bases:
        return Basis.DERIVED
    return max(bases, key=lambda b: b.rank)
