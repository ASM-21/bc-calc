"""Plain typed inputs: CatForm, Enemy, Levels, Treasures, Magnification, Matchup.

Each class validates its values on construction with a message a player can
act on, and has a from_dict() that reads the query shape
(schemas/query.schema.json). bc-calc never fills in a game value from memory:
every stat comes from the caller or a dataset.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from bc_calc.errors import InputError

# bc-dataset's trait names (enemies.trait_<name> and unit_form_stats.targets_<name>;
# docs/DECISIONS.md I4). Each maps by raw index to a Battle Cats Ultimate trait
# constant: floating = TB_FLOAT, traitless = TB_WHITE, aku = TB_DEMON,
# colossus = TRAIT_BARON, behemoth = TRAIT_BEAST.
KNOWN_TRAITS = frozenset({
    "red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie", "relic",
    "aku", "witch", "eva", "colossus", "behemoth", "sage",
})
# Traits that have a fruit treasure in BCU's Treasure.getFruit
# (battle/Treasure.java lines 336-357 at 8920447e), under bc-dataset's names.
FRUIT_TRAITS = ("red", "floating", "black", "metal", "angel", "alien", "zombie")

# Abilities bc-calc models (formulas.json) and abilities it recognises but that
# never enter the damage or attack-interval code it follows. Any other ability
# name raises UnsupportedMechanic where it could matter.
MODELED_CAT_ABILITIES = frozenset({
    "strong_against", "massive_damage", "insane_damage", "resistant", "insanely_tough", "critical",
    "witch_killer", "eva_killer",
})
IGNORED_FOR_DAMAGE = frozenset({"knockback", "freeze", "slow"})
# Cat abilities that only protect the cat from enemy effects, or give money, or
# let it survive a lethal hit. None appears in the hit-damage, critical or
# attack-interval code bc-calc follows (BCU EEnemy.getDamage lines 86-157,
# EUnit.getDamage lines 298-365, Entity.critCalc lines 2495-2517,
# DefaultData.getItv at 8920447e), so they are ignored for damage with a note
# (docs/DECISIONS.md D33). Names are bc-dataset's ability keys.
IGNORED_CAT_ONLY = frozenset({
    "wave_immune", "knockback_immune", "freeze_immune", "slow_immune", "weaken_immune",
    "warp_immune", "curse_immune", "toxic_immune", "surge_immune", "explosion_immune",
    "boss_wave_immune", "wave_block", "extra_money", "survive",
})
# Cat abilities that act on the enemy's state or on the battle, never on one hit's
# damage in the code bc-calc follows (BCU EEnemy.getDamage lines 86-157,
# EUnit.getDamage lines 298-365, Entity.critCalc lines 2495-2517 and Entity.damaged
# lines 1565-1874, at 8920447e). Each is ignored with its own note
# (docs/DECISIONS.md D60). The value says why.
IGNORED_CAT_EFFECTS = {
    "zombie_killer": "it only stops a Zombie enemy reviving (BCU Entity.java line 1139); "
                     "bc-calc does not count kills, and an enemy that revives is noted",
    "soulstrike": "it only lets the cat hit a Zombie's corpse (BCU Entity.getTouch, "
                  "Entity.java lines 2730-2734)",
    "barrier_breaker": "it only breaks a barrier (BCU Entity.java lines 1680-1695); an enemy "
                       "with a barrier is refused",
    "shield_pierce": "it only breaks an Aku shield (BCU Entity.java lines 1708-1722); an enemy "
                     "with a shield is refused",
    "curse": "it only switches off the enemy's own trait-targeted abilities, and no enemy "
             "ability bc-calc accepts is one",
    "base_destroyer": "it only changes damage to the enemy base (BCU EEnemy.java lines "
                      "127-128, isBase), and bc-calc's enemies are never a base",
    "weaken": "it lowers the enemy's attack after it lands; damage taken here is from an enemy "
              "that is not weakened",
    "dodge": "it makes the cat untouchable for a while after it procs (BCU Entity.java lines "
             "1627-1636); damage taken here is a hit that lands",
}
# Cat abilities that change damage only against an enemy with one trait. Against
# any other enemy they are ignored with a note; against that trait they raise,
# because bc-calc does not model them yet (D60).
TRAIT_ONLY_CAT_ABILITIES = {
    "colossus_slayer": "colossus",
    "behemoth_slayer": "behemoth",
    "sage_slayer": "sage",
    "metal_killer": "metal",
}
# Enemy abilities that never change the damage of one hit either way (D60).
IGNORED_ENEMY_ABILITIES = {
    **{name: "it only protects the enemy from a cat effect bc-calc does not count, or refuses"
       for name in ("freeze_immune", "slow_immune", "knockback_immune", "weaken_immune",
                    "wave_immune", "surge_immune", "warp_immune", "curse_immune",
                    "explosion_immune")},
    "base_destroyer": "it only changes damage to the cat base, never to a cat",
    "warp": "it moves the cat, like knockback",
    "burrow": "it moves the enemy underground for a while, where it cannot be hit",
    "revive": "it brings the enemy back after it dies; bc-calc does not count kills",
    "survive": "it lets the enemy live through a lethal hit; bc-calc does not count kills",
    "kamikaze": "the enemy dies after its attack; bc-calc does not count kills",
    "weaken": "it lowers the cat's attack after it lands; damage here is from a cat that is "
              "not weakened",
    "curse": "it switches off the cat's trait abilities after it lands; damage here is for a "
             "cat that is not cursed",
    "dodge": "it makes the enemy untouchable for a while after it procs; damage here is a hit "
             "that lands",
}
CHANCE_ABILITIES = frozenset({"critical"})

MAX_TREASURE = 300  # BCU util/Data.java line 1183 default; single-source (Q11)
MAX_FRUIT = 300  # BCU battle/Treasure.java lines 553-554 default; single-source (Q11)
GROWTH_BLOCKS = 20  # one unitlevel.csv row: 20 values, one per block of 10 levels


def _require_int(value: Any, name: str, minimum: int | None = None,
                 maximum: int | None = None, why_max: str = "") -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{name} must be a whole number, got {value!r}.")
    if minimum is not None and value < minimum:
        raise InputError(f"{name} is {value}, below the minimum of {minimum}.")
    if maximum is not None and value > maximum:
        raise InputError(f"{name} is {value}, above the maximum of {maximum}{why_max}.")
    return value


@dataclass(frozen=True)
class Levels:
    """Base level and plus level. Both sources add them before scaling."""

    base: int
    plus: int = 0

    def __post_init__(self) -> None:
        _require_int(self.base, "base level", minimum=1)
        _require_int(self.plus, "plus level", minimum=0)

    @property
    def total(self) -> int:
        return self.base + self.plus

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Levels:
        return cls(base=data["base"], plus=data.get("plus", 0))


@dataclass(frozen=True)
class Treasures:
    """Treasure values: attack, health, and fruit per trait (0 to 300 each)."""

    attack: int
    health: int
    fruit: Mapping[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        why = (" (the maximum in Battle Cats Ultimate's defaults, util/Data.java line 1183; "
               "single-source, docs/OPEN_QUESTIONS.md Q11)")
        _require_int(self.attack, "attack treasure", 0, MAX_TREASURE, why)
        _require_int(self.health, "health treasure", 0, MAX_TREASURE, why)
        for trait, value in self.fruit.items():
            if trait not in FRUIT_TRAITS:
                raise InputError(
                    f"fruit treasure for {trait!r}: bc-calc knows fruit treasures only for "
                    f"{', '.join(FRUIT_TRAITS)} (BCU battle/Treasure.java getFruit)."
                )
            _require_int(value, f"{trait} fruit treasure", 0, MAX_FRUIT, why)
        object.__setattr__(self, "fruit", dict(self.fruit))

    def fruit_for(self, trait: str) -> int:
        return self.fruit.get(trait, 0)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Treasures:
        return cls(attack=data["attack"], health=data["health"], fruit=data.get("fruit", {}))


@dataclass(frozen=True)
class Ability:
    name: str
    chance_pct: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise InputError(f"ability name must be a non-empty string, got {self.name!r}.")
        if self.name in CHANCE_ABILITIES:
            if self.chance_pct is None:
                raise InputError(f"ability {self.name!r} needs chance_pct (0 to 100).")
            _require_int(self.chance_pct, f"{self.name} chance_pct", 0, 100)
        elif self.chance_pct is not None:
            _require_int(self.chance_pct, f"{self.name} chance_pct", 0, 100)


@dataclass(frozen=True)
class CatHit:
    """One hit. abilities_apply None means unknown (bc-dataset does not publish it, Q21)."""

    attack: int
    foreswing_frames: int
    abilities_apply: bool | None = True

    def __post_init__(self) -> None:
        _require_int(self.attack, "hit attack", minimum=0)
        _require_int(self.foreswing_frames, "hit foreswing_frames", minimum=0)
        if self.abilities_apply is not None and not isinstance(self.abilities_apply, bool):
            raise InputError("hit abilities_apply must be true, false or null (unknown).")


@dataclass(frozen=True)
class CatForm:
    """A cat form's base stats as plain data."""

    hp: int
    hits: tuple[CatHit, ...]
    target_traits: frozenset[str] = frozenset()
    abilities: tuple[Ability, ...] = ()
    growth_pct: tuple[int, ...] | None = None
    time_between_attacks_frames: int | None = None
    attack_animation_frames: int | None = None
    attack_interval_frames: int | None = None
    max_level: int | None = None
    max_plus_level: int | None = None
    name: str | None = None
    unit_id: int | None = None
    form: int | None = None

    def __post_init__(self) -> None:
        _require_int(self.hp, "cat hp", minimum=1)
        hits = tuple(self.hits)
        if not 1 <= len(hits) <= 3:
            raise InputError(f"a cat attack has 1 to 3 hits, got {len(hits)}.")
        object.__setattr__(self, "hits", hits)
        traits = frozenset(self.target_traits)
        unknown = sorted(traits - KNOWN_TRAITS)
        if unknown:
            raise InputError(f"unknown trait name(s) {unknown}; known: {sorted(KNOWN_TRAITS)}.")
        object.__setattr__(self, "target_traits", traits)
        abilities = tuple(self.abilities)
        names = [a.name for a in abilities]
        if len(set(names)) != len(names):
            raise InputError(f"an ability is listed twice: {names}.")
        object.__setattr__(self, "abilities", abilities)
        if self.growth_pct is not None:
            growth = tuple(self.growth_pct)
            if len(growth) != GROWTH_BLOCKS:
                raise InputError(
                    f"growth_pct needs {GROWTH_BLOCKS} values (one unitlevel.csv row), "
                    f"got {len(growth)}."
                )
            for value in growth:
                _require_int(value, "growth value", minimum=0)
            object.__setattr__(self, "growth_pct", growth)
        for name in ("time_between_attacks_frames",):
            if getattr(self, name) is not None:
                _require_int(getattr(self, name), name, minimum=0)
        for name in ("attack_animation_frames", "attack_interval_frames", "max_level"):
            if getattr(self, name) is not None:
                _require_int(getattr(self, name), name, minimum=1)
        if self.max_plus_level is not None:
            _require_int(self.max_plus_level, "max_plus_level", minimum=0)

    def ability(self, name: str) -> Ability | None:
        for ability in self.abilities:
            if ability.name == name:
                return ability
        return None

    @property
    def label(self) -> str:
        if self.name:
            return self.name
        if self.unit_id is not None:
            return f"unit {self.unit_id} form {self.form}"
        return "cat"

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CatForm:
        growth = data.get("growth_pct")
        return cls(
            hp=data["hp"],
            hits=tuple(
                CatHit(h["attack"], h["foreswing_frames"], h.get("abilities_apply", True))
                for h in _seq(data["hits"], "cat hits")
            ),
            target_traits=frozenset(data.get("target_traits", [])),
            abilities=tuple(
                Ability(a["name"], a.get("chance_pct")) for a in data.get("abilities", [])
            ),
            growth_pct=tuple(growth) if growth is not None else None,
            time_between_attacks_frames=data.get("time_between_attacks_frames"),
            attack_animation_frames=data.get("attack_animation_frames"),
            attack_interval_frames=data.get("attack_interval_frames"),
            max_level=data.get("max_level"),
            max_plus_level=data.get("max_plus_level"),
            name=data.get("name"),
            unit_id=data.get("unit_id"),
            form=data.get("form"),
        )


