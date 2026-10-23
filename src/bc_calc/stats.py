"""Cat stats at a level, with treasures.

Formulas (sources and status in formulas.json):
- level_total:        level = base level + plus level
- level_multiplier:   m(L) = 1 - g[0]/100 + sum over levels 1..L of g[block]/100
- treasure_factor:    f(t) = 1 + t/200   (written 1 + 0.005 t in both sources)
- cat_hp:             hp  = truncate(round_half_up(base_hp * m) * f(health treasure))
- cat_attack:         atk = truncate(round_half_up(base_atk * m) * f(attack treasure)), per hit

Every integer step is computed under three readings (exact, BCU 32-bit,
battlecatsinfo 64-bit, see rounding.py); bc-calc answers only when they agree.
"""

from __future__ import annotations

from fractions import Fraction

from bc_calc.errors import InputError, ReadingsDisagree
from bc_calc.model import GROWTH_BLOCKS, CatForm, Levels, Treasures
from bc_calc.result import Result, Step
from bc_calc.rounding import (
    agree,
    f32,
    f32_add,
    f32_mul,
    f32_sub,
    js_round_eps,
    readings_note,
    round_half_up,
    truncate,
)

MAX_LEVEL_COVERED = GROWTH_BLOCKS * 10


def check_levels(cat: CatForm, levels: Levels) -> None:
    """Refuse levels above the unit's maximum or beyond the growth data."""
    if cat.max_level is not None and levels.base > cat.max_level:
        raise InputError(
            f"base level {levels.base} is above the maximum of {cat.max_level} for "
            f"{cat.label}; the maximum comes from the unit's max_level (bc-dataset "
            f"units.max_level, unitbuy.csv) as supplied. What to do: use a base level from 1 to "
            f"{cat.max_level}; plus levels go in the plus level."
        )
    if cat.max_plus_level is not None and levels.plus > cat.max_plus_level:
        raise InputError(
            f"plus level {levels.plus} is above the maximum of {cat.max_plus_level} for "
            f"{cat.label}; the maximum comes from the unit's max_plus_level (bc-dataset "
            "units.max_plus_level, unitbuy.csv) as supplied. What to do: use a plus level "
            f"from 0 to {cat.max_plus_level}."
        )
    if levels.total > MAX_LEVEL_COVERED:
        raise InputError(
            f"level {levels.total} is beyond the {MAX_LEVEL_COVERED} levels that 20 growth "
            "values cover; bc-calc does not guess growth past them."
        )


def _growth(cat: CatForm) -> tuple[int, ...]:
    if cat.growth_pct is None:
        raise InputError(
            f"{cat.label} has no growth values (one unitlevel.csv row of 20 numbers), "
            "so its level multiplier cannot be computed. Supply cat.growth_pct."
        )
    return cat.growth_pct


# Level multiplier under each reading ------------------------------------------------


def level_multiplier_exact_bcu(growth: tuple[int, ...], level: int) -> Fraction:
    """BCU's rule in exact arithmetic: start at 1 - g[0]/100, add g[block]/100 per level."""
    m = 1 - Fraction(growth[0], 100)
    remaining = level
    for g in growth:
        step = min(remaining, 10)
        m += Fraction(g * step, 100)
        remaining -= step
        if remaining <= 0:
            break
    return m


def level_multiplier_exact_bcinfo(growth: tuple[int, ...], level: int) -> Fraction:
    """battlecatsinfo's rule in exact arithmetic: start at 0.8, add g[block]/100 per level."""
    m = Fraction(8, 10)
    done = 0
    for g in growth:
        if level <= done:
            break
        m += min(level - done, 10) * Fraction(g, 100)
        done += 10
    return m


def level_multiplier_f32_bcu(growth: tuple[int, ...], level: int) -> float:
    """BCU's rule in 32-bit floats, in BCU's order of operations (UnitLevel.getMult)."""
    hundredth = f32(0.01)
    tenth = f32(0.1)
    d = f32_sub(1.0, f32_mul(growth[0], hundredth))
    remaining = level
    for g in growth:
        if remaining >= 10:
            d = f32_add(d, f32_mul(g, tenth))
            remaining -= 10
        else:
            d = f32_add(d, f32_mul(g * remaining, hundredth))
            break
    return d


def level_multiplier_f64_bcinfo(growth: tuple[int, ...], level: int) -> float:
    """battlecatsinfo's rule in 64-bit doubles, in its order of operations (getLevelMulti)."""
    m = 0.8
    done = 0
    for g in growth:
        if level <= done:
            break
        m += min(level - done, 10) * (g / 100)
        done += 10
    return m


