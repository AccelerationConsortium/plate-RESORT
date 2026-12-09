"""Study: ribs vs standoffs. Writes case_plot_<tag>.inp: the same solve as case_<tag>.inp, then
results scaled to 196.2 N, the mean drop of the shell top (whole-box drop) and PNG contour plots.
Run with: python run_case.py plot_r0s0_m1 ...  Images land in run_plot_<tag>/."""
POST = r'''/POST1
SET,LAST
ALLSEL
FSUM
*GET,RZ,FSUM,,ITEM,FZ
KF=196.2/ABS(RZ)
LCDEF,1,1
LCFACT,1,KF
LCASE,1
ALLSEL
*GET,NMX,NODE,,NUM,MAX
*DEL,UZA,,NOPR
*DEL,MSK,,NOPR
*DIM,UZA,ARRAY,NMX
*DIM,MSK,ARRAY,NMX
*VGET,UZA(1),NODE,1,U,Z
CMSEL,S,SHTOP
*VGET,MSK(1),NODE,1,NSEL
*VMASK,MSK(1)
*VSCFUN,SHMEAN,MEAN,UZA(1)
CMSEL,S,SEAT
*VGET,MSK(1),NODE,1,NSEL
*VMASK,MSK(1)
*VSCFUN,SEATMEAN,MEAN,UZA(1)
ALLSEL
*CFOPEN,split_%(tag)s,txt
*VWRITE,SEATMEAN,SHMEAN,KF
(3E14.5)
*CFCLOS
! probes: rib bottom on the back rib (x=0, y=-r, z=37), deck top above it (z=58), deck top between ribs at -15 deg
ALLSEL
*CFOPEN,probe_%(tag)s,txt
*DO,RR,30,105,5
N1=NODE(0,-RR,37)
N2=NODE(0,-RR,58)
N3=NODE(RR*0.9659,-RR*0.2588,58)
D1=UZ(N1)
D2=UZ(N2)
D3=UZ(N3)
Z1=NZ(N1)
Y1=NY(N1)
*VWRITE,RR,D1,D2,D3,Y1,Z1
(6F10.4)
*ENDDO
*CFCLOS
/SHOW,PNG,,0
/GFILE,1400
/RGB,INDEX,100,100,100,0
/RGB,INDEX,0,0,0,15
/PLOPTS,DATE,0
/PLOPTS,INFO,3
/TRIAD,OFF
/EDGE,1,1
/CONTOUR,1,9,-0.6,,0
/DSCALE,1,50
ESEL,S,TYPE,,1
/VIEW,1,0.6,-1,0.7
/VUP,1,Z
/TITLE,%(title)s - sag (mm), 20 kg, shape x50
PLNSOL,U,Z,0
ESEL,R,CENT,X,-300,0
/VIEW,1,1,0,0
/VUP,1,Z
/DSCALE,1,100
/TITLE,%(title)s - cut at x=0, shape x100
PLNSOL,U,Z,2
/DSCALE,1,50
ESEL,S,REAL,,2
/VIEW,1,0,0,-1
/VUP,1,Y
/TITLE,%(title)s - deck underside, sag (mm)
PLNSOL,U,Z,0
ESEL,S,REAL,,4
/VIEW,1,0,0,1
/VUP,1,Y
/CONTOUR,1,9,0,,12
/DSCALE,1,1
/TITLE,%(title)s - floor stress (MPa)
PLNSOL,S,EQV
ALLSEL
FINISH
/EXIT,NOSAVE
'''
cases = {"r0s0_m1": "A  no ribs, no standoffs", "r1s0_m1": "B  ribs, no standoffs",
         "r0s1_m1": "C  no ribs, 3 standoffs", "r1s1_m1": "D  ribs + 3 standoffs",
         "v2s0_m1": "E  current, no standoffs", "v2s1_m1": "F  current, 3 standoffs",
         "v2rs0_m1": "G  full-span ribs, no standoffs", "v2rs1_m1": "H  full-span ribs + 3 standoffs",
         "v2gs0_m1": "I  ribs + hub ring, no standoffs", "v2gs1_m1": "J  ribs + hub ring + 3 standoffs"}
for tag, title in cases.items():
    s = open("case_%s.inp" % tag).read()
    s = s.replace("result_%s" % tag, "result_plot_%s" % tag)
    s = s.replace("FINISH\n/EXIT,NOSAVE\n", "FINISH\n" + POST % dict(tag="plot_" + tag, title=title))
    open("case_plot_%s.inp" % tag, "w", newline="\n").write(s)
