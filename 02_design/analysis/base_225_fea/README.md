# Base load simulation, 225 mm base, 2026-12-08

Linear static analysis of the redesigned 225 mm round base, run by an AI agent (Claude) for kc.
Not reviewed by a human. Input to the rib and standoff decision in `../../design_notes.md`, not a
verification record. Follows the 2026-12-05 study in `../base_load_fea/`.

## Question

Do the deck ribs, the standoffs, or both keep the turntable seat from sagging under the tower?
The number that answers it is the sag at the carrier's thrust-washer seat with 20 kg centred.
For reference, the 260 mm base sagged 0.70 mm without standoffs and 0.28 mm with four of them
(E = 2200 MPa; 0.77 and 0.31 mm at the E used here). No sag limit is set in the requirements.

## Method

- Parts: `turntable_carrier v5`, `base_deck v18` (with ribs, and with the four rib features
  suppressed for the no-rib cases), `base_shell v20` and `base_floor v17`, exported as STEP from
  Fusion into `step/` and placed at their heights in `assembly_bottom_housing` v30.
- Mesh: Gmsh, 10-node tetrahedra with straight edges. Full grid: 96 108 nodes (ribs) and 99 197
  (no ribs). Coarse grid, element sizes 1.5 times larger: about 70 000 nodes. The Ansys licence
  limits the node count to about 128 000.
- Solver: Ansys MAPDL 2026 R1, PCG, batch, below-normal priority, with a RAM watchdog.
- Material, all printed parts: PETG, E = 2000 MPa, Poisson's ratio 0.38, isotropic. **Assumed.**
  Infill and layer direction are not modelled. Sag scales with 1/E.
- Load: 20 kg (196.2 N) as a pressure on the carrier seat, centred. The meshed seat is smaller
  than the annulus the pressure was sized for, so the solver applied 159 to 161 N. Every result
  is scaled to 196.2 N, which is exact for a linear model. Double the values for 40 kg.
- Supports: fixed at the four M6 frame holes in the floor ears.
- Joints: carrier to deck and shell to floor are bonded. The deck rests on the shell top
  (vertical tie only) and is tied fully within 8 mm of the four M3 screws.
- Standoffs: three 7 mm steel rods from the deck underside to the floor top at r = 85 mm
  (55, 125 and 270 degrees), rigidly attached at both ends. This is the most a standoff can do.

## Results

`results.csv`; chart `sag_by_case.png`. Full grid, 20 kg centred:

| Case | Seat sag | Deck sag at the back standoff position | Load in standoffs |
|---|---|---|---|
| Neither | 0.57 mm | 0.30 mm | none |
| Ribs only | 0.54 mm | 0.29 mm | none |
| 3 standoffs only | 0.38 mm | 0.19 mm | 54 %, 34 to 39 N each |
| Ribs and 3 standoffs | 0.36 mm | 0.19 mm | 58 %, 36 to 38 N each |

- The ribs reduce the sag by 5 %. The standoffs reduce it by 33 %.
- ~~About half of the sag is the whole shell and floor moving down.~~ **Corrected 2026-12-09:**
  that was wrong. The 0.30 mm was read on the deck at r 85, not at the wall. The shell top drops
  0.12 mm on average, about a fifth of the sag; the deck bending is the rest. The ribs did little
  because of their shape, not because the deck is stiff enough. See
  `study_ribs_vs_standoffs/README.md`.
- The smaller base alone took the no-standoff sag from 0.77 to 0.57 mm.
- Peak stress is 3 to 8 MPa in every case, at supports and attachment points, well below the
  strength of PETG.
- Grid: the coarse and full grids agree within 0.01 mm on sag. Peak stresses differ by up to
  0.9 MPa because they are local peaks.

### Four standoffs, 2026-12-09

kc asked whether four standoffs could be placed without hitting anything. Three layouts clear
every component's bounding box in `assembly_bottom_housing` v30 by at least 5 mm (plan:
`../../review_images/base_225_4_standoff_layouts.png`). They were solved on the no-rib deck
with the coarse grid (`make_inp_layouts.py`), 20 kg centred:

| Layout | Positions (mm) | Seat sag | Load in standoffs | Nearest part |
|---|---|---|---|---|
| A, square | (+/-60, +/-60), r 85 | 0.33 mm | 59 %, 27 to 30 N each | 9 mm, SD-15 |
| B, wide | (+/-65, +/-75), r 99 | 0.43 mm | 67 %, 31 to 35 N each | 6 mm, wall |
| C, inner | (+/-45, +/-58), r 73 | 0.29 mm | 55 %, 25 to 29 N each | 5 mm, rocker |

Standoffs closer to the seat work better: they shorten the deck's span more than standoffs near
the floor ears relieve the floor. The current three-standoff layout (0.38 mm) has its
front-left standoff 3 mm inside the rocker's bounding box; the solids do not touch.

### Layout of 2026-12-09: square floor, standoffs on pads

Deck v19 (no ribs), shell v21, floor v22. Three M4 standoff stacks (HWS-0005 35 mm under
HWS-0002 40 mm, modelled as an 8 mm aluminium rod) at (0, 66) and (+/-32, -58), from the deck
underside to the tops of the 5 mm floor pads. Held at the four corner M6 holes, as before.

| Case | Seat sag | Deck at back standoff | Floor stress | Standoff share |
|---|---|---|---|---|
| no standoffs, full mesh | 0.55 mm | 0.45 mm | 9.5 MPa | 0 |
| 3 standoffs, full mesh | 0.32 mm | 0.25 mm | 10.9 MPa | 47 %, 26 to 39 N each |

The coarse and full meshes agree to 0.01 mm. The new layout sags 0.32 mm against 0.38 mm for
the earlier three-standoff layout: the back standoffs sit closer to the seat. The floor's peak
stress rises to about 11 MPa, at the pads, well below PETG's yield (about 50 MPa).

## Limits

Linear, static and isotropic. No creep under a sustained load, no off-centre load or tower
tilt, no real print properties, no screw-joint compliance. The standoffs are an upper bound.
The ranking of the cases is more reliable than the absolute values.

## Next

Measure the hub height on the first printed unit with and without the tower load (dial
indicator or calipers). That measurement settles whether the sag matters.

## Files

- `mesh_gmsh.py ribs|noribs <size factor>` builds a mesh (`mesh_*.inp`, not committed).
- `make_inp.py` writes the eight MAPDL inputs (`case_*.inp`); `make_inp_v2.py` writes the four for the 2026-12-09 layout (`mesh_gmsh.py v2`).
- `run_case.py <case> ...` runs them one at a time. It waits for 3 GB of free RAM, stops only
  MAPDL below 700 MB, and retries.
- `run_log_*.txt` are the runner's logs. The first run of `r0s1_m1.5` was stopped by the
  watchdog while another solver was running. Its rerun then failed on a leftover lock file, and
  the third run, from a clean folder, completed.
- `step/` holds the CAD inputs. `run_*/` holds the solver files (not committed).
