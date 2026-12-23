"""Damage per hit, burst damage per attack, sustained DPS, and damage taken.

Order of steps follows BCU (EEnemy.getDamage lines 86-157 and Entity.critCalc
lines 2495-2517 for a cat hitting an enemy; EUnit.getDamage lines 298-365 for an
enemy hitting a cat), truncating to a whole number after each multiplier. That
order and the truncation after each step are single-source (BCU only), since
battlecatsinfo computes these as floats for display.

DPS here means: damage of one full attack divided by the attack interval,
with the cat attacking without interruption. It does not include walking,
knockback, the first attack's start, waves, surges, or anything else that
happens in a real battle (docs/LIMITATIONS.md).
"""

from __future__ import annotations

from fractions import Fraction

from bc_calc.enemy import enemy_attack
from bc_calc.errors import InputError, ReadingsDisagree, UnsupportedMechanic
from bc_calc.frames import FRAMES_PER_SECOND
from bc_calc.labels import Basis
from bc_calc.model import (
    IGNORED_CAT_EFFECTS,
    IGNORED_CAT_ONLY,
    IGNORED_ENEMY_ABILITIES,
    IGNORED_FOR_DAMAGE,
    MODELED_CAT_ABILITIES,
    TRAIT_ONLY_CAT_ABILITIES,
    CatForm,
    Enemy,
    Matchup,
)
from bc_calc.result import Expected, Result, Step
from bc_calc.rounding import agree, f32_mul, readings_note, truncate
from bc_calc.stats import cat_attack
from bc_calc.timing import attack_interval, hit_timing_step
from bc_calc.traits import (
    DEFENSE,
    OFFENSE,
    Factor,
    check_one_per_group,
    fruit_value,
    killers_that_apply,
    shared_traits,
)

CRITICAL_PCT = 200  # BCU AtkModelEntity.java lines 282-283: CRIT.mult set to 200


DEALT = "dealt"  # a cat hitting the enemy
TAKEN = "taken"  # the enemy hitting the cat


def _unsupported(label: str, name: str, why: str = "") -> UnsupportedMechanic:
    return UnsupportedMechanic(
        f"{label} has the ability {name!r}, which bc-calc does not model"
        f"{why} (docs/LIMITATIONS.md). bc-calc gives no number rather than one that leaves it out."
    )


def check_cat_abilities(cat: CatForm, enemy: Enemy | None = None,
                        direction: str = DEALT) -> list[str]:
    """Raise for any cat ability that could change this damage; return notes for ignored ones.

    Some abilities matter only against an enemy with one trait (D60): without an
    enemy they raise, as before.
    """
    notes = []
    for ability in cat.abilities:
        name = ability.name
        if name in MODELED_CAT_ABILITIES:
            continue
        if name in IGNORED_FOR_DAMAGE or name in IGNORED_CAT_ONLY:
            notes.append(
                f"{name} is ignored: it does not enter the damage or attack-interval code "
                "bc-calc follows (BCU EEnemy.getDamage, EUnit.getDamage, Entity.critCalc, "
                "DefaultData.getItv). It still changes how a real battle goes."
            )
            continue
        if name in IGNORED_CAT_EFFECTS:
            notes.append(f"{name} is ignored: {IGNORED_CAT_EFFECTS[name]}.")
            continue
        if name in TRAIT_ONLY_CAT_ABILITIES and enemy is not None:
            trait = TRAIT_ONLY_CAT_ABILITIES[name]
            if trait not in enemy.traits:
                notes.append(f"{name} not applied: {enemy.label} does not have the {trait} "
                             "trait.")
                continue
            if name == "metal_killer" and direction == TAKEN:
                notes.append("metal_killer is ignored: it only adds to the cat's own hits.")
                continue
            raise _unsupported(cat.label, name, f" against an enemy with the {trait} trait")
        if name == "attacks_only" and enemy is not None:
            if direction == TAKEN or shared_traits(cat, enemy):
                notes.append("attacks_only is ignored: it only decides which enemies the cat "
                             "starts an attack on, and this enemy is one of them"
                             if direction == DEALT else
                             "attacks_only is ignored: it does not change the enemy's hits.")
                continue
            raise UnsupportedMechanic(
                f"{cat.label} only attacks enemies with a trait it targets, and {enemy.label} "
                "has none of them, so it would not start an attack on this enemy (BCU "
                "Entity.checkTouch, Entity.java lines 2760-2765). bc-calc gives no number."
            )
        raise _unsupported(cat.label, name)
    return notes


