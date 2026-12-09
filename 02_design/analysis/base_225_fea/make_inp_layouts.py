"""Four-standoff layouts A, B, C on the no-rib deck, coarse mesh (matches the full mesh within 0.01 mm)."""
import re
src = open("make_inp.py").read()
T = src.split("T = r'''")[1].split("'''")[0]
L = {"A": [(60, 60), (-60, 60), (60, -60), (-60, -60)],
     "B": [(65, 75), (-65, 75), (65, -75), (-65, -75)],
     "C": [(45, 58), (-45, 58), (45, -58), (-45, -58)]}
for k, pts in L.items():
    t = T.replace("*DIM,STDX,ARRAY,3\n*DIM,STDY,ARRAY,3\nSTDX(1)=48.8,-48.8,0\nSTDY(1)=69.6,69.6,-85\n*DO,I,1,3",
                  "*DIM,STDX,ARRAY,4\n*DIM,STDY,ARRAY,4\nSTDX(1)=%s\nSTDY(1)=%s\n*DO,I,1,4" %
                  (",".join(str(p[0]) for p in pts), ",".join(str(p[1]) for p in pts)))
    t = t.replace("BF3=0\n*IF", "BF3=0\nBF4=0\n*IF").replace("*GET,BF3,ELEM,E1+2,ETAB,AX\n", "*GET,BF3,ELEM,E1+2,ETAB,AX\n*GET,BF4,ELEM,E1+3,ETAB,AX\n")
    t = t.replace("*VWRITE,BF1,BF2,BF3\n(3E14.5)", "*VWRITE,BF1,BF2,BF3,BF4\n(4E14.5)")
    assert t.count("ARRAY,4") >= 4 and "BF4" in t
    tag = "r0s4%s_m1.5" % k
    open("case_%s.inp" % tag, "w").write(t % dict(stand=1, tag=tag, mesh="mesh_noribs_1.5"))
    print("wrote", tag)
