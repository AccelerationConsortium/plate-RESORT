! Five-tray stack PST-0007 v4, solid PLA (E 3000 MPa, low end of printed PLA), case @CASE@.
! Supports: annulus r 3.2..5.5 on the back face y=4 around a hole is the coupling-nut end face.
! Screwed holes (k = 0, 4, 9; z = 10.5 + 25 k) fixed in all directions. SUPP=1: other holes UY = 0.
! Load: 10 N on each of the 5 trays over the plate footprint (x -64..64, y -87.5..-2) on z = 50 + 50 j.
/BATCH
/NOPR
/PREP7
SHPP,OFF
SUPP=@SUPP@
ET,1,SOLID187
MP,EX,1,3000
MP,PRXY,1,0.36
/INPUT,mesh_stack_v4_3.7,inp
NSEL,S,LOC,Y,3.99,4.01
NSEL,R,LOC,X,-5.5,5.5
CM,BACK,NODE
*GET,NC,NODE,,COUNT
*GET,ND,NODE,,NUM,MIN
*DO,I,1,NC
  XX=NX(ND)
  ZZ=NZ(ND)
  *DO,K,0,9
    R=SQRT(XX*XX+(ZZ-10.5-25*K)*(ZZ-10.5-25*K))
    *IF,R,LE,5.5,THEN
      *IF,K,EQ,0,OR,K,EQ,4,THEN
        D,ND,ALL,0
      *ELSEIF,K,EQ,9
        D,ND,ALL,0
      *ELSEIF,SUPP,EQ,1
        D,ND,UY,0
      *ENDIF
    *ENDIF
  *ENDDO
  ND=NDNEXT(ND)
*ENDDO
ALLSEL
NSEL,NONE
*DO,J,0,4
  NSEL,A,LOC,Z,49.99+50*J,50.01+50*J
*ENDDO
NSEL,R,LOC,X,-64,64
NSEL,R,LOC,Y,-87.5,-2
SF,ALL,PRES,10/(128*85.5)
ALLSEL
FINISH
/SOLU
ANTYPE,STATIC
EQSLV,PCG,1E-8
SOLVE
FINISH
/POST1
SET,LAST
ALLSEL
FSUM
*GET,FZ,FSUM,,ITEM,FZ
NSORT,S,EQV
*GET,SMAX,SORT,,MAX
*GET,NSM,SORT,,IMAX
*CFOPEN,result_stack_@CASE@,txt
*VWRITE,FZ,SMAX,NX(NSM),NY(NSM),NZ(NSM)
('reaction_FZ_N ',F9.3,'  seqv_max_MPa ',F8.3,' at ',3F8.1)
*DO,J,0,4
  ZB=46+50*J
  UL=UZ(NODE(-70,-93.5,ZB))
  UR=UZ(NODE(70,-93.5,ZB))
  UC=UZ(NODE(0,-93.5,ZB))
  UB=UZ(NODE(0,4,ZB))
  YT=UY(NODE(0,4,ZB+4))
  TN=J+1
  *VWRITE,TN,UL,UC,UR,UB,YT
  ('tray ',F2.0,' uz front-left ',F8.4,' front-centre ',F8.4,' front-right ',F8.4,' back ',F8.4,'  spine uy ',F8.4)
*ENDDO
*CFCLOSE
/SHOW,PNG
/GFILE,1000
/VUP,1,Z
/VIEW,1,1,-1.2,0.8
/DSCALE,1,AUTO
/TITLE,Stack case @CASE@: UZ (mm), 10 N on each tray, PLA
PLNSOL,U,Z
/VIEW,1,1,0,0
/DSCALE,1,50
/TITLE,Stack case @CASE@: side view, displacement x50, USUM (mm)
PLNSOL,U,SUM
/SHOW,CLOSE
FINISH
