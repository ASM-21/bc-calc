"""Hit damage, burst, DPS and damage taken. SYNTHETIC inputs, hand-checked numbers.

The SYNTHETIC cat at level 10 with full treasures attacks for 70 per hit
(round(10 * 2.8) = 28; 28 * 2.5 = 70) and its interval is 37 frames.
"""

from __future__ import annotations

from fractions import Fraction

import pytest

from bc_calc import damage
from bc_calc.errors import InputError, ReadingsDisagree, UnsupportedMechanic
from bc_calc.labels import Basis, Status
from bc_calc.model import CatHit, Levels, Magnification, Matchup, Treasures
from tests.unit.helpers import ability, matchup, synthetic_cat, synthetic_enemy

RED_ENEMY = synthetic_enemy(traits=frozenset({"red"}))


def red_cat(*abilities, **kw):
    return synthetic_cat(target_traits=frozenset({"red"}), abilities=tuple(abilities), **kw)


def test_plain_hit():
    assert damage.hit_damage(matchup()).value == 70


@pytest.mark.parametrize(
    ("name", "fruit", "expected"),
    [
        ("strong_against", 0, 105),        # 70 * 1.5
        ("strong_against", 300, 126),      # 70 * 1.8
        ("massive_damage", 0, 210),  # 70 * 3
        ("massive_damage", 300, 280),  # 70 * 4
        ("insane_damage", 300, 420),  # 70 * 6
    ],
)
def test_trait_attack_multipliers(name, fruit, expected):
    m = matchup(red_cat(ability(name)), RED_ENEMY, fruit={"red": fruit})
    assert damage.hit_damage(m).value == expected


def test_trait_ability_without_shared_trait_does_nothing_and_says_so():
    m = matchup(red_cat(ability("strong_against")), synthetic_enemy(traits=frozenset({"black"})))
    result = damage.hit_damage(m)
    assert result.value == 70
    assert any("not applied" in n for n in result.notes)


def test_two_trait_attack_abilities_raise():
    m = matchup(red_cat(ability("strong_against"), ability("massive_damage")), RED_ENEMY)
    with pytest.raises(ReadingsDisagree, match="Q18"):
        damage.hit_damage(m)


def test_critical_doubles_and_metal_takes_one_otherwise():
    cat = synthetic_cat(abilities=(ability("critical", 50),))
    assert damage.hit_damage(matchup(cat), critical=True).value == 140
    metal = synthetic_enemy(traits=frozenset({"metal"}))
    assert damage.hit_damage(matchup(cat, metal)).value == 1
    assert damage.hit_damage(matchup(cat, metal), critical=True).value == 140


def test_critical_requested_without_the_ability_is_an_input_error():
    with pytest.raises(InputError, match="cannot be a critical hit"):
        damage.hit_damage(matchup(), critical=True)


def test_unmodeled_cat_ability_raises():
    cat = synthetic_cat(abilities=(ability("wave", 100),))
    with pytest.raises(UnsupportedMechanic, match="wave"):
        damage.burst(matchup(cat))


def test_unmodeled_enemy_ability_raises_and_ignored_one_is_noted():
    with pytest.raises(UnsupportedMechanic, match="barrier"):
        damage.burst(matchup(enemy=synthetic_enemy(abilities=frozenset({"barrier"}))))
    result = damage.burst(matchup(enemy=synthetic_enemy(abilities=frozenset({"knockback"}))))
    assert result.value == 70
    assert any("knockback is ignored" in n for n in result.notes)


def test_ignored_cat_ability_is_noted():
    result = damage.burst(matchup(synthetic_cat(abilities=(ability("freeze", 30),))))
    assert any("freeze is ignored" in n for n in result.notes)


def test_burst_sums_hits_and_expected_counts_only_hits_with_abilities():
    cat = synthetic_cat(
        hits=(CatHit(10, 5, True), CatHit(20, 10, False)),
        abilities=(ability("critical", 10),),
    )
    result = damage.burst(matchup(cat))
    assert result.value == 70 + 140
    # Only hit 0 can crit: 0.9 * 70 + 0.1 * 140 = 77, plus 140.
    assert result.expected is not None
    assert result.expected.value == Fraction(217)
    assert result.to_dict()["expected"]["basis"] == "modeled"


