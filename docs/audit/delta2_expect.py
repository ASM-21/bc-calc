"""Delta audit 2 (docs/AUDIT.md, "Delta audit 2"): independent expected values for seeded
bc-calc outputs on the live data. Not part of bc-calc and not run by make verify.

Does not import bc_calc. Reads the bc-dataset live dev-only zips' CSVs (extracted)
and applies the formulas as read in Battle Cats Ultimate (BCU_java_util_common at
8920447e) and battlecatsinfo (4baf8c1b, consistency only):

- level multiplier: BCU UnitLevel.getMult (float32), battlecatsinfo getLevelMulti
  (float64, start 0.8), exact (Fraction).
- stat: trunc(round_half_up(base * mult) * (1 + t * 0.005)) (BCU Entity.java 1511,
  AtkModelEntity.java 75; battlecatsinfo unit.mjs 1377-1379, getatks).
- trait factors: BCU EUnit.getOrbGood (1.5f * (1 + 0.2f/3 * fruit)), getOrbMassive
  (3 + 1f/3 * fruit), Treasure.getMASSIVESATK (5 + 1f/3 * fruit); each applied as
  (int)(ans * factor) in EEnemy.getDamage 86-157.
- attack interval: DefaultData.getItv = longPre + max(2 * tba_stat - 1, anim - longPre)
  (bc-dataset stores 2 * tba_stat as time_between_attacks_frames).
- enemy hp: (int)(hp * mag) (Entity.java 1491) and battlecatsinfo's round then trunc.
- DPS: burst * 30 / interval.

Usage: python3 -I docs/audit/delta2_expect.py EXTRACTED DIST SEED OUT.json
EXTRACTED holds each dev-only zip extracted into a folder named like en-15.6.1; DIST is the
folder of the zips (docs/inputs/bc-dataset/PROVENANCE.json, release_assets_dev_only). Then
run docs/audit/delta2_compare.py on OUT.json. Seed used: 20261125.
"""
import csv
import json
import random
import struct
import sys
from fractions import Fraction
from math import floor

ROOT, DIST, SEED, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]


def f32(x):
    return struct.unpack("f", struct.pack("f", float(x)))[0]


