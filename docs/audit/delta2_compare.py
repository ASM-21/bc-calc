"""Delta audit 2: run bc-calc (CLI --json, or the library for enemy health) on the cases from
docs/audit/delta2_expect.py and compare. Not part of bc-calc and not run by make verify.

Usage, from a bc-calc clone: uv run --frozen python docs/audit/delta2_compare.py OUT.json
PATH/TO/bc-calc DIST
"""
import json
import subprocess
import sys
from fractions import Fraction

from bc_calc.dataset import Dataset
from bc_calc.errors import BcCalcError
from bc_calc.query import evaluate

with open(sys.argv[1], encoding="utf-8") as fh:
    exp = json.load(fh)
BC, DIST = sys.argv[2], sys.argv[3]
rows = []
for c in exp["cases"]:
    if c["kind"] == "enemy_hp":
        z = f"{DIST}/{c['region']}/bc-dataset-{c['region']}.zip"
        ds = Dataset.open(z)
        enemy = ds.enemy(c["enemy"])
        enemy["star"], enemy["abilities"] = 0, []
        q = {"schema_version": "1.1.0", "quantity": "enemy_hp", "enemy": enemy,
             "magnification": {"hp_pct": c["hp_pct"], "attack_pct": 100, "crown_pct": 100},
             "input_source": ds.input_source()}
        try:
            r = evaluate(q)
            got, status = r.value, r.status.value
        except BcCalcError as e:
            got, status = "refuse:" + type(e).__name__, None
        traits = enemy["traits"]
    else:
        p = subprocess.run([BC] + c["args"], capture_output=True, text=True)
        traits = None
        if p.returncode != 0:
            got, status = f"refuse:exit{p.returncode}", None
        else:
            d = json.loads(p.stdout)
            if c["kind"] == "stat":
                want = "cat_hp" if c["stat"] == "hp" else "cat_attack"
                res = [x for x in d if x["quantity"] == want]
                if want == "cat_attack":
                    res = [res[int(c["stat"][6:])]]
                r = res[0]
            else:
                r = d
            got, status = r["value"], r["status"]
            if c["kind"] == "attack_interval":
                got = [s for s in r["steps"] if s["formula_id"] == "attack_interval"][-1]["output"]
    e = c["expected"]
    if isinstance(got, float) and isinstance(e, str) and "/" in e:
        ok = abs(got - float(Fraction(e))) < 1e-9
    elif isinstance(e, str) and e.startswith("refuse"):
        ok = isinstance(got, str) and got.startswith("refuse")
    else:
        ok = got == e
    rows.append((c["kind"], c["region"], c.get("unit", c.get("enemy")), c.get("form"), e, got,
                 status, "match" if ok else "MISMATCH", traits))
for r in rows:
    print(" | ".join(str(x) for x in r))
print("matches", sum(r[7] == "match" for r in rows), "of", len(rows))