def test_burst_without_chance_has_no_expected_value():
    assert damage.burst(matchup()).expected is None


def test_dps_is_burst_times_30_over_interval():
    result = damage.dps(matchup())
    assert result.value == Fraction(70 * 30, 37)
    assert result.unit == "damage_per_sec"
    assert result.basis is Basis.DERIVED
    # Order of steps and per-step truncation is BCU-only, so the result is single-source.
    assert result.status is Status.SINGLE_SOURCE
    assert sum(1 for s in result.steps if s.formula_id == "hit_timing") == 1


def test_dps_with_supplied_interval_says_so():
    cat = synthetic_cat(attack_animation_frames=None, attack_interval_frames=60)
    result = damage.dps(matchup(cat))
    assert result.value == 35
    assert any("supplied by the caller" in n for n in result.notes)


def test_dps_without_timing_raises_unsupported_mechanic():
    with pytest.raises(UnsupportedMechanic):
        damage.dps(matchup(synthetic_cat(attack_animation_frames=None)))


@pytest.mark.parametrize(
    ("name", "fruit", "hit", "expected"),
    [("strong_against", 300, 101, 40), ("strong_against", 0, 100, 50), ("resistant", 300, 101, 20),
     ("resistant", 0, 100, 25), ("insanely_tough", 300, 100, 14),
     ("insanely_tough", 0, 100, 16)],
)
def test_damage_taken_with_defensive_abilities(name, fruit, hit, expected):
    # 101 * 0.4 = 40.4 -> 40; 101 * 0.2 = 20.2 -> 20; 100 * 1/7 = 14.28 -> 14; 100/6 -> 16.
    enemy = synthetic_enemy(traits=frozenset({"red"}), hit_attacks=(hit,))
    m = matchup(red_cat(ability(name)), enemy, fruit={"red": fruit})
    assert damage.damage_taken(m).value == expected


@pytest.mark.parametrize("name", ["strong_against", "resistant"])
def test_full_fruit_defense_on_a_whole_product_raises(name):
    # 100 * 0.4 = 40 exactly, but BCU's 32-bit factor is just under 0.4 (0.39999998),
    # so BCU gets 39. Same for Resistant (0.19999999). Nobody has checked the game (Q9).
    m = matchup(red_cat(ability(name)), RED_ENEMY, fruit={"red": 300})
    with pytest.raises(ReadingsDisagree, match="Q9"):
        damage.damage_taken(m)


def test_damage_taken_uses_magnified_enemy_attack():
    m = matchup(enemy=synthetic_enemy(hit_attacks=(100,)),
                magnification=Magnification(100, 300, 100))
    assert damage.damage_taken(m).value == 300


def test_explain_lists_every_step_and_status():
    text = damage.dps(matchup()).explain()
    assert "status: single-source" in text
    assert "[dps]" in text and "[attack_interval]" in text


def test_unknown_enemy_abilities_raise():
    m = matchup(enemy=synthetic_enemy(abilities=None))
    with pytest.raises(UnsupportedMechanic, match="Q23"):
        damage.hit_damage(m)
    with pytest.raises(UnsupportedMechanic, match="Q23"):
        damage.damage_taken(m)


def test_unknown_per_hit_flag_raises_only_for_critical():
    unknown = (CatHit(10, 8, None),)
    plain = matchup(synthetic_cat(hits=unknown))
    assert damage.hit_damage(plain).value > 0  # no chance ability: the flag does not matter
    crit = matchup(synthetic_cat(hits=unknown, abilities=(ability("critical", 50),)))
    with pytest.raises(UnsupportedMechanic, match="Q21"):
        damage.burst(crit)