def table(region, name):
    with open(f"{ROOT}/{region}/csv/{name}.csv", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load(region):
    units = {int(r["unit_id"]): r for r in table(region, "units")}
    stats = {(int(r["unit_id"]), int(r["form"])): r for r in table(region, "unit_form_stats")}
    abil = {}
    for r in table(region, "unit_form_abilities"):
        abil.setdefault((int(r["unit_id"]), int(r["form"])), []).append(r)
    enemies = {int(r["enemy_id"]): r for r in table(region, "enemy_stats")}
    etraits = {int(r["enemy_id"]): r for r in table(region, "enemies")}
    return units, stats, abil, enemies, etraits


GROWTH = [f"growth_pct_lv{10 * i + 1:03d}_{10 * i + 10:03d}" for i in range(20)]
TR10 = ["red", "floating", "black", "metal", "traitless", "angel", "alien", "zombie",
        "relic", "aku"]
FRUIT = {"red", "floating", "black", "metal", "angel", "alien", "zombie"}
MODELED = {"strong_against", "massive_damage", "insane_damage", "resistant",
           "insanely_tough", "critical"}
IGNORED = {"knockback", "freeze", "slow", "wave_immune", "knockback_immune", "freeze_immune",
           "slow_immune", "weaken_immune", "warp_immune", "curse_immune", "toxic_immune",
           "surge_immune", "explosion_immune", "boss_wave_immune", "wave_block",
           "extra_money", "survive"}


def mult_bcu(g, lv):
    dec = lv
    d = f32(1 - f32(f32(g[0]) * f32(0.01)))
    for mul in g:
        if dec >= 10:
            d = f32(d + f32(f32(mul) * f32(0.1)))
            dec -= 10
        else:
            d = f32(d + f32(f32(mul * dec) * f32(0.01)))
            break
    return d


def mult_bci(g, lv):
    multi, n = 0.8, 0
    for c in g:
        if lv <= n:
            break
        multi += min(lv - n, 10) * (c / 100)
        n += 10
    return multi


def mult_exact(g, lv):
    d, dec = 1 - Fraction(g[0], 100), lv
    for mul in g:
        if dec >= 10:
            d += Fraction(mul, 10)
            dec -= 10
        else:
            d += Fraction(mul * dec, 100)
            break
    return d


def stat_readings(base, g, lv, t):
    m32 = mult_bcu(g, lv)
    r32 = floor(f32(f32(base) * m32) + 0.5)  # Java Math.round(float): ties up, exact
    t32 = f32(1 + f32(f32(t) * f32(0.005)))
    bcu = int(f32(f32(r32) * t32))
    m64 = mult_bci(g, lv)
    r64 = floor((base * m64 + 2.220446049250313e-16) + 0.5)
    bci = int(r64 * (1 + 0.005 * t))
    me = mult_exact(g, lv)
    re = floor(base * me + Fraction(1, 2))
    ex = floor(re * (1 + Fraction(t, 200)))
    return {"exact": ex, "bcu32": bcu, "bci64": bci}


def one(readings):
    vals = set(readings.values())
    return vals.pop() if len(vals) == 1 else "refuse:ReadingsDisagree"


def hits_of(s):
    hits = [(int(s["attack_1_damage"]), int(s["foreswing_frames"]))]
    for k in ("2", "3"):
        if int(s[f"attack_{k}_damage"]) > 0:
            hits.append((int(s[f"attack_{k}_damage"]), int(s[f"attack_{k}_foreswing_frames"])))
    return hits


def targets(s):
    return [t for t in TR10 if s[f"targets_{t}"] == "true"]


rng = random.Random(SEED)  # noqa: S311 (a seeded sample, not security)
data = {r: load(r) for r in ("en-15.6.1", "jp-15.7.2")}
cases = []


def zip_of(region):
    return f"{DIST}/{region}/bc-dataset-{region}.zip"


# A. Stats at levels with plus levels and treasures: 10 seeded + 3 units added after 14.7.0.
def stat_case(region, uid, form):
    units, stats, *_ = data[region]
    u, s = units[uid], stats[(uid, form)]
    g = [int(u[c]) for c in GROWTH]
    ml, mp = int(u["max_level"]), int(u["max_plus_level"])
    base = rng.randint(1, ml)
    plus = rng.randint(0, mp) if mp else 0
    t = rng.choice([0, 100, 150, 237, 300, rng.randint(0, 300)])
    hits = hits_of(s)
    which = rng.choice(["hp"] + [f"attack{i}" for i in range(len(hits))])
    bval = int(s["hp"]) if which == "hp" else hits[int(which[6:])][0]
    rd = stat_readings(bval, g, base + plus, t)
    return {"kind": "stat", "region": region, "unit": uid, "form": form, "base": base,
            "plus": plus, "treasure": t, "stat": which, "base_value": bval,
            "growth": g, "readings": rd, "expected": one(rd),
            "args": ["stats", "--dataset", zip_of(region), "--unit", str(uid), "--form",
                     str(form), "--level", str(base), "--plus", str(plus),
                     "--attack-treasure", str(t), "--health-treasure", str(t), "--json"]}


for _ in range(10):
    region = rng.choice(list(data))
    uid, form = rng.choice(sorted(data[region][1]))
    cases.append(stat_case(region, uid, form))
for region, lo in (("en-15.6.1", 830), ("en-15.6.1", 830), ("jp-15.7.2", 830)):
    pool = sorted(k for k in data[region][1] if k[0] >= lo)
    uid, form = rng.choice(pool)
    cases.append(stat_case(region, uid, form))
    cases[-1]["note"] = "unit added after 14.7.0 (unit_id >= 830)"


# B. Burst damage with treasures and a trait ability, single-hit, against its own traits.
def damage_pool(region, ability):
    units, stats, abil, *_ = data[region]
    out = []
    for k, s in sorted(stats.items()):
        names = {a["ability"] for a in abil.get(k, [])}
        if ability not in names or names - MODELED - IGNORED or "critical" in names:
            continue
        if len(hits_of(s)) != 1 or not targets(s):
            continue
        if len({"strong_against", "massive_damage", "insane_damage"} & names) != 1:
            continue
        out.append(k)
    return out


for ability in ("strong_against", "massive_damage", "insane_damage", "strong_against"):
    region = rng.choice(list(data))
    pool = damage_pool(region, ability)
    uid, form = rng.choice(pool)
    units, stats, *_ = data[region]
    u, s = units[uid], stats[(uid, form)]
    g = [int(u[c]) for c in GROWTH]
    ml, mp = int(u["max_level"]), int(u["max_plus_level"])
    base, plus = rng.randint(1, ml), (rng.randint(0, mp) if mp else 0)
    t = rng.choice([0, 300, rng.randint(0, 300)])
    tr = targets(s)
    ftr = [x for x in tr if x in FRUIT]
    fruit = rng.choice([0, 300, rng.randint(0, 300)]) if ftr else 0
    atk = stat_readings(hits_of(s)[0][0], g, base + plus, t)
    fe = Fraction(fruit, 100)
    f32fruit = f32(f32(fruit) * f32(0.01))
    if ability == "strong_against":
        fac_e = Fraction(3, 2) * (1 + Fraction(2, 30) * fe)
        fac_32 = f32(1.5 * f32(1 + f32(f32(f32(0.2) / 3) * f32fruit)))
    elif ability == "massive_damage":
        fac_e = 3 + Fraction(1, 3) * fe
        fac_32 = f32(3 + f32(f32(f32(1) / 3) * f32fruit))
    else:
        fac_e = 5 + Fraction(1, 3) * fe
        fac_32 = f32(5 + f32(f32(f32(1) / 3) * f32fruit))
    a = one(atk)
    if isinstance(a, int):
        rd = {"exact": floor(a * fac_e), "bcu32": int(f32(f32(a) * fac_32))}
        exp = one(rd)
    else:
        rd, exp = {}, a
    args = ["burst", "--dataset", zip_of(region), "--unit", str(uid), "--form", str(form),
            "--level", str(base), "--plus", str(plus), "--attack-treasure", str(t),
            "--health-treasure", str(t), "--enemy-traits", ",".join(tr), "--json"]
    if ftr:
        args[-1:-1] = ["--fruit", f"{ftr[0]}={fruit}"]
    cases.append({"kind": "burst", "region": region, "unit": uid, "form": form, "base": base,
                  "plus": plus, "treasure": t, "ability": ability, "traits": tr,
                  "fruit": {ftr[0]: fruit} if ftr else {}, "attack_readings": atk,
                  "factor_exact": str(fac_e), "readings": rd, "expected": exp, "args": args})


# C. DPS with a supplied interval, against a traitless hypothetical enemy.
for _ in range(2):
    region = rng.choice(list(data))
    units, stats, abil, *_ = data[region]
    pool = [k for k in sorted(stats) if not ({a["ability"] for a in abil.get(k, [])} - IGNORED)]
    uid, form = rng.choice(pool)
    u, s = units[uid], stats[(uid, form)]
    g = [int(u[c]) for c in GROWTH]
    ml, mp = int(u["max_level"]), int(u["max_plus_level"])
    base, plus = rng.randint(1, ml), (rng.randint(0, mp) if mp else 0)
    interval = rng.randint(20, 300)
    total, parts = 0, []
    for atk_base, _fs in hits_of(s):
        rd = stat_readings(atk_base, g, base + plus, 300)
        parts.append(rd)
        v = one(rd)
        total = v if isinstance(v, str) else (total if isinstance(total, str) else total + v)
    exp = total if isinstance(total, str) else str(Fraction(total * 30, interval))
    cases.append({"kind": "dps", "region": region, "unit": uid, "form": form, "base": base,
                  "plus": plus, "interval": interval, "hit_readings": parts,
                  "expected": exp,
                  "args": ["dps", "--dataset", zip_of(region), "--unit", str(uid), "--form",
                           str(form), "--level", str(base), "--plus", str(plus),
                           "--enemy-traits", "traitless", "--interval", str(interval),
                           "--json"]})

# D. Attack cycle: 3 of the 13 wiki cases (page values from the captures), plus 2 forms
# with an animation length drawn at random (rule only).
PAGE = {"W0022": (25, 0, (121,), 30, 479, 600), "W0023": (25, 2, (5, 10, 20), 73, 0, 93),
        "W0024": (2, 0, (8,), 8, 19, 27), "W0025": (49, 0, (15,), 10, 15, 30),
        "W0026": (197, 0, (66,), 38, 39, 105), "W0027": (280, 0, (52,), 74, 0, 126),
        "W0028": (287, 0, (30,), 41, 75, 105), "W0029": (294, 0, (23,), 28, 71, 94),
        "W0030": (294, 1, (25,), 11, 69, 94), "W0031": (340, 0, (41,), 40, 39, 81),
        "W0032": (419, 0, (52, 57), 18, 97, 154), "W0033": (678, 0, (40,), 51, 133, 173),
        "W0034": (798, 0, (32,), 22, 99, 131)}
for cid in rng.sample(sorted(PAGE), 3):
    uid, form, hits, back, cd, cycle = PAGE[cid]
    s = data["en-15.6.1"][1][(uid, form)]
    fs = [h[1] for h in hits_of(s)]
    tba = int(s["time_between_attacks_frames"])
    anim = hits[-1] + back
    mine = fs[-1] + max(tba - 1, anim - fs[-1])
    cases.append({"kind": "attack_interval", "case": cid, "region": "en-15.6.1", "unit": uid,
                  "form": form, "zip_foreswings": fs, "zip_tba": tba, "page_hits": hits,
                  "page_cd": cd, "animation": anim, "page_cycle": cycle, "expected": mine,
                  "args": ["dps", "--dataset", zip_of("en-15.6.1"), "--unit", str(uid),
                           "--form", str(form), "--level", "1", "--enemy-traits",
                           "traitless", "--animation-frames", str(anim), "--json"]})
for _ in range(2):
    region = "jp-15.7.2"
    units, stats, abil, *_ = data[region]
    pool = [k for k in sorted(stats) if not ({a["ability"] for a in abil.get(k, [])} - IGNORED)
            and k[0] >= 830]
    uid, form = rng.choice(pool)
    s = stats[(uid, form)]
    fs = [h[1] for h in hits_of(s)]
    tba = int(s["time_between_attacks_frames"])
    anim = fs[-1] + rng.randint(0, 120)
    mine = fs[-1] + max(tba - 1, anim - fs[-1])
    cases.append({"kind": "attack_interval", "case": "random", "region": region, "unit": uid,
                  "form": form, "zip_foreswings": fs, "zip_tba": tba, "animation": anim,
                  "expected": mine, "note": "unit added after 14.7.0",
                  "args": ["dps", "--dataset", zip_of(region), "--unit", str(uid), "--form",
                           str(form), "--level", "1", "--enemy-traits", "traitless",
                           "--animation-frames", str(anim), "--json"]})

# E. Enemy health and attack with stage magnification (plain enemy stated).
for _ in range(2):
    region = rng.choice(list(data))
    enemies = data[region][3]
    eid = rng.choice(sorted(k for k, r in enemies.items() if int(r["hp"]) > 0))
    r = enemies[eid]
    mag = rng.choice([100, 150, 200, 300, 400, 700, 1000, 1500, rng.randint(1, 3000)])
    hp = int(r["hp"])
    # EStage.java 34 and 116: multi = multiple * (stars * 0.01f) * 0.01f, in float
    multi = f32(f32(f32(mag) * f32(f32(100) * f32(0.01))) * f32(0.01))
    rd = {"bcu32": int(f32(f32(hp) * multi)),
          "exact": floor(hp * Fraction(mag, 100)),
          "bci64": int(floor(hp * (mag / 100) + 2.220446049250313e-16 + 0.5))}
    alien = data[region][4][eid]["trait_alien"] == "true"
    cases.append({"kind": "enemy_hp", "region": region, "enemy": eid, "base_hp": hp,
                  "hp_pct": mag, "readings": rd, "alien": alien,
                  "expected": "refuse:alien (docs/LIMITATIONS.md, Q5)" if alien else one(rd)})

with open(OUT, "w", encoding="utf-8") as out:
    json.dump({"seed": SEED, "cases": cases}, out, indent=1)
print(len(cases), "cases")
for c in cases:
    print(c["kind"], c.get("region"), c.get("unit", c.get("enemy")), c.get("form"),
          c.get("expected"))
