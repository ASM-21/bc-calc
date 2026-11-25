"""Generate bc-calc's JSON Schemas in schemas/ from one place.

The schemas are the contract for queries, results, the three test tiers, the
test vectors and the formula registry. Edit this file, then regenerate; never
edit the generated schema files by hand.

Examples:
  python tools/gen_schemas.py            write schemas/*.schema.json
  python tools/gen_schemas.py --check    fail if a schema file is out of date

Exit codes: 0 ok, 1 a schema file is out of date (--check).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BASE = "https://github.com/ASM-21/bc-calc/schemas/"
DRAFT = "https://json-schema.org/draft/2020-12/schema"
SV = {
    "description": "Version of this schema, SemVer.",
    "examples": ["1.0.0"],
    "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$",
    "type": "string",
    "x-unit": None,
}


def p(type_, description, unit, examples, **extra):
    d = {"description": description, "examples": examples, "x-unit": unit}
    if type_ is not None:
        d["type"] = type_
    d.update(extra)
    return d


def obj(properties, required, **extra):
    d = {"additionalProperties": False, "properties": properties, "required": required,
         "type": "object"}
    d.update(extra)
    return d


QUANTITIES = [
    "level_multiplier", "cat_hp", "cat_attack", "enemy_hp", "enemy_attack",
    "attack_interval", "hit_damage", "burst", "dps", "damage_taken",
]
# bc-dataset's trait names (enemies.trait_<name>, unit_form_stats.targets_<name>),
# docs/inputs/bc-dataset/DATA_DICTIONARY.md; docs/DECISIONS.md I4.
TRAITS = [
    "red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie", "relic",
    "aku", "witch", "eva", "colossus", "behemoth", "sage",
]
FRUIT_TRAITS = ["red", "floating", "black", "metal", "angel", "alien", "zombie"]
TRAITS_DOC = (
    "Trait names are bc-dataset's: " + ", ".join(TRAITS) + " (docs/DECISIONS.md I4)."
)
TRAIT_ITEMS = {"type": "string", "enum": TRAITS}

hit_cat = obj(
    {
        "attack": p("integer", "Base attack of this hit at level 1 with no treasures, as in the unit's stat file.", "damage", [8, 4400], minimum=0),
        "foreswing_frames": p("integer", "Frames from the start of the attack to this hit (the stat file's foreswing value for this hit, counted from the attack start).", "frames", [8, 15], minimum=0),
        "abilities_apply": p(["boolean", "null"], "Whether the unit's abilities apply to this hit (the per-hit ability flag in the stat file). Optional; true when left out. Null means unknown: bc-dataset does not publish the flag (docs/OPEN_QUESTIONS.md Q21), and a chance-based ability such as critical then raises UnsupportedMechanic. Trait abilities apply to every hit (BCU AtkModelEntity.java line 143).", None, [True, None]),
    },
    ["attack", "foreswing_frames"],
)
hit_cat.update({"description": "One hit of the cat's attack.", "examples": [{"attack": 8, "foreswing_frames": 8, "abilities_apply": True}], "x-unit": None})

ability = obj(
    {
        "name": p("string", "Ability name, as in bc-dataset's unit_form_abilities.ability. bc-calc models: strong_against, massive_damage, insane_damage, resistant, insanely_tough, critical. It ignores knockback, freeze and slow for damage, with a note. Any other name raises UnsupportedMechanic.", None, ["critical", "strong_against"], minLength=1),
        "chance_pct": p(["integer", "null"], "Chance in percent for a probabilistic ability such as critical; null for abilities that always apply.", "pct", [5, None], minimum=0, maximum=100),
    },
    ["name"],
)
ability.update({"description": "One ability of a cat form.", "examples": [{"name": "critical", "chance_pct": 5}], "x-unit": None})

cat = obj(
    {
        "name": p(["string", "null"], "Display name, for explanations only. Never used in a calculation.", None, ["SYNTHETIC cat", None]),
        "unit_id": p(["integer", "null"], "bc-dataset unit_id, when the form comes from a dataset; null otherwise.", None, [0, None], minimum=0),
        "form": p(["integer", "null"], "bc-dataset form index, when the form comes from a dataset; null otherwise.", None, [0, None], minimum=0),
        "hp": p("integer", "Base health at level 1 with no treasures, as in the unit's stat file.", "hp", [100], minimum=1),
        "hits": p("array", "The hits of one attack, in order. One to three entries.", None, [[{"attack": 8, "foreswing_frames": 8, "abilities_apply": True}]], items=hit_cat, minItems=1, maxItems=3),
        "time_between_attacks_frames": p(["integer", "null"], "Time between attacks in frames, already converted from the stat file (stat file value times 2). Null when unknown.", "frames", [30, None], minimum=0),
        "attack_animation_frames": p(["integer", "null"], "Length of the attack animation in frames. Needed to compute the attack interval. Not published by bc-dataset (docs/OPEN_QUESTIONS.md Q3); null when unknown.", "frames", [18, None], minimum=1),
        "attack_interval_frames": p(["integer", "null"], "Attack interval in frames supplied by the caller (for example read from another tool). When set, bc-calc uses it as given and labels it basis source.", "frames", [37, None], minimum=1),
        "growth_pct": p(["array", "null"], "The unit's 20 level growth values in percent, one per block of 10 levels: bc-dataset's units.growth_pct_lv001_010 to growth_pct_lv191_200 in order (one row of unitlevel.csv). Null when unknown.", "pct", [[20, 20, 20, 20, 20, 20, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]], items={"type": "integer", "minimum": 0}, minItems=20, maxItems=20),
        "max_level": p(["integer", "null"], "Highest base level for this unit (bc-dataset units.max_level, unitbuy.csv). Used only to validate input; null skips the check.", "level", [20, None], minimum=1),
        "max_plus_level": p(["integer", "null"], "Highest plus level for this unit (bc-dataset units.max_plus_level, unitbuy.csv). Used only to validate input; null skips the check.", "level", [90, None], minimum=0),
        "target_traits": p("array", "Traits the form's trait abilities target (bc-dataset unit_form_stats.targets_<name>). " + TRAITS_DOC, None, [["red", "floating"], []], items=TRAIT_ITEMS, uniqueItems=True),
        "abilities": p("array", "Abilities of the form.", None, [[{"name": "critical", "chance_pct": 5}], []], items=ability),
    },
    ["hp", "hits", "target_traits", "abilities"],
)
cat.update({"description": "A cat form's base stats, as plain data. Values come from the unit's stat files or bc-dataset; bc-calc never fills them in from memory.", "examples": [{"hp": 100, "hits": [{"attack": 8, "foreswing_frames": 8, "abilities_apply": True}], "target_traits": [], "abilities": []}], "x-unit": None})

enemy_hit = obj({"attack": p("integer", "Base attack of this hit before magnification.", "damage", [8], minimum=0)}, ["attack"])
enemy_hit.update({"description": "One hit of the enemy's attack.", "examples": [{"attack": 8}], "x-unit": None})

enemy = obj(
    {
        "name": p(["string", "null"], "Display name, for explanations only.", None, ["SYNTHETIC enemy", None]),
        "enemy_id": p(["integer", "null"], "bc-dataset enemy_id, when the enemy comes from a dataset; null otherwise.", None, [0, None], minimum=0),
        "hp": p("integer", "Base health before stage magnification.", "hp", [90], minimum=1),
        "hits": p("array", "The hits of one enemy attack, in order.", None, [[{"attack": 8}]], items=enemy_hit, minItems=1, maxItems=3),
        "traits": p("array", "The enemy's traits (bc-dataset enemies.trait_<name>). " + TRAITS_DOC, None, [["red"], []], items=TRAIT_ITEMS, uniqueItems=True),
        "star": p(["integer", "null"], "Star value from the enemy's data (t_unit.csv index 69 in BCU's reading; 0 means none). Optional; 0 when left out. Null means unknown (bc-calc 0.1.0 does not read bc-dataset's enemies.star_code yet, docs/DECISIONS.md D44 and docs/OPEN_QUESTIONS.md Q22), and the enemy's magnified stats then raise UnsupportedMechanic.", None, [0, None], minimum=0),
        "abilities": p(["array", "null"], "Names of the enemy's abilities. Any ability that could change the damage it takes or deals in a requested calculation raises UnsupportedMechanic. Null means unknown (bc-calc 0.1.0 does not read bc-dataset's enemy_abilities table yet, docs/DECISIONS.md D44 and docs/OPEN_QUESTIONS.md Q23), and every calculation against the enemy then raises.", None, [[], ["knockback"], None], items={"type": "string"}, uniqueItems=True),
    },
    ["hp", "hits", "traits"],
)
enemy.update({"description": "An enemy's base stats, as plain data.", "examples": [{"hp": 90, "hits": [{"attack": 8}], "traits": [], "abilities": []}], "x-unit": None})

levels = obj(
    {
        "base": p("integer", "Base level (the level reached with XP).", "level", [30], minimum=1),
        "plus": p("integer", "Plus level (the +N part).", "level", [0, 10], minimum=0),
    },
    ["base", "plus"],
)
levels.update({"description": "The cat's level. bc-calc adds base and plus levels before scaling, as both sources do.", "examples": [{"base": 30, "plus": 0}], "x-unit": None})

fruit = obj({t: p("integer", f"Fruit treasure value for the {t} trait, 0 to 300.", "treasure", [300, 0], minimum=0, maximum=300) for t in FRUIT_TRAITS}, [])
fruit.update({"description": "Fruit treasure values per trait. A missing trait counts as 0.", "examples": [{"red": 300}], "x-unit": None})

treasures = obj(
    {
        "attack": p("integer", "Attack treasure value, 0 to 300.", "treasure", [300, 0], minimum=0, maximum=300),
        "health": p("integer", "Health (defense) treasure value, 0 to 300.", "treasure", [300, 0], minimum=0, maximum=300),
        "fruit": fruit,
    },
    ["attack", "health"],
)
treasures.update({"description": "Treasure values. 300 is the default maximum in Battle Cats Ultimate (single-source, open question Q11).", "examples": [{"attack": 300, "health": 300, "fruit": {}}], "x-unit": None})

magnification = obj(
    {
        "hp_pct": p("integer", "Stage health magnification in percent (100 = normal).", "pct", [100, 400], minimum=1),
        "attack_pct": p("integer", "Stage attack magnification in percent (100 = normal).", "pct", [100, 400], minimum=1),
        "crown_pct": p("integer", "Crown (star) difficulty multiplier in percent. Only 100 is supported in v1.", "pct", [100], minimum=1),
    },
    ["hp_pct", "attack_pct", "crown_pct"],
)
magnification.update({"description": "Stage magnification for an enemy.", "examples": [{"hp_pct": 100, "attack_pct": 100, "crown_pct": 100}], "x-unit": None})

column_status = {
    "type": "object",
    "additionalProperties": {"type": "string", "enum": ["verified-in-game", "cross-checked", "single-source", "unverified"]},
    "description": "Each dataset column used, as table.column, with the suite verification label bc-dataset gives it in its _columns table.",
    "examples": [{"unit_form_stats.hp": "cross-checked"}],
    "x-unit": None,
}
column_unproven = {
    "type": "object",
    "additionalProperties": {"type": "boolean"},
    "description": "The same columns as column_status. True when bc-dataset labels the column cross-checked but its sources are not shown to be independent of each other (shown to people as cross-checked*). Read from the per-column independence_unproven field of bc-dataset's _columns table (table schema 1.2.0 and later; only an explicit false clears it). Inputs without that field count every cross-checked column as true (docs/DECISIONS.md D41). In bc-dataset f48d1eb the cross-checked columns rest on Battle Cats Ultimate and bc-dataset's wiki sample, whose independence is not shown, so they are true. Added in query and result schema 1.1.0.",
    "examples": [{"unit_form_stats.hp": True}],
    "x-unit": None,
}
tables = {
    "type": "object",
    "additionalProperties": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
    "description": "Each dataset table read, with the SHA-256 of its CSV file as read.",
    "examples": [{"units": "0" * 64}],
    "x-unit": None,
}
input_source = obj(
    {
        "dataset": p("string", "Name of the dataset the inputs were read from.", None, ["bc-dataset"]),
        "dataset_repo": p("string", "Repository of that dataset.", None, ["https://github.com/ASM-21/bc-dataset"]),
        "region": p("string", "Region code of the data.", None, ["en"], enum=["en", "jp", "kr", "tw"]),
        "game_version": p("string", "Game version of the data, as the dataset publishes it.", None, ["15.6.1"]),
        "dataset_schema_version": p("string", "schema_version of the dataset's tables.", None, ["1.0.0"]),
        "builder_version": p(["string", "null"], "Version of the dataset builder, when known.", None, ["0.1.0", None]),
        "source_name": p(["string", "null"], "The dataset's own upstream source.", None, ["BCData (fieryhenry), Forgejo"]),
        "source_repo": p(["string", "null"], "Repository of that upstream source.", None, ["https://github.com/fieryhenry/BCData"]),
        "source_commit": p(["string", "null"], "Upstream commit the dataset was built from.", None, ["8644713249966c10a880e056c2f3e58fe21cd4a3"]),
        "retrieved_utc": p(["string", "null"], "When the dataset fetched its upstream, ISO 8601 UTC.", "utc", ["2026-10-22T21:43:35Z", None]),
        "origin": p("string", "File or folder name the tables were read from (no directories, so results stay comparable between machines).", None, ["bc-dataset-en-15.6.1.zip", "bc-dataset-sample-en"]),
        "partial": p("boolean", "True when a table has fewer rows than the dataset's _versions table lists, for example a committed sample.", None, [False, True]),
        "tables": tables,
        "column_status": column_status,
        "column_independence_unproven": column_unproven,
        "data_credit": p("string", "The credit BCData's maintainer asked for, in his words, for the game data the dataset was built from (docs/DECISIONS.md D51, D55). The bc-dataset loader sets it, and every result bc-calc writes from a dataset carries it, also for older query files without it. Added in query and result schema 1.2.0.", None, ["game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) which is hosted by fieryhenry (https://codeberg.org/fieryhenry)"]),
    },
    ["dataset", "dataset_repo", "region", "game_version", "dataset_schema_version", "builder_version", "source_name", "source_repo", "source_commit", "retrieved_utc", "origin", "partial", "tables", "column_status"],
)
input_source.update({"description": "Where the query's inputs were read from (CLAUDE.md A2). Set by the bc-dataset loader; null or absent for inputs typed by hand.", "examples": [None], "x-unit": None})
input_source_or_null = {"anyOf": [input_source, {"type": "null"}], "description": input_source["description"], "examples": [None], "x-unit": None}
assumptions = p("array", "Things the caller stated because bc-calc does not have them from the dataset, such as per-hit ability flags (not published) or that an enemy has no star and no unmodeled ability (not read in 0.1.0; docs/DECISIONS.md D31, D44). Copied into the result's notes.", None, [[], ["The caller states that enemy 0 has no star and no ability bc-calc does not model."]], items={"type": "string"})

query = {
    "$id": BASE + "query.schema.json",
    "$schema": DRAFT,
    "title": "Calculation query",
    "description": "Everything one bc-calc calculation needs, as plain data. The same shape is used by the CLI's JSON input, golden cases, reference cases, regression cases and test vectors.",
    **obj(
        {
            "schema_version": SV,
            "quantity": p("string", "What to compute.", None, ["cat_hp", "dps"], enum=QUANTITIES),
            "cat": cat,
            "levels": levels,
            "treasures": treasures,
            "enemy": enemy,
            "magnification": magnification,
            "hit_index": p("integer", "Which hit, counting from 0, for cat_attack, hit_damage and damage_taken.", None, [0], minimum=0),
            "critical": p("boolean", "For hit_damage: compute the hit as a critical hit.", None, [False]),
            "input_source": input_source_or_null,
            "assumptions": assumptions,
        },
        ["schema_version", "quantity"],
    ),
}

STEP = obj(
    {
        "label": p("string", "Plain-language name of the step.", None, ["Level multiplier"]),
        "formula_id": p("string", "Formula registry id (see docs/FORMULAS.md).", None, ["level_multiplier"]),
        "inputs": p("object", "Inputs of this step, by name. Values are numbers, strings or booleans.", None, [{"level": 30}]),
        "output": p(["number", "string", "boolean", "null"], "The step's result.", None, [6.8, 280]),
        "note": p(["string", "null"], "Optional remark, for example which reading was used.", None, [None]),
    },
    ["label", "formula_id", "inputs", "output", "note"],
)
STEP.update({"description": "One step of the calculation, in order.", "examples": [{"label": "Level multiplier", "formula_id": "level_multiplier", "inputs": {"level": 1}, "output": 1.0, "note": None}], "x-unit": None})

STATUS = ["verified-in-game", "cross-checked", "single-source", "unverified"]
BASIS = ["source", "derived", "modeled"]

expected = obj(
    {
        "value": p("number", "Expected (average) value.", "see unit", [11.5]),
        "basis": p("string", "Always modeled for expected values.", None, ["modeled"], enum=["modeled"]),
        "probability_pct": p("number", "The probability used, in percent.", "pct", [5]),
        "steps": p("array", "Steps of the expected-value calculation.", None, [[]], items=STEP),
    },
    ["value", "basis", "probability_pct", "steps"],
)
expected.update({"description": "Expected value for probabilistic abilities, or null when none apply.", "examples": [None], "x-unit": None})
expected = {"anyOf": [expected, {"type": "null"}], "description": "Expected value for probabilistic abilities, or null when none apply.", "examples": [None], "x-unit": None}

result = {
    "$id": BASE + "result.schema.json",
    "$schema": DRAFT,
    "title": "Calculation result",
    "description": "What bc-calc returns for one calculation: the value, how it was obtained, how well it is verified, and every step so a reader can redo it by hand.",
    **obj(
        {
            "schema_version": SV,
            "quantity": p("string", "What was computed.", None, ["cat_hp"], enum=QUANTITIES),
            "value": p("number", "The result. For probabilistic abilities this is the guaranteed value (no proc).", "see unit", [700, 25.3]),
            "unit": p("string", "Unit of value.", None, ["hp", "damage", "frames", "damage_per_sec", "multiplier"]),
            "basis": p("string", "source: read directly from an input; derived: computed from sources; modeled: an expectation or heuristic.", None, ["derived"], enum=BASIS),
            "status": p("string", "Weakest verification status among the formulas used (CLAUDE.md A3). Always one of the four A3 values; see independence_unproven for the asterisk.", None, ["cross-checked"], enum=STATUS),
            "independence_unproven": p("boolean", "True when status is cross-checked but the agreeing sources are not shown to be independent of each other (shown to people as cross-checked*). Always false for other statuses. Added in result schema 1.1.0.", None, [True, False]),
            "status_note": p("string", "One-line plain explanation of the status.", None, ["Two independent sources agree; their independence is not proven (open question Q2)."]),
            "steps": p("array", "Ordered steps.", None, [[]], items=STEP),
            "expected": expected,
            "notes": p("array", "Plain remarks, such as abilities that were ignored and why, and anything the caller stated.", None, [[]], items={"type": "string"}),
            "input_source": input_source_or_null,
            "bc_calc_version": p("string", "Version of bc-calc that produced the result.", None, ["0.1.0"]),
        },
        ["schema_version", "quantity", "value", "unit", "basis", "status", "independence_unproven", "status_note", "steps", "expected", "notes", "input_source", "bc_calc_version"],
    ),
}

QREF = {"$ref": BASE + "query.schema.json", "description": "The calculation, in the query shape (schemas/query.schema.json).", "examples": [{"schema_version": "1.0.0", "quantity": "cat_hp"}], "x-unit": None}

golden = {
    "$id": BASE + "golden_case.schema.json",
    "$schema": DRAFT,
    "title": "Golden case (in-game observation)",
    "description": "A value a person saw in the game (S4), with the inputs needed to recompute it. Only golden cases can make a formula verified-in-game. Stored as YAML in tests/golden/.",
    **obj(
        {
            "schema_version": SV,
            "case_id": p("string", "Stable id, G followed by four digits.", None, ["G0001"], pattern="^G[0-9]{4}$"),
            "query": QREF,
            "observed_value": p("number", "The value the game showed.", "see query quantity", [700]),
            "where_seen": p("string", "Exactly where in the game the value was read.", None, ["Cat Guide, Basic Cat, level 10, health"]),
            "game_version": p("string", "Game version as shown in the game.", None, ["15.6.0"], pattern="^[0-9]+\\.[0-9]+(\\.[0-9]+)?$"),
            "region": p("string", "Region code.", None, ["en"], enum=["en", "jp", "kr", "tw"]),
            "observer": p("string", "Who observed it (GitHub handle or name they chose).", None, ["ASM-21"]),
            "observed_on": p("string", "Date of the observation, YYYY-MM-DD.", None, ["2026-11-01"], pattern="^[0-9]{4}-[0-9]{2}-[0-9]{2}$"),
            "evidence": p("string", "Screenshot file name in tests/golden/evidence/ or exact steps someone else can repeat.", None, ["Open Cat Guide, pick Basic Cat, set level 10, read Health."]),
            "issue_url": p(["string", "null"], "Link to the GitHub issue that submitted the case, if any.", None, [None]),
        },
        ["schema_version", "case_id", "query", "observed_value", "where_seen", "game_version", "region", "observer", "observed_on", "evidence", "issue_url"],
    ),
}

reference = {
    "$id": BASE + "reference_case.schema.json",
    "$schema": DRAFT,
    "title": "Reference case (independent implementation)",
    "description": "A value produced by an independent implementation (for example Battle Cats Ultimate or battlecatsinfo) for the same inputs. Agreement shows two implementations agree, not that the game agrees. Stored as JSON in tests/reference/.",
    **obj(
        {
            "schema_version": SV,
            "case_id": p("string", "Stable id, R followed by four digits.", None, ["R0001"], pattern="^R[0-9]{4}$"),
            "query": QREF,
            "reference_value": p("number", "The value the independent implementation gave.", "see query quantity", [37]),
            "tool": p("string", "Name of the independent implementation.", None, ["battlecatsinfo"]),
            "tool_version": p("string", "Version, tag or commit of that implementation.", None, ["4baf8c1b468230a14f9350d646f60d888e3fe75d"]),
            "tool_url": p("string", "Where the implementation lives.", None, ["https://github.com/battlecatsinfo/battlecatsinfo.github.io"]),
            "tool_license": p("string", "Licence of the implementation, or unverified.", None, ["MIT"]),
            "where": p("string", "File and field or test the value was read from.", None, ["data/catstat.tsv, column attack_frequency, first row of unit 0"]),
            "inputs_from": p("string", "Where the query's inputs came from.", None, ["catstat.tsv numeric columns at the same commit"]),
            "recorded_on": p("string", "Date recorded, YYYY-MM-DD.", None, ["2026-10-22"], pattern="^[0-9]{4}-[0-9]{2}-[0-9]{2}$"),
        },
        ["schema_version", "case_id", "query", "reference_value", "tool", "tool_version", "tool_url", "tool_license", "where", "inputs_from", "recorded_on"],
    ),
}

regression = {
    "$id": BASE + "regression_case.schema.json",
    "$schema": DRAFT,
    "title": "Regression case (bc-calc's own earlier output)",
    "description": "bc-calc's own earlier output for a query. Regression only: it detects drift between versions and proves nothing about the game. Stored as JSON in tests/regression/.",
    **obj(
        {
            "schema_version": SV,
            "case_id": p("string", "Stable id, X followed by four digits.", None, ["X0001"], pattern="^X[0-9]{4}$"),
            "query": QREF,
            "recorded_value": p(["number", "null"], "The value bc-calc returned, or null when it raised an error.", "see query quantity", [700, None]),
            "recorded_error": p(["string", "null"], "The error class bc-calc raised, or null when it returned a value.", None, [None, "UnsupportedMechanic"]),
            "bc_calc_version": p("string", "bc-calc version that recorded it.", None, ["0.1.0"]),
            "recorded_on": p("string", "Date recorded, YYYY-MM-DD.", None, ["2026-10-22"], pattern="^[0-9]{4}-[0-9]{2}-[0-9]{2}$"),
            "regression_only": p("boolean", "Always true: a reminder that this is not evidence about the game.", None, [True], const=True),
        },
        ["schema_version", "case_id", "query", "recorded_value", "recorded_error", "bc_calc_version", "recorded_on", "regression_only"],
    ),
}

wiki_case = {
    "$id": BASE + "wiki_case.schema.json",
    "$schema": DRAFT,
    "title": "Wiki example case (a worked example on a wiki page)",
    "description": "A worked example, or a value a page shows (such as an attack cycle on a cat page), from a Battle Cats Wiki page revision (S3), with the inputs the page states. Agreement shows bc-calc and the wiki's own arithmetic agree. It is not an in-game observation and never makes a formula verified-in-game. Stored as JSON in tests/wiki/.",
    **obj(
        {
            "schema_version": SV,
            "case_id": p("string", "Stable id, W followed by four digits.", None, ["W0001"], pattern="^W[0-9]{4}$"),
            "query": QREF,
            "wiki_value": p("number", "The value the wiki page gives (its worked example, or the value it shows).", "see query quantity", [5400]),
            "example": p("string", "Which worked example, in a few words.", None, ["Vaulter Cat HP at level 20, maximum Legendary Cat Shield"]),
            "page": p("string", "Wiki page title.", None, ["Level-up"]),
            "revision_url": p("string", "Permanent revision link (oldid).", None, ["https://battlecats.miraheze.org/w/index.php?title=Level-up&oldid=437316"], pattern="^https://battlecats\\.miraheze\\.org/w/index\\.php\\?title=[^&]+&oldid=[0-9]+$"),
            "section": p("string", "Section of the page.", None, ["Calculating Stats"]),
            "inputs_from": p("string", "How the query's inputs were read from the page.", None, ["Initial HP 450 as stated; 20% growth per level from the page's (n + 4) / 5 rule."]),
            "licence": p("string", "Licence of the wiki text.", None, ["CC BY-SA 4.0"], const="CC BY-SA 4.0"),
            "read_how": p("string", "How and when the page was read.", None, ["Read 2026-10-23 through a browser; see docs/RECON.md section 9."]),
            "recorded_on": p("string", "Date recorded, YYYY-MM-DD.", None, ["2026-10-23"], pattern="^[0-9]{4}-[0-9]{2}-[0-9]{2}$"),
            "not_in_game_observation": p("boolean", "Always true: a reminder that this is a wiki calculation, not a value seen in the game.", None, [True], const=True),
        },
        ["schema_version", "case_id", "query", "wiki_value", "example", "page", "revision_url", "section", "inputs_from", "licence", "read_how", "recorded_on", "not_in_game_observation"],
    ),
}

vector_case = obj(
    {
        "case_id": p("string", "Id of the case in its tier (G, R, W or X followed by four digits).", None, ["R0001"], pattern="^[GRWX][0-9]{4}$"),
        "tier": p("string", "golden: in-game observation; reference: independent implementation; wiki: a wiki page's worked example; regression: bc-calc's own earlier output (proves nothing about the game).", None, ["reference"], enum=["golden", "reference", "wiki", "regression"]),
        "query": QREF,
        "expected_value": p(["number", "null"], "Value a port must return, or null when it must raise.", "see query quantity", [37, None]),
        "expected_error": p(["string", "null"], "Error class a port must raise, or null.", None, [None, "UnsupportedMechanic"]),
    },
    ["case_id", "tier", "query", "expected_value", "expected_error"],
)
vector_case.update({"description": "One test vector.", "examples": [{"case_id": "R0001", "tier": "reference", "query": {"schema_version": "1.0.0", "quantity": "cat_hp"}, "expected_value": 250, "expected_error": None}], "x-unit": None})

vectors = {
    "$id": BASE + "vectors.schema.json",
    "$schema": DRAFT,
    "title": "Test vectors",
    "description": "Language-neutral export of the test cases with their tier labels, for ports to other languages (docs/PORTING.md). Stored in tests/vectors/.",
    **obj(
        {
            "schema_version": SV,
            "bc_calc_version": p("string", "bc-calc version that exported the vectors.", None, ["0.1.0"]),
            "cases": p("array", "The cases.", None, [[]], items=vector_case),
        },
        ["schema_version", "bc_calc_version", "cases"],
    ),
}

source = obj(
    {
        "tier": p("string", "S1: file in an upstream repo at a pinned commit. S2: independent implementation's source, read for understanding. S3: wiki page revision. S4: in-game observation in tests/golden/.", None, ["S2"], enum=["S1", "S2", "S3", "S4"]),
        "name": p("string", "Short source name.", None, ["Battle Cats Ultimate (BCU_java_util_common)"]),
        "url": p("string", "Repository or page URL.", None, ["https://github.com/battlecatsultimate/BCU_java_util_common"]),
        "commit": p(["string", "null"], "Pinned commit, or null for a wiki revision URL that pins itself.", None, ["8920447e73bea56289a2da5a2a9294e24ff08c67"]),
        "path": p("string", "File path in the repository.", None, ["util/unit/UnitLevel.java"]),
        "lines": p(["string", "null"], "Line range at that commit.", None, ["66-80"]),
        "licence": p("string", "Licence of the source, or unverified.", None, ["unverified", "MIT"]),
        "note": p(["string", "null"], "What the source says, in bc-calc's own words.", None, [None]),
    },
    ["tier", "name", "url", "commit", "path", "lines", "licence", "note"],
)
source.update({"description": "One source for a formula.", "examples": [{"tier": "S2", "name": "BCU", "url": "https://github.com/battlecatsultimate/BCU_java_util_common", "commit": "8920447e73bea56289a2da5a2a9294e24ff08c67", "path": "util/unit/UnitLevel.java", "lines": "66-80", "licence": "unverified", "note": None}], "x-unit": None})

finput = obj(
    {
        "name": p("string", "Input name as used in the equation.", None, ["level"]),
        "unit": p(["string", "null"], "Unit, or null.", None, ["level", None]),
        "description": p("string", "Plain description.", None, ["Base level plus plus level."]),
    },
    ["name", "unit", "description"],
)
finput.update({"description": "One input of a formula.", "examples": [{"name": "level", "unit": "level", "description": "Base plus plus level."}], "x-unit": None})

formula = obj(
    {
        "id": p("string", "Stable formula id.", None, ["level_multiplier"], pattern="^[a-z][a-z0-9_]*$"),
        "title": p("string", "Short title.", None, ["Level multiplier"]),
        "statement": p("string", "Plain-language statement.", None, ["Each level adds the unit's growth percentage for that block of 10 levels."]),
        "equation": p("string", "The equation in plain text.", None, ["m(L) = 1 - g[0]/100 + sum of g[block]/100 for each level from 1 to L"]),
        "inputs": p("array", "Inputs with units.", None, [[]], items=finput),
        "output_unit": p(["string", "null"], "Unit of the output.", None, ["multiplier"]),
        "rounding": p("string", "Rounding or truncation rule applied, or 'none'.", None, ["none", "round half up, then truncate toward zero"]),
        "status": p("string", "Verification status (CLAUDE.md A3).", None, ["cross-checked"], enum=STATUS),
        "independence_unproven": p("boolean", "True when status is cross-checked but the agreeing sources (Battle Cats Ultimate and the Battle Cats Wiki) are not shown to be independent (D40). Shown as cross-checked*. Always false for other statuses.", None, [True]),
        "basis": p("string", "Basis of the formula's output.", None, ["derived"], enum=BASIS),
        "sources": p("array", "Sources, S1 to S4.", None, [[]], items=source),
        "limits": p("array", "Known limits, each a short sentence.", None, [["Raises UnsupportedMechanic when the two readings disagree."]], items={"type": "string"}),
        "open_questions": p("array", "Related ids in docs/OPEN_QUESTIONS.md.", None, [["Q8"]], items={"type": "string", "pattern": "^Q[0-9]+$"}),
        "wiki_check": p(["string", "null"], "What a read of the Miraheze wiki could confirm, upgrade or contradict; null if nothing.", None, ["The Level-up page could confirm the growth rule."]),
    },
    ["id", "title", "statement", "equation", "inputs", "output_unit", "rounding", "status", "independence_unproven", "basis", "sources", "limits", "open_questions", "wiki_check"],
)
formula.update({"description": "One formula.", "examples": [{"id": "frame_rate"}], "x-unit": None})

registry = {
    "$id": BASE + "formula_registry.schema.json",
    "$schema": DRAFT,
    "title": "Formula registry",
    "description": "Every formula bc-calc implements, with its sources and verification status. The single source of truth for docs/FORMULAS.md and the status table. Stored at src/bc_calc/formulas.json.",
    **obj(
        {
            "schema_version": SV,
            "formulas": p("array", "The formulas.", None, [[]], items=formula),
        },
        ["schema_version", "formulas"],
    ),
}

count = lambda d, e: p("integer", d, None, [e], minimum=0)  # noqa: E731
scan_counts = obj(
    {
        "forms": count("Forms with stats in the release.", 2062),
        "stat_calculations": count("Health and per-hit attack calculations made: every form, every level from 1 to max_level plus max_plus_level, treasures 0 and 300.", 896150),
        "stat_readings_disagree": count("Of those, how many raised ReadingsDisagree (the sourced readings give different whole numbers).", 7924),
        "forms_with_a_disagreement": count("Forms with at least one such calculation.", 556),
        "burst_answered": count("Forms whose burst damage bc-calc gives at max_level against a hypothetical enemy with the form's target traits.", 1201),
        "burst_needs_ability_hits": count("Forms that raise because they have critical and bc-dataset does not publish per-hit ability flags (Q21).", 111),
        "burst_unmodeled_ability": count("Forms that raise because they have an ability bc-calc does not model (docs/LIMITATIONS.md).", 750),
        "burst_readings_disagree": count("Forms whose burst raises ReadingsDisagree.", 0),
    },
    ["forms", "stat_calculations", "stat_readings_disagree", "forms_with_a_disagreement", "burst_answered", "burst_needs_ability_hits", "burst_unmodeled_ability", "burst_readings_disagree"],
)
scan_counts.update({"description": "Counts from the scan.", "examples": [{}], "x-unit": None})
scan_source = dict(input_source)
scan_source["properties"] = {k: v for k, v in input_source["properties"].items() if k not in ("column_status", "column_independence_unproven", "data_credit")}
scan_source["required"] = [k for k in input_source["required"] if k != "column_status"]
readings_scan = {
    "$id": BASE + "readings_scan.schema.json",
    "$schema": DRAFT,
    "title": "Readings scan summary",
    "description": "Written by tools/readings_scan.py from one bc-dataset release: how often bc-calc answers and why it refuses. Stored in docs/scans/.",
    **obj(
        {
            "schema_version": SV,
            "bc_calc_version": p("string", "bc-calc version that ran the scan.", None, ["0.1.0"]),
            "release_zip": p("string", "File name of the bc-dataset release zip scanned. Added in 1.1.0.", None, ["bc-dataset-en-15.6.1.zip"]),
            "release_zip_sha256": p(["string", "null"], "SHA-256 of that zip, so a reader can check they scan the same file; null when a folder was scanned. Added in 1.1.0.", None, ["b94acba26486a9bf2dc7b292a4416307f88acc0169a24c4cf83098157068d29a"], pattern="^[0-9a-f]{64}$"),
            "scanned_utc": p("string", "When the scan ran, ISO 8601 UTC.", "utc", ["2026-10-23T13:40:00Z"]),
            "treasures": p("array", "Attack and health treasure values scanned.", "treasure", [[0, 300]], items={"type": "integer"}),
            "input_source": scan_source,
            "counts": scan_counts,
        },
        ["schema_version", "bc_calc_version", "release_zip", "release_zip_sha256", "scanned_utc", "treasures", "input_source", "counts"],
    ),
}

SCHEMAS = [("query", query), ("readings_scan", readings_scan), ("result", result), ("golden_case", golden),
           ("reference_case", reference), ("wiki_case", wiki_case), ("regression_case", regression),
           ("vectors", vectors), ("formula_registry", registry)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="fail if a schema is out of date")
    args = parser.parse_args(argv)
    stale = []
    for name, schema in SCHEMAS:
        path = ROOT / "schemas" / f"{name}.schema.json"
        text = json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == text:
            continue
        if args.check:
            stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.write_text(text, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT).as_posix()}")
    if stale:
        print("gen_schemas: out of date: " + ", ".join(stale)
              + ". What to do: run python tools/gen_schemas.py and commit.", file=sys.stderr)
        return 1
    print("gen_schemas: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
