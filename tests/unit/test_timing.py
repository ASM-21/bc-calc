"""Attack timing and the Frames helper."""

from __future__ import annotations

from fractions import Fraction

import pytest

from bc_calc.errors import InputError, UnsupportedMechanic
from bc_calc.frames import Frames
from bc_calc.labels import Basis
from bc_calc.model import CatHit
from bc_calc.timing import attack_interval, tba_frames_from_stat_file
from tests.unit.helpers import synthetic_cat


def test_tba_frames_doubles_the_stat_file_value():
    assert tba_frames_from_stat_file(15).value == 30


def test_interval_when_time_between_attacks_decides():
    # 8 + max(30 - 1, 18 - 8) = 37
    assert attack_interval(synthetic_cat()).value == 37


def test_interval_when_backswing_decides():
    # 8 + max(10 - 1, 40 - 8) = 40
    cat = synthetic_cat(time_between_attacks_frames=10, attack_animation_frames=40)
    result = attack_interval(cat)
    assert result.value == 40
    assert result.steps[-1].note == "the backswing decides the wait"


def test_interval_uses_last_hit_foreswing():
    cat = synthetic_cat(hits=(CatHit(1, 5), CatHit(1, 10), CatHit(1, 20)),
                        time_between_attacks_frames=0, attack_animation_frames=93)
    # 20 + max(-1, 73) = 93
    assert attack_interval(cat).value == 93


def test_supplied_interval_is_used_as_given_with_basis_source():
    cat = synthetic_cat(attack_animation_frames=None, attack_interval_frames=50)
    result = attack_interval(cat)
    assert result.value == 50
    assert result.basis is Basis.SOURCE


def test_missing_animation_length_raises_unsupported_mechanic():
    with pytest.raises(UnsupportedMechanic, match="Q3"):
        attack_interval(synthetic_cat(attack_animation_frames=None))


def test_animation_shorter_than_foreswing_is_an_input_error():
    with pytest.raises(InputError, match="shorter"):
        attack_interval(synthetic_cat(attack_animation_frames=5))


def test_decreasing_foreswing_is_an_input_error():
    cat = synthetic_cat(hits=(CatHit(1, 10), CatHit(1, 5)))
    with pytest.raises(InputError, match="go down"):
        attack_interval(cat)


@pytest.mark.parametrize("count", [0, 1, 29, 30, 37, 9000])
def test_frames_round_trip_through_seconds(count):
    assert Frames.from_sec(Frames(count).to_sec()) == Frames(count)


def test_frames_refuse_fractions_of_a_frame():
    assert Frames(45).to_sec() == Fraction(3, 2)
    with pytest.raises(InputError, match="not a whole number"):
        Frames.from_sec(Fraction(1, 100))
