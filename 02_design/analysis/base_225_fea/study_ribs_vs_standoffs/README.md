# Ribs vs standoffs under the deck: why ribs were suggested, why they were dropped, and what was missed

Agent (Claude), 2026-12-09, at kc's request: "do a study on the standoffs vs the ribs and show
why you suggested the ribs and why you backtracked". Linear static FEA by an AI agent, not
reviewed by a human. Input to a design decision, not a verification record.

## Short answer

- **The deck is the weak part.** About 80 % of the sag at the turntable seat is the deck
  bending between the wall and the carrier. The box as a whole drops only about 0.12 mm.
- **The ribs that were modelled could not work:** six 50 mm ribs that stopped short of both
  the carrier and the wall. They cut the sag by 5 %.
- **Even full-span ribs barely help** (−10 %), because their roots end in free space at the
  carrier's edge. The deck hinges there, and the ribs tilt instead of bending.
- **Ribs work once a ring rib around the hub ties their roots together** (−32 %). That is
  close to what three standoffs do on their own (−41 %).
- **Recommendation: keep the three standoffs, no ribs.** See the decision section for why.

## How we got here

| When | What the agent said | What turned out |
|---|---|---|
| 2026-12-05, 260 mm base | Corner standoffs add almost nothing; if the deck ever sags, use ribs or posts near the centre. | Wrong. The FEA showed the standoffs carry about 60 % of the load and halve the sag. |
| 2026-12-09, before the 225 mm redesign | Drop the standoffs, print in PETG, stiffen the deck with ribs. Reasons: the standoffs over-constrain the deck, make assembly harder, and are only needed because the base is big. | The reasons about over-constraint and assembly still stand. The stiffness argument did not hold up. |
| 2026-12-09, first 225 mm FEA | Ribs −5 %, standoffs −33 %: keep 3 standoffs, no ribs. The explanation given was that half the sag is the box dropping, which ribs cannot fix. | The recommendation was right for the ribs as drawn. **The explanation was wrong:** the 0.30 mm it quoted was on the deck at r 85, not at the wall. This study corrects it. |

## Method

- Same model and settings as `../README.md`: Ansys MAPDL 2026 R1, full mesh (96k to 109k
  nodes), PETG E = 2000 MPa assumed, solid and isotropic. 20 kg (196.2 N) on the carrier seat,
  results scaled to exactly 196.2 N, held at the four M6 frame holes (fixed bores).
- **New outputs:** contour images; the mean drop of the shell top, which separates the box
  dropping from the deck bending; and probes along the back rib, giving the deck profile from
  the centre to the wall.
- **Cases A to D:** the first 225 mm layout (deck v18, shell v20, floor v17), with the ribs
  as modelled in Fusion: six ribs, 4 × 15 mm, each 50 mm long, from r 50 to r 100.
- **Cases E to J:** the current layout (deck v19, shell v21, floor v22; standoffs at (0, 66)
  and (±32, −58) on 5 mm pads).
  - **Full-span ribs (G, H):** seven ribs, 4 × 15 mm, from the carrier edge (r 45) to 3 mm
    inside the wall (r 105), at 0, 60, 120, 180, −150, −90 and −30°. The two front ribs stop
    at r 78, behind the panel parts.
  - **Hub ring (I, J):** the same ribs plus a 4 × 15 mm ring at r 43 to 47 that they butt into.
  - The G to J geometry exists only in the mesh script (`../mesh_gmsh.py v2ribs|v2ring`), not
    in the CAD. It has not been checked for clashes with the parts underneath.

## Results

`study_results.csv`. Seat sag at 20 kg centred:

| Case | Seat sag | Box drop | Deck bending | Standoffs carry |
|---|---|---|---|---|
| A old layout, no ribs, no standoffs | 0.56 mm | 0.12 | 0.44 | none |
| B old layout, 50 mm ribs | 0.53 mm | 0.12 | 0.41 | none |
| C old layout, 3 standoffs | 0.37 mm | 0.13 | 0.24 | 54 % |
| D old layout, 50 mm ribs + 3 standoffs | 0.35 mm | 0.13 | 0.23 | 58 % |
| E current layout, no ribs, no standoffs | 0.54 mm | 0.11 | 0.44 | none |
| F current layout, 3 standoffs on pads (**in the CAD**) | 0.32 mm | 0.12 | 0.20 | 47 % |
| G full-span ribs | 0.49 mm | 0.11 | 0.38 | none |
| H full-span ribs + 3 standoffs | 0.31 mm | 0.12 | 0.19 | 44 % |
| I full-span ribs + hub ring | 0.37 mm | 0.11 | 0.26 | none |
| J full-span ribs + hub ring + 3 standoffs | 0.27 mm | 0.12 | 0.15 | 36 % |