@dataclass(frozen=True)
class Enemy:
    """An enemy's base stats as plain data.

    abilities None and star None mean unknown: the dataset did not give them
    (docs/DECISIONS.md D57; docs/OPEN_QUESTIONS.md Q22, Q23). Calculations that need them
    raise.
    """

    hp: int
    hit_attacks: tuple[int, ...]
    traits: frozenset[str] = frozenset()
    abilities: frozenset[str] | None = frozenset()
    star: int | None = 0
    name: str | None = None
    enemy_id: int | None = None

    def __post_init__(self) -> None:
        _require_int(self.hp, "enemy hp", minimum=1)
        hits = tuple(self.hit_attacks)
        if not 1 <= len(hits) <= 3:
            raise InputError(f"an enemy attack has 1 to 3 hits, got {len(hits)}.")
        for value in hits:
            _require_int(value, "enemy hit attack", minimum=0)
        object.__setattr__(self, "hit_attacks", hits)
        traits = frozenset(self.traits)
        unknown = sorted(traits - KNOWN_TRAITS)
        if unknown:
            raise InputError(f"unknown trait name(s) {unknown}; known: {sorted(KNOWN_TRAITS)}.")
        object.__setattr__(self, "traits", traits)
        if self.abilities is not None:
            object.__setattr__(self, "abilities", frozenset(self.abilities))
        if self.star is not None:
            _require_int(self.star, "enemy star", minimum=0)

    @property
    def label(self) -> str:
        if self.name:
            return self.name
        if self.enemy_id is not None:
            return f"enemy {self.enemy_id}"
        return "enemy"

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Enemy:
        return cls(
            hp=data["hp"],
            hit_attacks=tuple(h["attack"] for h in _seq(data["hits"], "enemy hits")),
            traits=frozenset(data["traits"]),
            abilities=(frozenset(data["abilities"]) if data.get("abilities", []) is not None
                       else None),
            star=data.get("star", 0),
            name=data.get("name"),
            enemy_id=data.get("enemy_id"),
        )


@dataclass(frozen=True)
class Magnification:
    """Stage magnification in percent. Only crown_pct 100 is supported in v1."""

    hp_pct: int = 100
    attack_pct: int = 100
    crown_pct: int = 100

    def __post_init__(self) -> None:
        _require_int(self.hp_pct, "hp magnification (percent)", minimum=1)
        _require_int(self.attack_pct, "attack magnification (percent)", minimum=1)
        _require_int(self.crown_pct, "crown multiplier (percent)", minimum=1)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Magnification:
        return cls(hp_pct=data["hp_pct"], attack_pct=data["attack_pct"],
                   crown_pct=data["crown_pct"])


@dataclass(frozen=True)
class Matchup:
    """A cat at a level with treasures, against an enemy at a stage magnification."""

    cat: CatForm
    levels: Levels
    treasures: Treasures
    enemy: Enemy
    magnification: Magnification = Magnification()


def _seq(value: Any, name: str) -> Sequence[Any]:
    if not isinstance(value, Sequence) or isinstance(value, str):
        raise InputError(f"{name} must be a list.")
    return value
