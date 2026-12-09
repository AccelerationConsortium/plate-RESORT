"""Layout of 2026-12-09 (v2 mesh): no ribs; standoffs none or 3 at (0, 66) and (+/-32, -58) on 5 mm pads.
Deck rests on the shell (vertical tie), fully tied within 8 mm of the 4 M3 screws."""
T = r'''/BATCH
/NOPR
/PREP7
STAND=%(stand)d
SHPP,OFF
ET,1,SOLID187
ET,2,BEAM188
MP,EX,1,2000
MP,PRXY,1,0.38
MP,EX,2,69000
MP,PRXY,2,0.33
SECTYPE,1,BEAM,CSOLID
SECDATA,4.0
/INPUT,%(mesh)s,inp
*GET,NMAX,NODE,,NUM,MAX
! deck resting on the shell top at z=52, tied fully near the 4 M3 screws
ESEL,S,REAL,,3
NSLE,S
NSEL,R,LOC,Z,51.99,52.01
CM,SHTOP,NODE
ESEL,S,REAL,,2
CEINTF,0.25,UZ
*DIM,SCRX,ARRAY,4
*DIM,SCRY,ARRAY,4
SCRX(1)=80,80,-80,-80
SCRY(1)=68,-68,68,-68
*DO,I,1,4
CMSEL,S,SHTOP
LOCAL,11,1,SCRX(I),SCRY(I),0
NSEL,R,LOC,X,0,8
CEINTF,0.25,UX,UY
CSYS,0
*ENDDO
ALLSEL
! standoffs: aluminium rod 8 mm (8 mm hex stack), deck underside to the floor pad tops, rigid ends (upper bound of what a standoff does)
*IF,STAND,EQ,1,THEN
*DIM,STDX,ARRAY,3
*DIM,STDY,ARRAY,3
STDX(1)=0,32,-32
STDY(1)=66,-58,-58
*DO,I,1,3
N,NMAX+2*I-1,STDX(I),STDY(I),52
N,NMAX+2*I,STDX(I),STDY(I),-23
TYPE,2
MAT,2
SECNUM,1
REAL,9
E,NMAX+2*I-1,NMAX+2*I
LOCAL,11,1,STDX(I),STDY(I),0
ESEL,S,REAL,,2
NSLE,S
NSEL,R,LOC,Z,51.99,52.01
NSEL,R,LOC,X,0,6
NSEL,A,NODE,,NMAX+2*I-1
CERIG,NMAX+2*I-1,ALL,UXYZ
ESEL,S,REAL,,4
NSLE,S
NSEL,R,LOC,Z,-23.01,-22.99
NSEL,R,LOC,X,0,6
NSEL,A,NODE,,NMAX+2*I
CERIG,NMAX+2*I,ALL,UXYZ
CSYS,0
ALLSEL
*ENDDO
*ENDIF
! fixed at the four M6 frame holes in the floor ears
*DIM,HOLX,ARRAY,4
*DIM,HOLY,ARRAY,4
HOLX(1)=90,90,-90,-90
HOLY(1)=104,-104,104,-104
*DO,I,1,4
LOCAL,11,1,HOLX(I),HOLY(I),0
ESEL,S,REAL,,4
NSLE,S
NSEL,R,LOC,X,0,3.45
D,ALL,UX,0,,,,UY,UZ
CSYS,0
ALLSEL
*ENDDO
! load: 20 kg on the carrier thrust-washer seat
CSYS,1
ESEL,S,REAL,,1
NSLE,S
NSEL,R,LOC,Z,79.49,79.51
NSEL,R,LOC,X,23.9,39.3
CM,SEAT,NODE
SF,ALL,PRES,196.2/3057
CSYS,0
ALLSEL
FINISH
/SOLU
ANTYPE,STATIC
EQSLV,PCG,1E-6
OUTRES,ALL,LAST
SOLVE
FINISH
/POST1
SET,LAST
CMSEL,S,SEAT
NSORT,U,Z
*GET,SEATMIN,SORT,,MIN
*GET,SEATMAX,SORT,,MAX
ALLSEL
NSORT,U,Z
*GET,UZMIN,SORT,,MIN
ESEL,S,REAL,,2
NSLE,S
NSORT,S,EQV
*GET,SDECK,SORT,,MAX
NSORT,U,Z
*GET,DECKMIN,SORT,,MIN
UST=UZ(NODE(32,-58,52))
ESEL,S,REAL,,3
NSLE,S
NSORT,S,EQV
*GET,SSHELL,SORT,,MAX
ESEL,S,REAL,,4
NSLE,S
NSORT,S,EQV
*GET,SFLOOR,SORT,,MAX
ESEL,S,REAL,,1
NSLE,S
NSORT,S,EQV
*GET,SCARR,SORT,,MAX
ALLSEL
FSUM
*GET,RZ,FSUM,,ITEM,FZ
BF1=0
BF2=0
BF3=0
*IF,STAND,EQ,1,THEN
ESEL,S,REAL,,9
ETABLE,AX,SMISC,1
*GET,E1,ELEM,,NUM,MIN
*GET,BF1,ELEM,E1,ETAB,AX
*GET,BF2,ELEM,E1+1,ETAB,AX
*GET,BF3,ELEM,E1+2,ETAB,AX
ALLSEL
*ENDIF
*CFOPEN,result_%(tag)s,txt
*VWRITE,SEATMIN,SEATMAX,UZMIN,DECKMIN,UST
(5E14.5)
*VWRITE,SDECK,SSHELL,SFLOOR,SCARR,RZ
(5E14.5)
*VWRITE,BF1,BF2,BF3
(3E14.5)
*CFCLOS
FINISH
/EXIT,NOSAVE
'''
for fac in ("1.5", "1"):
    for stand in (0, 1):
        tag = "v2s%d_m%s" % (stand, fac)
        open("case_%s.inp" % tag, "w").write(T % dict(stand=stand, tag=tag, mesh="mesh_v2_%s" % fac))
for stand in (0, 1):
    tag = "v2rs%d_m1" % stand
    open("case_%s.inp" % tag, "w").write(T % dict(stand=stand, tag=tag, mesh="mesh_v2ribs_1"))
for stand in (0, 1):
    tag = "v2gs%d_m1" % stand
    open("case_%s.inp" % tag, "w").write(T % dict(stand=stand, tag=tag, mesh="mesh_v2ring_1"))
