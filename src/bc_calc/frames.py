"""Frames and seconds. The two are never mixed silently.

Frame rate: 30 frames per second. Status cross-checked*, both sources
indirect (formula id frame_rate in formulas.json, docs/OPEN_QUESTIONS.md Q10).
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from bc_calc.errors import InputError

FRAMES_PER_SECOND = 30


@dataclass(frozen=True, order=True)
class Frames:
    """A whole number of game frames."""

    count: int

    def __post_init__(self) -> None:
        if isinstance(self.count, bool) or not isinstance(self.count, int):
            raise InputError(f"frames must be a whole number, got {self.count!r}.")

    def to_sec(self) -> Fraction:
        """Exact seconds at 30 frames per second."""
        return Fraction(self.count, FRAMES_PER_SECOND)

    @classmethod
    def from_sec(cls, seconds: Fraction | int | str) -> Frames:
        """Frames for an exact number of seconds. Refuses values that are not whole frames."""
        frames = Fraction(seconds) * FRAMES_PER_SECOND
        if frames.denominator != 1:
            raise InputError(
                f"{seconds} seconds is {float(frames):.6g} frames, not a whole number of frames "
                f"at {FRAMES_PER_SECOND} frames per second."
            )
        return cls(frames.numerator)