def check_enemy_abilities(enemy: Enemy) -> list[str]:
    """Raise for any enemy ability that could change damage; note ignored ones."""
    if enemy.abilities is None:
        raise UnsupportedMechanic(
            f"{enemy.label}: its abilities are unknown to bc-calc. The dataset cannot say (no "
            "enemy_abilities table, or the enemy is past the cut of a sample; "
            "docs/DECISIONS.md D57), and some (barrier, shield, "
            "toxic and others) would change the damage (docs/OPEN_QUESTIONS.md Q23). "
            "What to do: check the enemy on the wiki; if it has "
            "none of them, state that with --plain-enemy (CLI) or set enemy.abilities to []."
        )
    notes = []
    for name in sorted(enemy.abilities):
        if name in IGNORED_FOR_DAMAGE:
            notes.append(
                f"enemy {name} is ignored: it does not change damage per hit in the code bc-calc "
                "follows. It still changes how a real battle goes."
            )
            continue
        if name in IGNORED_ENEMY_ABILITIES:
            notes.append(f"enemy {name} is ignored: {IGNORED_ENEMY_ABILITIES[name]}.")
            continue
        raise UnsupportedMechanic(
            f"{enemy.label} has the ability {name!r}, which bc-calc does not model "
            "(docs/LIMITATIONS.md). It could change the damage, so bc-calc gives no number."
        )
    return notes


def _killer_notes(cat: CatForm, enemy: Enemy) -> list[str]:
    applied = {name for name, *_ in killers_that_apply(cat, enemy)}
    return [
        f"{name} not applied: {enemy.label} does not have the {trait} trait."
        for name, trait in (("witch_killer", "witch"), ("eva_killer", "eva"))
        if cat.ability(name) and name not in applied
    ]


def _check_killer_alone(cat: CatForm, killers: list, others: list[str]) -> None:
    """battlecatsinfo applies a killer alone; BCU applies each step in turn (Q26)."""
    if killers and others:
        raise ReadingsDisagree(
            f"{cat.label}: {', '.join(k[0] for k in killers)} together with "
            f"{', '.join(others)}",
            {"BCU": "applies each in turn",
             "battlecatsinfo": "applies the killer alone and skips the rest"},
            "Q26",
        )


def _apply_factor(ans: int, factor: Factor, what: str) -> tuple[int, Step]:
    """truncate(ans * factor) under the exact and BCU 32-bit readings."""
    readings = {
        "exact": truncate(ans * factor.exact),
        "BCU 32-bit": truncate(f32_mul(ans, factor.bcu_f32)),
    }
    value = agree(what, readings, "Q9")
    step = Step(f"Apply {factor.step.label.lower()}, truncated", "damage_multiplier_step",
                {"damage": ans, "factor": factor.exact, "product": ans * factor.exact},
                value, readings_note(readings))
    return value, step


def _critical(ans: int) -> tuple[int, Step]:
    readings = {
        "exact": truncate(ans * Fraction(CRITICAL_PCT, 100)),
        "BCU 64-bit": truncate(ans * 0.01 * CRITICAL_PCT),
    }
    value = agree("critical hit", readings, "Q9")
    return value, Step("Critical hit: damage times 2, truncated", "critical_hit",
                       {"damage": ans, "factor": Fraction(CRITICAL_PCT, 100)}, value,
                       readings_note(readings))


def _hit_can_crit(cat: CatForm, hit_index: int) -> bool:
    ability = cat.ability("critical")
    if ability is None:
        return False
    applies = cat.hits[hit_index].abilities_apply
    if applies is None:
        raise UnsupportedMechanic(
            f"{cat.label} has critical, but whether its abilities apply to hit {hit_index} is "
            "unknown: bc-dataset does not publish the per-hit ability flags "
            "(docs/OPEN_QUESTIONS.md Q21). What to do: read the flags from the unit's wiki page "
            "or stat file and state them with --ability-hits (CLI) or hits[].abilities_apply."
        )
    return applies


