"""SYNTHETIC inputs for unit tests. Plumbing and rule tests only, not game data (A5).

The growth row has the same shape as a unitlevel.csv row (20 values), and the
numbers were chosen to make hand-checkable arithmetic.
"""

from __future__ import annotations

from bc_calc.model import Ability, CatForm, CatHit, Enemy, Levels, Matchup, Treasures

SYNTHETIC_GROWTH = (20, 20, 20, 20, 20, 20) + (10,) * 14


def synthetic_cat(**kw) -> CatForm:
    base = dict(
        hp=100,
        hits=(CatHit(10, 8),),
        growth_pct=SYNTHETIC_GROWTH,
        time_between_attacks_frames=30,
        attack_animation_frames=18,
        name="SYNTHETIC cat",
    )
    base.update(kw)
    return CatForm(**base)


def synthetic_enemy(**kw) -> Enemy:
    base = dict(hp=1000, hit_attacks=(100,), name="SYNTHETIC enemy")
    base.update(kw)
    return Enemy(**base)


def matchup(cat: CatForm | None = None, enemy: Enemy | None = None, level: int = 10,
            fruit: dict | None = None, **kw) -> Matchup:
    return Matchup(
        cat=cat or synthetic_cat(),
        levels=Levels(level),
        treasures=Treasures(300, 300, fruit or {}),
        enemy=enemy or synthetic_enemy(),
        **kw,
    )


def ability(name: str, chance_pct: int | None = None) -> Ability:
    return Ability(name, chance_pct)
