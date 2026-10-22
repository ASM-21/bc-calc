"""Attack timing in frames.

Formulas (sources and status in formulas.json):
- tba_frames:        time between attacks in frames = stat file value * 2
- hit_timing:        hit k lands foreswing_k frames after the attack starts
- backswing:         backswing = attack animation length - foreswing of the last hit
- attack_interval:   interval = last foreswing + max(time between attacks - 1, backswing)

The attack animation length is not in BCData's GitHub copy (docs/OPEN_QUESTIONS.md
Q3). Until bc-dataset publishes it, the caller supplies either the animation
length or the attack interval itself (Andrew's decision 3, 2026-10-21);
otherwise UnsupportedMechanic.
"""

from __future__ import annotations

from bc_calc.errors import InputError, UnsupportedMechanic
from bc_calc.labels import Basis
from bc_calc.model import CatForm
from bc_calc.result import Result, Step


def tba_frames_from_stat_file(value: int) -> Result:
    """Convert the stat file's time-between-attacks value to frames."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InputError(
            f"time between attacks must be a whole number of 0 or more, got {value!r}."
        )
    frames = value * 2
    step = Step("Time between attacks in frames", "tba_frames", {"stat_file_value": value}, frames)
    return Result("time_between_attacks", frames, "frames", (step,))


def hit_frames(cat: CatForm) -> list[int]:
    """Frame of each hit, counted from the start of the attack."""
    frames = [hit.foreswing_frames for hit in cat.hits]
    if any(b < a for a, b in zip(frames, frames[1:], strict=False)):
        raise InputError(
            f"{cat.label}: hit foreswing frames {frames} go down. Each hit's foreswing counts "
            "from the start of the attack, so they cannot decrease."
        )
    return frames


def hit_timing_step(cat: CatForm) -> Step:
    frames = hit_frames(cat)
    return Step("Frame of each hit from the attack start", "hit_timing",
                {f"hit_{i}_foreswing_frames": f for i, f in enumerate(frames)},
                ",".join(str(f) for f in frames))


def attack_interval(cat: CatForm) -> Result:
    """Frames from the start of one attack to the start of the next."""
    if cat.attack_interval_frames is not None:
        value = cat.attack_interval_frames
        step = Step("Attack interval supplied by the caller", "attack_interval_supplied",
                    {"attack_interval_frames": value}, value,
                    "Used as given; bc-calc cannot check it.")
        return Result("attack_interval", value, "frames", (step,), basis=Basis.SOURCE)
    if cat.attack_animation_frames is None:
        raise UnsupportedMechanic(
            f"{cat.label}: the attack interval needs the attack animation length, which no "
            "dataset bc-calc reads provides yet (docs/OPEN_QUESTIONS.md Q3). What to do: supply "
            "cat.attack_animation_frames, or cat.attack_interval_frames from another tool."
        )
    if cat.time_between_attacks_frames is None:
        raise InputError(
            f"{cat.label}: the attack interval needs time_between_attacks_frames "
            "(the stat file value times 2)."
        )
    timing = hit_timing_step(cat)
    last_foreswing = hit_frames(cat)[-1]
    animation = cat.attack_animation_frames
    if animation < last_foreswing:
        raise InputError(
            f"{cat.label}: attack animation length {animation} frames is shorter than the last "
            f"hit's foreswing of {last_foreswing} frames; check the inputs."
        )
    backswing = animation - last_foreswing
    tba = cat.time_between_attacks_frames
    wait = max(tba - 1, backswing)
    value = last_foreswing + wait
    steps = (
        timing,
        Step("Backswing", "backswing",
             {"attack_animation_frames": animation, "last_foreswing_frames": last_foreswing},
             backswing),
        Step("Attack interval", "attack_interval",
             {"last_foreswing_frames": last_foreswing, "time_between_attacks_frames": tba,
              "time_between_attacks_minus_1": tba - 1, "backswing_frames": backswing},
             value,
             _wait_note(backswing, tba)),
    )
    return Result("attack_interval", value, "frames", steps)


def _wait_note(backswing: int, tba: int) -> str:
    if backswing > tba - 1:
        return "the backswing decides the wait"
    if backswing < tba - 1:
        return "time between attacks decides the wait"
    return "backswing and time between attacks minus 1 are equal"