def hit_damage(matchup: Matchup, hit_index: int = 0, critical: bool = False) -> Result:
    """Damage one cat hit does to the enemy."""
    cat, enemy = matchup.cat, matchup.enemy
    notes = check_cat_abilities(cat, enemy, DEALT) + check_enemy_abilities(enemy)
    if not 0 <= hit_index < len(cat.hits):
        raise InputError(
            f"hit_index {hit_index} does not exist; {cat.label} has {len(cat.hits)} hit(s), "
            "numbered from 0."
        )
    if critical and not _hit_can_crit(cat, hit_index):
        raise InputError(
            f"hit {hit_index} of {cat.label} cannot be a critical hit: the form has no critical "
            "ability, or its abilities do not apply to this hit."
        )
    attack = cat_attack(cat, matchup.levels, matchup.treasures, hit_index)
    steps: list[Step] = list(attack.steps)
    ans = attack.value

    shared = shared_traits(cat, enemy)
    trait_abilities = [(name, fn) for name, fn in OFFENSE if cat.ability(name)]
    killers = killers_that_apply(cat, enemy)
    metal = "metal" in enemy.traits
    _check_killer_alone(cat, killers, (
        ([", ".join(n for n, _ in trait_abilities)] if trait_abilities and shared else [])
        + (["a critical hit"] if critical else [])
        + (["a metal enemy"] if metal else [])))
    notes.extend(_killer_notes(cat, enemy))
    if trait_abilities:
        if shared:
            check_one_per_group(cat, OFFENSE, "trait attack")
            t, fruit_step = fruit_value(cat, enemy, matchup.treasures)
            steps.append(fruit_step)
            for _name, factor_fn in trait_abilities:
                factor = factor_fn(t)
                steps.append(factor.step)
                ans, step = _apply_factor(ans, factor, factor.step.label)
                steps.append(step)
        else:
            notes.append(
                f"{', '.join(n for n, _ in trait_abilities)} not applied: {enemy.label} has none "
                f"of the traits {cat.label} targets."
            )
    for _name, _trait, attack_fn, _defense_fn in killers:
        factor = attack_fn()
        steps.append(factor.step)
        ans, step = _apply_factor(ans, factor, factor.step.label)
        steps.append(step)

    if critical:
        ans, step = _critical(ans)
        steps.append(step)
    elif metal:
        ans = 1 if ans > 0 else 0
        steps.append(Step("Metal enemy: a hit that is not critical does 1 damage", "metal_hit",
                          {"enemy_traits": "metal"}, ans))
    steps.append(Step(f"Damage of hit {hit_index}", "hit_damage",
                      {"hit_index": hit_index, "critical": critical}, ans))
    return Result("hit_damage", ans, "damage", tuple(steps), notes=tuple(dict.fromkeys(notes)))


def _crit_chance(cat: CatForm) -> int:
    ability = cat.ability("critical")
    return ability.chance_pct if ability is not None and ability.chance_pct else 0


def burst(matchup: Matchup) -> Result:
    """Damage of one full attack (all hits), guaranteed and expected."""
    cat = matchup.cat
    p = _crit_chance(cat)
    steps: list[Step] = [hit_timing_step(cat)]
    notes: list[str] = []
    total_guaranteed = 0
    hit_values: dict[str, int] = {}
    expected_steps: list[Step] = []
    total_expected = Fraction(0)
    any_chance = False
    for i in range(len(cat.hits)):
        can_crit = _hit_can_crit(cat, i) and p > 0
        normal = hit_damage(matchup, i, critical=False)
        notes.extend(normal.notes)
        always_crit = can_crit and p == 100
        guaranteed = hit_damage(matchup, i, critical=True) if always_crit else normal
        steps.extend(guaranteed.steps)
        hit_values[f"hit_{i}"] = guaranteed.value
        total_guaranteed += guaranteed.value
        if can_crit and p < 100:
            any_chance = True
            crit = hit_damage(matchup, i, critical=True)
            chance = Fraction(p, 100)
            e = (1 - chance) * normal.value + chance * crit.value
            expected_steps.append(Step(
                f"Expected damage of hit {i} with a {p}% critical chance", "expected_critical",
                {"normal_damage": normal.value, "critical_damage": crit.value,
                 "chance_pct": p}, e))
            total_expected += e
        else:
            expected_steps.append(Step(f"Damage of hit {i} (no chance involved)", "hit_damage",
                                       {"hit_index": i}, guaranteed.value))
            total_expected += guaranteed.value
    steps.append(Step("Burst damage: sum of the hits of one attack", "burst_damage",
                      hit_values, total_guaranteed))
    expected = None
    if any_chance:
        expected_steps.append(Step("Expected burst damage: sum of expected hits",
                                   "burst_damage",
                                   {f"hit_{i}": s.output for i, s in enumerate(expected_steps)},
                                   total_expected))
        expected = Expected(total_expected, p, tuple(expected_steps))
    return Result("burst", total_guaranteed, "damage", tuple(steps), expected=expected,
                  notes=tuple(dict.fromkeys(notes)))