Peak stress is 3 to 11 MPa in every case, highest in the floor at the standoff pads.
PETG yields at about 50 MPa.

### Figures

- `study_sag_split.png`: every case, with the sag split into box drop and deck bending.
- `study_deck_profile.png`: the deck profile from the centre to the wall for E, G, I and F.
  - **No ribs (E):** the deck curves over the whole span.
  - **Full-span ribs (G):** almost a straight line from the carrier edge to the wall. A rib
    that stays straight is not bending: it tilts about a hinge at its root.
  - **Ribs with a hub ring (I):** the hinge is gone, and the drop at the centre falls by a
    quarter.
- Per case (`<case>_iso.png`, `_section.png`, `_deck_underside.png`): r0s0 = A, r1s0 = B,
  v2s0 = E, v2s1 = F, v2rs0 = G, v2gs0 = I, v2gs1 = J.
  - iso and section views exaggerate the deflection 50 and 100 times.
  - The deck-underside views show where each rib sits.
  - The colour scale is the same in every image (0 to −0.6 mm).

## Why the ribs failed, in plain terms

The tower pushes the carrier down. The carrier is a stiff hub, and the deck is a 6 mm plate
around it, resting on the wall. For a rib to carry load, the bottom edge of each rib has to
push against something at both ends. At the wall end, the deck resting on the wall does that.
At the hub end, there was nothing below the deck under the carrier, only the motor hole. So
the rib root could only bend the 6 mm plate, which acted as a hinge. A ring rib gives every
rib root something to push against: the ring takes the pushes all the way round, and the
ribs start working as beams.

## Decision for kc (agent recommendation; each line is for kc to accept or reject)

1. **Keep 3 standoffs, no ribs (case F, as in the CAD now).** Recommended.
   - Creep: about half the load goes down an aluminium stack, which does not creep. Ribs
     only stiffen plastic, and plastic creeps.
   - Nothing hangs 15 mm into the cavity.
   - It is already modelled and in the BOM.
2. **Add ribs plus a hub ring as well (J, 0.27 mm).**
   - Gain: a further 0.05 mm.
   - Costs: the standoffs' share drops to 36 %, so more of the load sits in creeping plastic.
     It needs a clash check under the deck. The deck also gets heavier to print, though it
     still prints flat side down, so no supports.
   - Not recommended unless the measured sag on the first unit is too much.
3. **Ribs plus a hub ring instead of standoffs (I, 0.37 mm).**
   - Removes the standoffs' assembly steps and the over-constraint.
   - Gives 0.05 mm more sag than F, and all of the load is in plastic.
   - Only worth it if the standoffs cause trouble in assembly.

## Limits

- Linear, static, isotropic and solid. FDM infill and layer direction are not modelled.
  - A deck printed at 15 % infill is roughly 35 % less stiff in bending, so print the deck
    dense.
  - Creep under the steady tower load is not modelled. Expect the sag to grow over time; the
    standoffs limit that growth.
- The floor is held only at the four M6 bores, not resting on the frame, so the numbers lean
  high. All cases share this, so the comparison holds.
- The rib and ring geometry (cases G to J) is a study shape, with no fillets and no clash
  check.
- The ranking of the cases is more reliable than the absolute values. The first-unit
  measurement (dial indicator on the hub at day 0, day 1, week 1 and month 1, tower loaded)
  settles it.

## Files

- `../make_plot_cases.py` writes the plotting and probe inputs (`case_plot_*.inp`).
- `../make_study_chart.py` builds both charts and `study_results.csv`.
- `../mesh_gmsh.py v2ribs|v2ring 1` builds the study meshes.
- Logs: `../run_log_6.txt` to `run_log_9.txt`.
  - The first run of B was stopped by the RAM watchdog when free memory fell below 700 MB.
    Its retry failed on a leftover lock file. B was then rerun from a clean folder
    (`run_log_8.txt`).
  - Runs took 38 to 48 s each, one at a time.
