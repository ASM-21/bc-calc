"""Delta audit re-derivation for bc-calc (changes after 5abfd82; docs/AUDIT.md, delta audit).

Not part of bc-calc and not run by make verify; kept so the delta audit can be repeated.
Expected values are computed here from raw files, without importing bc_calc. The bc-calc
CLI of the clone under test is called only to get its actual outputs.

Usage, from anywhere, with a clean clone of bc-calc, a partial clone of BCData at
ce139aac2d644ecca895e90fc1151f8f1729ae74 (14.7.0en/DataLocal unit*.csv, unitlevel.csv) and a
bc-dataset release zip (en 14.7.0):

    python3 -I docs/audit/delta_rederive.py CLONE BCDATA ZIP SEED

Seeds used: 20261105 (at 06d6b3c, bc-dataset 04eb5bc zip) and 20261106 (at fb48e7f,
bc-dataset b584f08 zip).

What it checks, in this order (the random draws depend on the order):
1. Six regression stat cases: inputs against raw BCData by BCU's column indices (hp 0,
   attack 3, growth from unitlevel.csv), the value by hand in exact arithmetic, and the
   JSON status and independence_unproven against the rule below.
2. Five of the columns bc-calc reads: bc-dataset's own labels in the zip's _columns
   table against bc-calc's input_source; then all of them.
3. Three formulas from `bc-calc formulas --json`, then all of them, against the rule.

The rule (D40, D43): a formula is cross-checked only with two independent source families,
where battlecatsinfo folds into Battle Cats Ultimate (D43) and all wiki pages are one family;
cross-checked is shown as cross-checked* (independence_unproven true) unless an in-game
case (S4) backs it.
"""

import csv
import io
import json
import random
import subprocess
import sys
import zipfile
from fractions import Fraction
from pathlib import Path

CLONE, BCDATA, ZIP = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SEED = int(sys.argv[4])
rng = random.Random(SEED)  # noqa: S311 (a reproducible sample, not cryptography)
DL = BCDATA / "14.7.0en" / "DataLocal"
ORDER = ["unverified", "single-source", "cross-checked", "verified-in-game"]


def cli(*args, stdin=None):
    p = subprocess.run(["uv", "run", "--frozen", "bc-calc", *args], cwd=CLONE, input=stdin,
                       capture_output=True, text=True, check=False)
    return p.returncode, p.stdout


def rows(path):
    return list(csv.reader(path.read_text(encoding="utf-8").splitlines()))


def round_half_up(x: Fraction) -> int:
    return int((x + Fraction(1, 2)).__floor__())