@pytest.mark.parametrize(("attack", "raises"), [(29, True), (58, True), (30, False)])
def test_critical_raises_where_bcu_double_arithmetic_is_not_exactly_double(attack, raises):
    # BCU Entity.critCalc: (int)(ans * 0.01 * 200) in doubles. 29 * 0.01 * 200 is
    # 57.99999999999999, so BCU gives 57 where exact doubling gives 58. bc-calc must
    # refuse there (docs/LIMITATIONS.md), not pick one.
    hit = (CatHit(attack, 8, True),)
    cat = synthetic_cat(hits=hit, abilities=(ability("critical", 50),))
    m = Matchup(cat=cat, levels=Levels(1), treasures=Treasures(0, 0), enemy=synthetic_enemy())
    if raises:
        with pytest.raises(ReadingsDisagree, match="Q9"):
            damage.hit_damage(m, critical=True)
    else:
        assert damage.hit_damage(m, critical=True).value == 2 * attack


# Witch Killer and EVA Angel Killer (D58): x5 attack, 1/10 and 1/5 damage taken.
WITCH = synthetic_enemy(traits=frozenset({"witch"}), hit_attacks=(101,))
EVA = synthetic_enemy(traits=frozenset({"eva"}), hit_attacks=(101,))


@pytest.mark.parametrize(
    ("name", "enemy", "attack", "taken"),
    [("witch_killer", WITCH, 350, 10),  # 70 * 5; 101 / 10 = 10.1 -> 10
     ("eva_killer", EVA, 350, 20)],     # 70 * 5; 101 / 5 = 20.2 -> 20
)
def test_killer_factors_against_their_trait(name, enemy, attack, taken):
    m = matchup(synthetic_cat(abilities=(ability(name),)), enemy)
    hit = damage.hit_damage(m)
    assert hit.value == attack
    assert f"{name}_attack" in {s.formula_id for s in hit.steps}
    assert damage.damage_taken(m).value == taken


def test_killer_needs_the_enemy_trait_not_the_cat_target():
    # The cat targets no trait; the killer still applies to a Witch ...
    cat = synthetic_cat(abilities=(ability("witch_killer"),))
    assert damage.hit_damage(matchup(cat, WITCH)).value == 350
    # ... and not to an EVA Angel, with a note saying so.
    result = damage.hit_damage(matchup(cat, EVA))
    assert result.value == 70
    assert any("witch_killer not applied" in n for n in result.notes)
    assert damage.damage_taken(matchup(cat, EVA)).value == 101


def test_killer_applies_to_hits_whose_ability_flag_is_off():
    cat = synthetic_cat(hits=(CatHit(10, 5, True), CatHit(10, 10, False)),
                        abilities=(ability("eva_killer"),))
    assert damage.burst(matchup(cat, EVA)).value == 350 + 350


def test_killer_with_a_trait_ability_on_a_shared_trait_raises():
    cat = synthetic_cat(target_traits=frozenset({"witch"}),
                        abilities=(ability("witch_killer"), ability("strong_against")))
    with pytest.raises(ReadingsDisagree, match="Q26"):
        damage.hit_damage(matchup(cat, WITCH))
    with pytest.raises(ReadingsDisagree, match="Q26"):
        damage.damage_taken(matchup(cat, WITCH))
    # On a trait the enemy does not have, Strong Against does nothing and the killer applies.
    red = synthetic_cat(target_traits=frozenset({"red"}),
                        abilities=(ability("witch_killer"), ability("strong_against")))
    assert damage.hit_damage(matchup(red, WITCH)).value == 350


def test_killer_with_a_critical_hit_raises():
    cat = synthetic_cat(abilities=(ability("witch_killer"), ability("critical", 10)))
    with pytest.raises(ReadingsDisagree, match="Q26"):
        damage.hit_damage(matchup(cat, WITCH), critical=True)
    with pytest.raises(ReadingsDisagree, match="Q26"):
        damage.burst(matchup(cat, WITCH))
    # Against an enemy the killer does not apply to, critical works as before.
    assert damage.burst(matchup(cat, EVA)).value == 70


# D60: abilities that cannot change one hit's damage, and trait-only abilities.

@pytest.mark.parametrize("name", ["zombie_killer", "soulstrike", "barrier_breaker",
                                  "shield_pierce", "curse", "base_destroyer", "weaken", "dodge"])
