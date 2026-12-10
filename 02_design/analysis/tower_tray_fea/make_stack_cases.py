"""Write the five-tray stack cases (PST-0007 v4, PLA). Linear, no contact; A and B bracket the truth.
A: held only at the 3 holes with a tray screw (holes 1, 5, 10 from the bottom: z 10.5, 110.5, 235.5).
B: as A, plus the 7 other holes' coupling-nut faces stop the spine in y (both ways; really compression only).
Every tray carries 10 N over the plate footprint. Usage: python make_stack_cases.py"""
import os
here = os.path.dirname(os.path.abspath(__file__))
T = open(os.path.join(here, "case_stack.tpl")).read()
for c, supp in (("A", 0), ("B", 1)):
    open(os.path.join(here, "case_stack_%s.inp" % c), "w", newline="\n").write(T.replace("@SUPP@", str(supp)).replace("@CASE@", c))
print("wrote case_stack_A.inp, case_stack_B.inp")