def mult(growth, level):
    m = Fraction(1) - Fraction(growth[0], 100)
    for i in range(1, level + 1):
        m += Fraction(growth[(i - 1) // 10], 100)
    return m


REGISTRY = json.loads((CLONE / "src/bc_calc/formulas.json").read_text())
REG = {f["id"]: f for f in REGISTRY["formulas"]}


def families(f):
    fam = set()
    for s in f["sources"]:
        if s["tier"] == "S1":
            continue
        n = s["name"]
        if "Wiki" in n:
            fam.add("wiki")
        elif "Ultimate" in n or n == "battlecatsinfo":
            fam.add("BCU")
        else:
            fam.add(n)
    return fam


def formula_flag(f):
    if f["status"] != "cross-checked":
        return False
    return not any(s["tier"] == "S4" for s in f["sources"]) and len(families(f)) >= 2


def result_flag(fids):
    weakest = min((REG[f]["status"] for f in fids), key=ORDER.index)
    return weakest == "cross-checked" and any(
        formula_flag(REG[f]) for f in fids if REG[f]["status"] == "cross-checked")


out = []

# 1. Regression stat cases.
cases = sorted((CLONE / "tests/regression").glob("X*.json"))
stat_cases = [c for c in cases
              if json.loads(c.read_text())["query"]["quantity"] in ("cat_hp", "cat_attack")]
unitlevel = rows(DL / "unitlevel.csv")
for c in rng.sample(stat_cases, 6):
    case = json.loads(c.read_text())
    q = case["query"]
    uid, form = q["cat"]["unit_id"], q["cat"]["form"]
    raw = rows(DL / f"unit{uid + 1:03d}.csv")[form]
    growth = [int(x) for x in unitlevel[uid][:20]]
    level = q["levels"]["base"] + q["levels"]["plus"]
    if q["quantity"] == "cat_hp":
        base, t = int(raw[0]), q["treasures"]["health"]
    else:
        base, t = int(raw[3]), q["treasures"]["attack"]
    hand = int(round_half_up(base * mult(growth, level)) * (1 + Fraction(t, 200)))
    code, stdout = cli("explain", "--query", "-", "--json", stdin=json.dumps(q))
    res = json.loads(stdout) if code == 0 else {}
    fids = [s["formula_id"] for s in res.get("steps", [])]
    inputs_ok = (q["cat"]["hp"] == int(raw[0]) and q["cat"]["hits"][0]["attack"] == int(raw[3])
                 and q["cat"]["growth_pct"] == growth)
    flags = res.get("input_source", {}).get("column_independence_unproven") or {}
    out.append({"what": f"{c.stem} {q['quantity']} unit {uid} form {form} level {level}",
                "raw_inputs_match": inputs_ok, "hand": hand, "recorded": case["recorded_value"],
                "bc_calc": res.get("value"), "status": res.get("status"),
                "independence_unproven": res.get("independence_unproven"),
                "flag_by_rule": result_flag(fids) if fids else None,
                "labeled_columns": len(flags), "any_column_unproven": any(flags.values())})

# 2. Column labels: the zip's own _columns table against bc-calc's input_source.
with zipfile.ZipFile(ZIP) as z:
    name = next(n for n in z.namelist() if n.endswith("csv/_columns.csv"))
    zcols = list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8"))))
zmap = {f"{r['table']}.{r['name']}": r for r in zcols}
code = ("import json,sys;from bc_calc.dataset import Dataset,CAT_COLUMNS,ENEMY_COLUMNS;"
        "ds=Dataset.open(sys.argv[1]);"
        "s=ds.input_source(list(dict.fromkeys(CAT_COLUMNS+ENEMY_COLUMNS)));"
        "print(json.dumps({'status':s['column_status'],"
        "'unproven':s['column_independence_unproven']}))")
p = subprocess.run(["uv", "run", "--frozen", "python", "-c", code, str(ZIP)], cwd=CLONE,
                   capture_output=True, text=True, check=True)
got = json.loads(p.stdout)
cols = sorted(got["status"])
for col in rng.sample(cols, 5):
    r = zmap[col]
    out.append({"what": f"column {col}", "zip_verification": r["verification"],
                "zip_independence_unproven": r["independence_unproven"],
                "zip_shown": r["verification_shown"],
                "bc_calc_status": got["status"][col], "bc_calc_unproven": got["unproven"][col]})


def zip_flag(col):
    return (zmap[col]["verification"] == "cross-checked"
            and zmap[col]["independence_unproven"] != "false")


shown = {}
for col in cols:
    shown[zmap[col]["verification_shown"]] = shown.get(zmap[col]["verification_shown"], 0) + 1
out.append({"what": "all columns bc-calc reads", "n": len(cols),
            "flag_mismatches": [c for c in cols if got["unproven"][c] != zip_flag(c)],
            "shown_counts": shown})

# 3. formulas --json.
_, stdout = cli("formulas", "--json")
fj = {f["id"]: f for f in json.loads(stdout)}
for fid in rng.sample(sorted(fj), 3):
    out.append({"what": f"formulas --json {fid}", "status": fj[fid]["status"],
                "label": fj[fid]["status_label"],
                "independence_unproven": fj[fid]["independence_unproven"],
                "flag_by_rule": formula_flag(REG[fid]), "families": sorted(families(REG[fid]))})
labels = {}
for f in fj.values():
    labels[f["status_label"]] = labels.get(f["status_label"], 0) + 1
out.append({"what": "formulas --json, all",
            "flag_mismatches": [f for f in fj
                                if fj[f]["independence_unproven"] != formula_flag(REG[f])],
            "cross_checked_with_one_family": [f for f in fj if fj[f]["status"] == "cross-checked"
                                              and len(families(REG[f])) < 2],
            "labels": labels})

print(json.dumps({"seed": SEED, "outputs": out}, indent=1))