def test_cat_effects_are_ignored_with_their_own_note(name):
    cat = synthetic_cat(abilities=(ability(name, 30),))
    for result in (damage.hit_damage(matchup(cat)), damage.damage_taken(matchup(cat))):
        assert any(n.startswith(f"{name} is ignored:") for n in result.notes)
    assert damage.hit_damage(matchup(cat)).value == 70
    assert damage.damage_taken(matchup(cat)).value == damage.damage_taken(matchup()).value


@pytest.mark.parametrize(("name", "trait"), [("colossus_slayer", "colossus"),
                                             ("behemoth_slayer", "behemoth"),
                                             ("sage_slayer", "sage"),
                                             ("metal_killer", "metal")])
def test_trait_only_abilities_apply_only_to_their_trait(name, trait):
    cat = synthetic_cat(abilities=(ability(name),))
    result = damage.hit_damage(matchup(cat, RED_ENEMY))
    assert result.value == 70
    assert any(f"{name} not applied" in n and trait in n for n in result.notes)
    with pytest.raises(UnsupportedMechanic, match=f"{name}.*{trait}"):
        damage.hit_damage(matchup(cat, synthetic_enemy(traits=frozenset({trait}))))


def test_slayers_raise_on_damage_taken_but_metal_killer_does_not():
    behemoth = synthetic_enemy(traits=frozenset({"behemoth"}))
    with pytest.raises(UnsupportedMechanic, match="behemoth_slayer"):
        damage.damage_taken(matchup(synthetic_cat(abilities=(ability("behemoth_slayer"),)),
                                    behemoth))
    metal = synthetic_enemy(traits=frozenset({"metal"}))
    result = damage.damage_taken(matchup(synthetic_cat(abilities=(ability("metal_killer"),)),
                                         metal))
    assert any("metal_killer is ignored" in n for n in result.notes)


def test_trait_only_abilities_without_an_enemy_still_raise():
    with pytest.raises(UnsupportedMechanic, match="sage_slayer"):
        damage.check_cat_abilities(synthetic_cat(abilities=(ability("sage_slayer"),)))


def test_attacks_only_needs_a_shared_trait():
    cat = red_cat(ability("attacks_only"))
    assert damage.hit_damage(matchup(cat, RED_ENEMY)).value == 70
    black = synthetic_enemy(traits=frozenset({"black"}))
    with pytest.raises(UnsupportedMechanic, match="would not start an attack"):
        damage.hit_damage(matchup(cat, black))
    taken = damage.damage_taken(matchup(cat, black))
    assert any("attacks_only is ignored" in n for n in taken.notes)


@pytest.mark.parametrize("name", ["freeze_immune", "wave_immune", "curse_immune",
                                  "base_destroyer", "warp", "burrow", "revive", "survive",
                                  "kamikaze", "weaken", "curse", "dodge"])
def test_enemy_abilities_that_cannot_change_a_hit_are_noted(name):
    m = matchup(enemy=synthetic_enemy(abilities=frozenset({name})))
    result = damage.hit_damage(m)
    assert result.value == 70
    assert f"enemy {name} is ignored:" in " ".join(result.notes)


@pytest.mark.parametrize("name", ["barrier", "aku_shield", "toxic", "critical", "strengthen",
                                  "savage_blow", "wave", "surge", "counter_surge",
                                  "death_surge"])
def test_enemy_abilities_that_change_damage_still_raise(name):
    with pytest.raises(UnsupportedMechanic, match=name):
        damage.burst(matchup(enemy=synthetic_enemy(abilities=frozenset({name}))))
    with pytest.raises(UnsupportedMechanic, match=name):
        damage.damage_taken(matchup(enemy=synthetic_enemy(abilities=frozenset({name}))))


@pytest.mark.parametrize("name", ["wave", "surge", "strengthen", "savage_blow", "explosion",
                                  "mini_wave", "mini_surge", "metal", "counter_surge"])
def test_cat_abilities_that_change_damage_still_raise(name):
    with pytest.raises(UnsupportedMechanic, match=name):
        damage.hit_damage(matchup(synthetic_cat(abilities=(ability(name, 50),))))
