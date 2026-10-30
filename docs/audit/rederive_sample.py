"""Stage 3 audit: re-derive 20 seeded random bc-calc outputs from raw BCData.

Independent of bc_calc: reads the raw BCData CSVs (GitHub copy, ce139aa, 14.7.0en)
by the column indices in BCU DataUnit/DataEnemy/PackData, and recomputes each value
under exact arithmetic and under Java float semantics (BCU), then compares with the
regression case's recorded value.
Usage (from outside the repo, with BCData fetched to a scratch folder):
    python3 -I docs/audit/rederive_sample.py REPO BCDATA/14.7.0en/DataLocal 20261030

Not part of bc-calc and not run by make verify; kept so the audit can be repeated.
"""
import json
import math
import random
import struct
import sys
from fractions import Fraction
from pathlib import Path

repo, raw, seed = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])


def f(x):
    return struct.unpack("f", struct.pack("f", float(x)))[0]


def ints(line):
    line = line.split("//")[0]
    return [int(v) if v.strip().lstrip("-").isdigit() else 0 for v in line.strip().split(",")]


def unit_rows(uid):
    lines = (raw / f"unit{uid + 1:03d}.csv").read_text(encoding="utf-8").splitlines()
    return [ints(x) + [0] * 120 for x in lines if x.split("//")[0].strip()]


unitlevel = [ints(x) for x in (raw / "unitlevel.csv").read_text().splitlines() if x.strip()]
unitbuy = [ints(x) for x in (raw / "unitbuy.csv").read_text().splitlines() if x.strip()]
t_unit = [ints(x) + [0] * 120
          for x in (raw / "t_unit.csv").read_text(encoding="utf-8").splitlines()]


def mult_exact(g, lv):
    m = 1 - Fraction(g[0], 100)
    rem = lv
    for x in g:
        if rem >= 10:
            m += Fraction(x, 10)
            rem -= 10
        else:
            m += Fraction(x * rem, 100)
            break
    return m


def mult_java(g, lv):  # UnitLevel.getMult, float
    d = f(1 - f(g[0] * f(0.01)))
    rem = lv
    for x in g:
        if rem >= 10:
            d = f(d + f(x * f(0.1)))
            rem -= 10
        else:
            d = f(d + f(x * rem * f(0.01)))
            break
    return d


def jround(x):  # Java Math.round(float), exact on the float value
    return math.floor(Fraction(x) + Fraction(1, 2))


def stat(base, g, lv, t):
    m = mult_exact(g, lv)
    exact = math.trunc(jround(base * m) * (1 + Fraction(t, 200)))
    java = math.trunc(f(jround(f(base * mult_java(g, lv))) * f(1 + f(t * f(0.005)))))
    return exact, java


cases = sorted((repo / "tests/regression").glob("*.json"))
picked = random.Random(seed).sample(cases, 20)  # noqa: S311 (seeded sample, not crypto)
rows = []
mismatch = 0
for p in sorted(picked):
    d = json.loads(p.read_text())
    q = d["query"]
    qty = q["quantity"]
    rec = d["recorded_value"]
    err = d["recorded_error"]
    note = ""
    if qty in ("cat_hp", "cat_attack", "burst"):
        c = q["cat"]
        uid, form = c["unit_id"], c["form"]
        r = unit_rows(uid)[form]
        g = unitlevel[uid]
        buy = unitbuy[uid]
        checks = {
            "hp": (c["hp"], r[0]),
            "atk0": (c["hits"][0]["attack"], r[3]),
            "pre0": (c["hits"][0]["foreswing_frames"], r[13]),
            "tba_frames": (c["time_between_attacks_frames"], r[4] * 2),
            "growth": (c["growth_pct"], g),
            "max_level": (c["max_level"], buy[50]),
            "max_plus": (c["max_plus_level"], buy[51]),
            "hits": (len(c["hits"]), 1 if r[59] == 0 else 2 if r[60] == 0 else 3),
        }
        traits = {"red": 10, "floating": 16, "black": 17, "metal": 18, "traitless": 19,
                  "angel": 20, "alien": 21, "zombie": 22}
        raw_traits = sorted(k for k, i in traits.items() if r[i] == 1)
        if len(r) > 78 and r[78] == 1:
            raw_traits.append("relic")
        if len(r) > 96 and r[96] == 1:
            raw_traits.append("aku")
        checks["traits"] = (sorted(c["target_traits"]), sorted(raw_traits))
        bad = [k for k, (a, b) in checks.items() if a != b]
        if bad:
            note += f"INPUT MISMATCH {bad}; "
        lv = q["levels"]["base"] + q["levels"]["plus"]
        tr = q["treasures"]
        if qty == "cat_hp":
            exact, java = stat(r[0], g, lv, tr["health"])
            mine = exact if exact == java else None
            tf = 1 + Fraction(tr["health"], 200)
            formula = f"trunc(round({r[0]} x {mult_exact(g, lv)}) x {tf})"
        elif qty == "cat_attack":
            hi = q.get("hit_index", 0)
            base = [r[3], r[59], r[60]][hi]
            exact, java = stat(base, g, lv, tr["attack"])
            mine = exact if exact == java else None
            tf = 1 + Fraction(tr["attack"], 200)
            formula = f"hit {hi}: trunc(round({base} x {mult_exact(g, lv)}) x {tf})"
        else:  # burst against a hypothetical enemy with the form's target traits
            total = 0
            parts = []
            names = {a["name"] for a in c["abilities"]}
            unsupported = names - {"strong_against", "massive_damage", "insane_damage"}
            for base in [r[3], r[59], r[60]][: checks["hits"][1]]:
                a_ex, a_j = stat(base, g, lv, tr["attack"])
                if a_ex != a_j:
                    note += "readings disagree on a hit; "
                v = a_ex
                if "strong_against" in names and c["target_traits"]:
                    v = math.trunc(v * Fraction(3, 2))  # fruit 0
                total += v
                parts.append(v)
            mine = None if unsupported else total
            formula = f"sum{parts}; raw ability check: strong(23)={r[23]}"
            if unsupported:
                formula += f"; unsupported {sorted(unsupported)}"
            raw_strong = r[23] == 1
            if raw_strong != ("strong_against" in names):
                note += "strong_against flag differs from raw; "
        label = f"unit {uid} form {form} L{lv} {qty}"
    elif qty == "enemy_hp":
        e = q["enemy"]
        r = t_unit[e["enemy_id"] + 2]
        if e["hp"] != r[0] or e["hits"][0]["attack"] != r[3]:
            note += "INPUT MISMATCH; "
        pct = q["magnification"]["hp_pct"]
        formula = f"trunc({r[0]} x {pct}%)"
        mine = math.trunc(r[0] * Fraction(pct, 100))
        if e.get("abilities") is None or e.get("star") is None:
            formula += "; star/abilities unknown -> refuse expected"
            mine = None
        label = f"enemy {e['enemy_id']} {e.get('name')} enemy_hp"
    ok = (mine == rec) and (mine is not None or err is not None)
    mismatch += not ok
    rows.append((d["case_id"], label, formula, mine, rec, err, "match" if ok else "MISMATCH", note))

print(f"seed {seed}; picked {len(picked)} of {len(cases)} regression cases")
for row in rows:
    print(" | ".join(str(x) for x in row))
print("mismatches:", mismatch)
