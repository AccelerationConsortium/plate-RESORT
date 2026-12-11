"""Check steps.json against the BOM (assembly-instructions skill, check 7) and list what the steps
use that the BOM does not have. Usage: python check_steps.py"""
import csv, json, collections, os
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, "steps.json"), encoding="utf-8"))
bom = collections.Counter()
for r in csv.DictReader(open(os.path.join(here, "..", "bom_proposal.csv"), encoding="utf-8")):
    pn, st = r["suggested_pn"], r["status"]
    if not pn or " " in pn or pn.startswith("PST-A") or st.startswith(("drop", "void", "move", "later")):
        continue
    try: bom[pn] += int(r["qty"])
    except ValueError: pass
used, extra = collections.Counter(), collections.Counter()
for s in d["wires"] + d["steps"]:
    n = s.get("times", 1)
    for pn, q in s.get("parts", {}).items(): used[pn] += q * n
    for pn, q in s.get("shared", {}).items(): used[pn] += q
    for x, q in s.get("extra", {}).items(): extra[x] += q * n
bad = 0
for pn in sorted(set(bom) | set(used)):
    if bom[pn] != used[pn]:
        bad += 1; print("DIFF %s: BOM %d, steps %d" % (pn, bom[pn], used[pn]))
print("BOM lines %d, differences %d" % (len(bom), bad))
print("Used in the steps but not on the BOM:")
for x, q in sorted(extra.items()): print("  %s x%d  %s" % (x, q, d.get("extra", {}).get(x, "")))
