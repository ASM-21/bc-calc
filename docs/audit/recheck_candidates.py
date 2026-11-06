"""Recheck tests/golden/CANDIDATES.md rows against a bc-dataset release zip (delta audit).

Not part of bc-calc and not run by make verify. Run from a bc-calc clone:
    uv run --frozen python docs/audit/recheck_candidates.py tests/golden/CANDIDATES.md ZIP
Prints, per row: name match, level within caps, and whether bc-calc answers or refuses,
compared with the row's "Why this one" text (refuses vs not).
"""
import re
import sys
from pathlib import Path

from bc_calc.dataset import Dataset
from bc_calc.errors import BcCalcError, ReadingsDisagree
from bc_calc.query import evaluate

md, zp = sys.argv[1], sys.argv[2]
ds = Dataset.open(zp)
names = {}
if "names" in ds.tables:
    for r in ds.tables["names"].rows:
        names[(r.get("kind"), r.get("id"), r.get("form"))] = r.get("name")
bad = 0
for line in Path(md).read_text(encoding="utf-8").splitlines():
    if not line.startswith("| C"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    cid, uf, name, lvl, tre, stat, why = cells[:7]
    uid, form = [int(x) for x in re.findall(r"\d+", uf)[:2]]
    base, plus = [int(x) for x in lvl.split("+")]
    t = int(re.findall(r"\d+", tre)[0])
    cat = ds.cat(uid, form)
    caps_ok = base <= cat["max_level"] and plus <= cat["max_plus_level"]
    qty = "cat_hp" if stat.lower().startswith("health") else "cat_attack"
    q = {"schema_version": "1.1.0", "quantity": qty, "cat": cat,
         "levels": {"base": base, "plus": plus}, "treasures": {"attack": t, "health": t}}
    if qty == "cat_attack":
        m = re.search(r"hit (\d)", stat)
        q["hit_index"] = 0 if "first hit" in stat or not m else int(m.group(1)) - 1
    try:
        evaluate(q)
        outcome = "answered"
    except ReadingsDisagree:
        outcome = "refused"
    except BcCalcError as e:
        outcome = "error: " + type(e).__name__
    expect = "refused" if "refuses" in why else "answered"
    dsname = cat.get("name")
    ok = caps_ok and outcome == expect and (dsname in (None, name))
    bad += not ok
    print(cid, uid, form, name, "| ds name:", dsname, "| caps", caps_ok, "|", outcome,
          "expected", expect, "| OK" if ok else "| MISMATCH")
print("mismatches:", bad)
