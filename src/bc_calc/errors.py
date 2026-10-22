"""Errors bc-calc raises on purpose.

Every message says what happened, why, and what to do next, in plain words.
"""

from __future__ import annotations

from collections.abc import Mapping


class BcCalcError(Exception):
    """Base class for every error bc-calc raises on purpose."""


class InputError(BcCalcError, ValueError):
    """The input is malformed or out of range (for example level 0)."""


class UnsupportedMechanic(BcCalcError):
    """The calculation needs a mechanic bc-calc does not model.

    bc-calc raises this instead of returning a plausible number. The list of
    mechanics it does not model, with reasons, is in docs/LIMITATIONS.md.
    """


class ReadingsDisagree(UnsupportedMechanic):
    """The sourced readings of a rule give different answers for these inputs.

    For example Battle Cats Ultimate and battlecatsinfo round enemy health
    differently, or 32-bit and 64-bit arithmetic round a .5 value differently.
    bc-calc only answers where every reading agrees.
    """

    def __init__(self, what: str, readings: Mapping[str, object], question: str) -> None:
        self.what = what
        self.readings = dict(readings)
        self.question = question
        shown = "; ".join(f"{name}: {value}" for name, value in self.readings.items())
        super().__init__(
            f"{what}: the sourced readings disagree for these inputs ({shown}). "
            f"bc-calc does not pick one, because nobody has checked which one the game uses "
            f"(docs/OPEN_QUESTIONS.md {question}). "
            "What to do: compare with the game and submit a golden case "
            "(docs/CONTRIBUTING_GOLDEN.md)."
        )
