# Tray stack stiffness, PST-0007 v4, 2026-12-10

Linear static analysis of the well plate tray stack, run by an AI agent (Claude) for kc, who asked
for it on 2026-12-10. Not reviewed by a human. This is the analysis evidence for REQ-008 (`01_requirements/requirements.yaml`). The inspection half of
REQ-008 (the configuration is built as listed) is done at the build.

## Question

REQ-008: a loaded tray's front edge is no more than 1 mm below unloaded. How far does the front
edge of each tray drop, now that the gusset under each tray starts 25 mm above the tray floor so
that a plate with lid fits (design notes section 13), and only 3 of the 10 holes in each five-tray
part carry a tray screw (design notes section 12)?

## Method

- Geometry: `PST-0007 Well plate tray stack` v4, configuration `5 trays` (Fusion), exported as
  `step/PST-0007 v4 5 trays.step`. One body: 4 mm spine with 10 M6 holes at 25 mm pitch, five
  4 mm trays at 50 mm pitch with a 3 mm lip, a gusset pair under each tray.
- Mesh: Gmsh, 10-node tetrahedra (`mesh_tray.py` for one tray unit, `mesh_stack.py` for the whole
  stack). The Ansys student licence limits a model to 128 000 nodes, so the stack is meshed at
  3.7 mm (59 406 elements, 119 196 nodes). Mesh check on the single unit: 0.83 mm at 3.7 mm
  against 0.81 mm at 3 mm, so the stack results are good to about 3 %.
- Solver: Ansys MAPDL 2026 R1, PCG, batch, with a RAM watchdog (`run_tray.py`, `run_stack.py`).
- Material: solid, isotropic. **Assumed.** PLA E = 3000 MPa (low end of printed PLA; the trays
  are printed in PLA, kc 2026-12-10), Poisson's ratio 0.36. The single-unit runs used PETG,
  E = 2000 MPa. Infill, layer direction and creep are not modelled. Deflection scales with 1/E.
- Load: 10 N on every tray at once, as a pressure over the plate footprint (128 x 85.5 mm) on the
  tray floor. 10 N is about 1 kg, three times a full deep-well plate.
- Supports: the coupling-nut end face, an annulus of radius 3.2 to 5.5 mm on the back face around a
  hole. Two cases bracket the real support, which is a nut face that can push but not pull:
  - A: fixed only at the 3 holes with a tray screw (1st, 5th and 10th from the bottom).
  - B: as A, plus the other 7 nut faces stop the spine front to back (both ways).

## Results

Front-edge drop at 10 N per tray, solid PLA (`results/result_stack_A.txt`, `result_stack_B.txt`;
plots `results/stack_*.png`):

| Tray, from the bottom | Case A | Case B |
|---|---|---|
| 1 | 0.36 mm | 0.34 mm |
| 2 | 0.36 mm | 0.32 mm |
| 3 | 0.35 mm | 0.33 mm |
| 4 | 0.34 mm | 0.32 mm |
| 5 (top) | 0.55 mm | 0.54 mm |

- Peak von Mises stress 5.4 MPa, at the top screw hole.
- The cases differ by under 7 %: the spine carries the load between the screws, so 3 tray screws
  per part cost almost no stiffness.
- The top tray is the weakest: it has no spine above it.

Single tray unit, both holes fixed, 10 N, solid PETG (`results/result_tray.txt`,
`result_tray_v4.txt`): 0.57 mm with the old gusset (v2), 0.81 mm with the v4 gusset. In PLA the
v4 unit would be about 0.54 mm, the same as the top tray of the stack.

## Conclusion

At 10 N per tray in solid PLA every tray drops less than 1 mm (largest 0.55 mm, top tray), so the
analysis meets REQ-008. A real plate (0.1 to 0.35 kg) gives about 0.05 to 0.2 mm. Not covered:
infill and creep, which could make the drop 2 to 3 times larger; at the full 10 N that would put
the top tray at 1.1 to 1.7 mm. kc decided on 2026-12-10 to leave the top tray as it is. A loaded
measurement on the built tower would settle it.

## Files

- `step/`: the geometry analysed (v2 for the first single-unit run, v4 for the rest).
- `mesh_tray.py`, `mesh_stack.py`: meshing; `mesh_*.inp` are not committed (regenerate them).
- `case_tray.inp`: single unit. `case_stack.tpl` and `make_stack_cases.py`: the stack cases
  `case_stack_A.inp` and `case_stack_B.inp`.
- `run_tray.py`, `run_stack.py`: run MAPDL; working folders `run_*/` are not committed.
- `results/`: result files and plots.