def dps(matchup: Matchup) -> Result:
    """Sustained damage per second against the enemy, guaranteed and expected."""
    attack = burst(matchup)
    interval = attack_interval(matchup.cat)
    frames = interval.value
    value = Fraction(attack.value * FRAMES_PER_SECOND, frames)
    interval_steps = [s for s in interval.steps if s.formula_id != "hit_timing"]
    steps = list(attack.steps) + interval_steps + [
        Step("Frame rate", "frame_rate", {}, FRAMES_PER_SECOND),
        Step("DPS: burst damage times 30, divided by the attack interval", "dps",
             {"burst_damage": attack.value, "frames_per_second": FRAMES_PER_SECOND,
              "attack_interval_frames": frames}, value),
    ]
    expected = None
    if attack.expected is not None:
        e_value = attack.expected.value * FRAMES_PER_SECOND / Fraction(frames)
        expected = Expected(e_value, attack.expected.probability_pct, tuple(
            list(attack.expected.steps) + [
                Step("Expected DPS", "dps",
                     {"expected_burst_damage": attack.expected.value,
                      "frames_per_second": FRAMES_PER_SECOND,
                      "attack_interval_frames": frames}, e_value)]))
    notes = list(attack.notes)
    if interval.basis is Basis.SOURCE:
        notes.append("The attack interval was supplied by the caller; the DPS is only as good "
                     "as that number.")
    notes.append("DPS assumes the cat attacks without interruption: no walking, knockback, "
                 "waves, surges or other battle events.")
    return Result("dps", value, "damage_per_sec", tuple(steps), expected=expected,
                  notes=tuple(notes))


def damage_taken(matchup: Matchup, hit_index: int = 0) -> Result:
    """Damage one enemy hit does to the cat, after the cat's defensive abilities."""
    cat, enemy = matchup.cat, matchup.enemy
    notes = check_cat_abilities(cat, enemy, TAKEN) + check_enemy_abilities(enemy)
    hit = enemy_attack(enemy, matchup.magnification, hit_index)
    steps: list[Step] = list(hit.steps)
    ans = hit.value
    shared = shared_traits(cat, enemy)
    defenses = [(name, fn) for name, fn in DEFENSE if cat.ability(name)]
    killers = killers_that_apply(cat, enemy)
    _check_killer_alone(cat, killers, (
        [", ".join(n for n, _ in defenses)] if defenses and shared else []))
    notes.extend(_killer_notes(cat, enemy))
    if defenses:
        if shared:
            check_one_per_group(cat, DEFENSE, "trait defense")
            t, fruit_step = fruit_value(cat, enemy, matchup.treasures)
            steps.append(fruit_step)
            for _name, factor_fn in defenses:
                factor = factor_fn(t)
                steps.append(factor.step)
                ans, step = _apply_factor(ans, factor, factor.step.label)
                steps.append(step)
        else:
            notes.append(
                f"{', '.join(n for n, _ in defenses)} not applied: {enemy.label} has none of the "
                f"traits {cat.label} targets."
            )
    for _name, _trait, _attack_fn, defense_fn in killers:
        factor = defense_fn()
        steps.append(factor.step)
        ans, step = _apply_factor(ans, factor, factor.step.label)
        steps.append(step)
    steps.append(Step(f"Damage taken from enemy hit {hit_index}", "damage_taken",
                      {"hit_index": hit_index}, ans))
    return Result("damage_taken", ans, "damage", tuple(steps), notes=tuple(dict.fromkeys(notes)))