def level_multiplier(cat: CatForm, levels: Levels) -> Result:
    """The level multiplier for this cat at this level."""
    check_levels(cat, levels)
    growth = _growth(cat)
    level = levels.total
    bcu = level_multiplier_exact_bcu(growth, level)
    bcinfo = level_multiplier_exact_bcinfo(growth, level)
    if bcu != bcinfo:
        raise ReadingsDisagree(
            "level multiplier",
            {"BCU (starts at 1 - g[0]/100)": str(bcu),
             "battlecatsinfo (starts at 0.8)": str(bcinfo)},
            "Q8",
        )
    steps = (
        _level_total_step(levels),
        Step("Level multiplier", "level_multiplier",
             {"level": level, "growth_pct": ",".join(str(g) for g in growth)}, bcu),
    )
    return Result("level_multiplier", bcu, "multiplier", steps)


def _level_total_step(levels: Levels) -> Step:
    return Step("Level used for scaling", "level_total",
                {"base_level": levels.base, "plus_level": levels.plus}, levels.total)


# Cat health and attack ---------------------------------------------------------------


def treasure_factor_exact(value: int) -> Fraction:
    return 1 + Fraction(value, 200)


def _scaled_stat(base: int, cat: CatForm, levels: Levels, treasure: int,
                 stat: str, treasure_name: str) -> tuple[int, list[Step]]:
    """truncate(round_half_up(base * m) * f(treasure)) under every reading."""
    check_levels(cat, levels)
    growth = _growth(cat)
    level = levels.total
    m_exact = level_multiplier_exact_bcu(growth, level)
    if m_exact != level_multiplier_exact_bcinfo(growth, level):
        level_multiplier(cat, levels)  # raises ReadingsDisagree with the details

    # Exact reading.
    scaled_exact = round_half_up(base * m_exact)
    tf_exact = treasure_factor_exact(treasure)
    final_exact = truncate(scaled_exact * tf_exact)

    # BCU, 32-bit floats: Math.round(stat * lvMagnif), then (int)(that * (1 + t * 0.005f)).
    m32 = level_multiplier_f32_bcu(growth, level)
    scaled32 = round_half_up(f32_mul(base, m32))
    tf32 = f32_add(1.0, f32_mul(treasure, f32(0.005)))
    final32 = truncate(f32_mul(scaled32, tf32))

    # battlecatsinfo, 64-bit doubles: round(stat * m), then ~~(that * (1 + 0.005 * t)).
    m64 = level_multiplier_f64_bcinfo(growth, level)
    scaled64 = js_round_eps(base * m64)
    tf64 = 1 + 0.005 * treasure
    final64 = truncate(scaled64 * tf64)

    scaled_readings = {"exact": scaled_exact, "BCU 32-bit": scaled32,
                       "battlecatsinfo 64-bit": scaled64}
    final_readings = {"exact": final_exact, "BCU 32-bit": final32,
                      "battlecatsinfo 64-bit": final64}
    agree(f"{stat} after level scaling", scaled_readings, "Q9")
    agree(f"{stat} after treasure", final_readings, "Q9")

    steps = [
        _level_total_step(levels),
        Step("Level multiplier", "level_multiplier",
             {"level": level, "growth_pct": ",".join(str(g) for g in growth)}, m_exact),
        Step(f"Base {stat} times level multiplier, rounded half up", "rule_round_half_up",
             {f"base_{stat}": base, "level_multiplier": m_exact, "product": base * m_exact},
             scaled_exact, readings_note(scaled_readings)),
        Step(f"{treasure_name} treasure factor", "treasure_factor",
             {"treasure": treasure}, tf_exact),
        Step(f"{stat.capitalize()} times treasure factor, truncated", "rule_truncate",
             {f"level_{stat}": scaled_exact, "treasure_factor": tf_exact,
              "product": scaled_exact * tf_exact},
             final_exact, readings_note(final_readings)),
    ]
    return final_exact, steps


def cat_hp(cat: CatForm, levels: Levels, treasures: Treasures) -> Result:
    """Cat health at this level with the health treasure."""
    value, steps = _scaled_stat(cat.hp, cat, levels, treasures.health, "hp", "Health")
    steps.append(Step("Cat health", "cat_hp", {"hp": value}, value))
    return Result("cat_hp", value, "hp", tuple(steps))


def cat_attack(cat: CatForm, levels: Levels, treasures: Treasures, hit_index: int = 0) -> Result:
    """Attack of one hit at this level with the attack treasure."""
    if not 0 <= hit_index < len(cat.hits):
        raise InputError(
            f"hit_index {hit_index} does not exist; {cat.label} has {len(cat.hits)} hit(s), "
            f"numbered from 0."
        )
    base = cat.hits[hit_index].attack
    value, steps = _scaled_stat(base, cat, levels, treasures.attack, "attack", "Attack")
    steps.append(Step(f"Cat attack, hit {hit_index}", "cat_attack",
                      {"hit_index": hit_index, "attack": value}, value))
    return Result("cat_attack", value, "damage", tuple(steps))


def cat_attacks(cat: CatForm, levels: Levels, treasures: Treasures) -> list[Result]:
    """Attack of every hit."""
    return [cat_attack(cat, levels, treasures, i) for i in range(len(cat.hits))]
