# Base load simulation, 2026-12-05

Linear static analysis of the base's load path, run by an AI agent (Claude) for kc. Not
reviewed by a human. Input to the standoff decision in `../../design_notes.md`, not a
verification record.

## Model

- Parts: `turntable_carrier v4`, `base_deck v12`, `base_shell v18`, `base_floor v14` from
  `02_design/as_found/cad/base_parts/` (STEP), placed as in `assembly_bottom_housing` v19.
- Mesh: Gmsh, 10-node tetrahedra with straight edges, 112 272 nodes, 58 256 elements. The
  6 mm deck has about one element through its thickness. The Ansys licence on kc's computer
  limits the node count, so the mesh was not refined.
- Solver: Ansys MAPDL 2026 R1, PCG.
- Material, all printed parts: E = 2200 MPa, Poisson's ratio 0.35, isotropic. **Assumed.**
  The real material, infill and layer direction are not in the model. Sag scales with 1/E.
- Load: 20 kg (196.2 N) as pressure on the carrier's thrust-washer seat, centred. Results
  scale linearly: double them for 40 kg.
- Support: fixed at the four M6 frame holes in the floor only.
- Carrier to deck and shell to floor: bonded.
- Deck to shell, two variants: `bonded`; and `resting`, where the deck is tied to the shell
  top vertically and fully only within 8 mm of the five M3 screws.
- Standoffs: one steel rod per corner, 7 mm diameter, from deck underside to floor top at
  (+/-67.2, +/-67.2) mm, rigidly attached. This is the most a standoff could do.

## Results

See `results.csv`. Stresses are peak nodal von Mises values and include local peaks at
supports and attachment points.

- Without standoffs the seat sags 0.55 to 0.70 mm at 20 kg. With them, 0.27 to 0.28 mm.
- The standoffs carry 58 to 66 % of the load (28 to 33 N each at 20 kg).
- Peak stress is 4 to 6 MPa at 20 kg in every case, far below the strength of PLA or PETG.

## Not covered

Off-centre load and tower tilt; creep of the printed parts under a sustained load; the real
print properties; the screw joints themselves; mesh convergence.

## Files

`mesh_gmsh.py` builds the mesh, `make_inp.py` writes the four MAPDL inputs, `run_case.py`
runs them with a memory watchdog, `result_*.txt` are the raw outputs.

## Images

`images/`, from the `resting` deck-to-shell variant at 20 kg, with and without standoffs.
Deformation is drawn 60 times larger than real. Sag plots (UZ, mm) share one scale, 0 to
-0.72 mm; stress plots (von Mises, MPa) share one scale, 0 to 4.5 MPa.
