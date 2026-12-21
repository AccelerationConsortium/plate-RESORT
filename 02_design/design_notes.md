# Design notes (before the minimalQMS port)

Findings and open questions from the adoption work. Nothing here is a decision until kc
makes it; each item says who said what. Written by an AI agent (Claude) with kc, 2026-12-05.

## 1. Base standoffs (BOM F3, 8 x M4 male-female, 40 mm, two per corner)

**As built (kc, 2026-12-05):** the standoff stud is longer than the 6.2 mm floor, so it does
not fit as designed. kc: redesign at the same 80 mm height, or scrap them.

**Load path (agent's reading of the guide images and BOM, not measured in the CAD):**

1. Tower, hub, thrust bearing, carrier: the weight lands at the centre of the deck. The
   gearbox and motor hang from the same place.
2. Deck centre to deck edge: the deck carries the load outward in bending. This is the
   weakest link.
3. Deck edge, shell wall, floor: the 80 mm wall carries it down in compression and acts as a
   deep beam towards the corners.
4. Floor corners, M6 screws, frame extrusions.

**Simulation, 2026-12-05 (`analysis/base_load_fea/`):** the agent's first reading, that the
standoffs add almost nothing, was wrong. The deck is a 6 mm plate spanning about 260 mm, and
the standoffs sit 95 mm from the centre, well inside the wall, so they shorten the span.

| At 20 kg, centred | Without standoffs | With standoffs |
|---|---|---|
| Sag at the bearing seat | 0.55 to 0.70 mm | 0.27 to 0.28 mm |
| Share of the load in the standoffs | 0 | 58 to 66 % |
| Peak stress in the printed parts | 4 to 5 MPa | 4 to 6 MPa |

Double the values for 40 kg. Strength is not a concern either way. The standoffs halve the
sag and take most of the load off the printed parts, which matters for creep under a load
that stays on for months. The model assumes E = 2200 MPa and solid parts; with the real
infill the sag is larger. Tilt under an off-centre load was not simulated.

**Decision (kc, 2026-12-05, in the chat with the agent):** "Yes keep standoffs", in answer
to "keep the standoffs, screwed from below with female-female standoffs, or stiffen the deck
instead?". Still open: one 80 mm standoff per corner or a two-piece stack.

**Options:**

| Option | Change | Cost |
|---|---|---|
| Keep, screw from below (agent's recommendation after the simulation; kc: "maybe ok") | Female-female standoff, flat-head M4 up through the floor; one 80 mm standoff per corner, or a 40 mm female-female under an existing male-female | Floor holes become countersunk clearance holes |
| Scrap, stiffen the deck instead | Thicker deck or ribs under it (stiffness goes with thickness cubed: 8 mm is about 2.4 times 6 mm) | Deck reprint; printed parts still carry the whole load |
| Scrap, change nothing | Remove 8 standoffs, 4 inserts, 4 screws | About twice the sag |

**Not verified:** the print material and infill; a source for an 80 mm female-female M4
standoff; how the standoff height and the printed shell height share load with real
tolerances.

**Check on the unit:** the load test in `software/scripts/bringup.py` with and without the
standoffs, measuring hub height with a dial indicator or calipers.

## 2. Self-tapping screws (BOM F8 AS5600, F9 Tic)

The base's own `CAD_STANDARDS.md` says no self-tapping screw holes. `cad/CHANGELOG.md`
(2026-11-17) records these as an accepted deviation because the housing was already printed;
there is no record that space was the reason.

**Proposed fix (agent), using parts already in the OTS library:**

- AS5600: 4 M2.5 heat-set inserts in the encoder mount (hole 3.86 mm, at least 3.4 mm deep),
  M2.5 x 6 pan-head screws, the same as the Pi.
- Tic: 2 M2 heat-set inserts in the floor bosses (hole 3.2 mm, at least 3.3 mm deep), M2 x 6
  socket-head screws.
- Not verified: that the bosses are large enough. The Pi bosses on the same floor already
  take M2.5 inserts.

The floor changes once: the Tic inserts and the standoff holes go into the same revision.
The existing unit keeps its printed parts as a recorded deviation.

## 3. Other points

- **SS-5 screws (F10, F11):** M2 x 12 is McMaster 91292A834 (socket head; the BOM says pan
  head). Alternative: M2 inserts in the deck pedestal and the library's M2 x 10, which drops
  the nuts and needs a deck reprint. Open.
- **Qwiic SHIM (kc, 2026-12-05):** not wanted in the base. kc wants to try another Pi HAT
  because it simplifies the 5 V wiring. The HAT is not chosen.
- **Pi 5:** Raspberry Pi's STEP model (MIT licence) is at
  `https://datasheets.raspberrypi.com/rpi5/RaspberryPi5-step.zip`; not yet in the CAD.
- **Base CAD interferences as found (assembly v21):** RJ45 coupler into the shell 687 mm3,
  rocker switch 179 mm3, DC jack 101 mm3; motor into the coupling hub 33 mm3 and disc 7 mm3;
  SS-5 into the hub 2 mm3. The rocker model is known to be oversized.

## 4. Design load for the base (agent's estimate, to be confirmed)

Tallest tower: 80 plates (four 1 m rails on a 3 ft extrusion).

| Item | Mass | Basis |
|---|---|---|
| 80 trays | 3.9 kg | 48.9 g each (tower `bom.csv`) |
| Other printed parts | 0.4 kg | tower `bom.csv` |
| Extrusion, 4 DIN rails | about 2 kg | estimate, not weighed |
| 160 coupling nuts, 320 screws | about 2.7 kg | estimate, not weighed |
| **Tower, empty** | **about 9 kg** | |
| 80 standard 96-well plates, full, lidded | about 8 kg | about 0.1 kg each |
| 80 deep-well plates (2 mL), full | about 24 to 28 kg | about 0.3 to 0.35 kg each |

Total: about 17 kg with standard plates, about 33 to 37 kg with full deep-well plates. kc's
figure of 20 kg covers standard plates. If deep-well plates are in scope, the design load is
about 40 kg.

**Simulation:** a first Ansys Mechanical run on 2026-12-05 was stopped because kc's
computer had to be restarted during it (15.5 GB of memory, Fusion open). A smaller run
with Gmsh and the MAPDL solver, memory-capped and with Fusion closed, completed the same
day: see section 1 and `analysis/base_load_fea/`.

## 5. Heat inside the base (open; raised by kc, 2026-12-05)

Not checked so far; the shell has open vents. Agent's rough figures, from memory of the
parts' data, not measured:

| Source | Heat | Note |
|---|---|---|
| Stepper at full hold current (1.0 A per phase) | about 5 to 8 W | on all the time unless the hold current is lowered |
| Raspberry Pi 5 | about 3 W idle, up to about 10 W | slows itself down near 80 to 85 C |
| SD-15A-5 converter and Tic driver | about 2 to 3 W | |

The motor is the largest steady source, and it is bolted through the gearbox to the
carrier, the printed part that carries the tower's weight. A warm printed part sags more
and creeps faster: PLA softens from about 50 to 60 C and creeps well below that; PETG
holds to about 75 C, ASA and ABS to about 95 C.

To settle: the print material; temperatures after an hour powered with the housing closed
(Pi CPU from `vcgencmd measure_temp`, motor body and carrier with a thermocouple or IR
thermometer); whether the hold current can be lowered when the tower is stationary (the
100:1 gearbox may hold position by itself).

**Material (kc, 2026-12-05): the base parts are printed in PLA.** The heat question above is
therefore a real risk for the carrier and the deck centre, not a formality. Agent's
proposal, in order: measure the carrier and motor temperature after an hour powered and
closed; lower the hold current when stationary; if the carrier still runs above about
40 to 45 C, print the carrier (and, if needed, the deck) in PETG or ASA. Not decided.

**Update, 2026-12-09:** the 225 mm base is printed in PETG (section 10). A hand estimate of the
heat and vents is in `analysis/base_225_thermal/README.md`: about 8 W idle with the motor held
at 1 A, 14 W with the Pi busy; inside air about 40 to 52 C in a 23 C room. The vents carry only
about 15 % of the heat; the walls carry the rest. Not measured.

## 6. Unpowered hold and position tracking (kc's intent, 2026-12-05)

kc intends to leave the motor unpowered when the tower is stationary and let the 100:1
gearbox hold it; the encoder shows any unexpected movement and the limit switch rehomes
now and then. The remaining heat concern is the other electronics.

Points from the agent, none verified on the unit:

- **As built the motor is not unpowered at rest.** `electronics.md` says the T825 has no
  hold-current setting and holds at `current_limit` (about 700 mA). The software has to
  de-energize the motor, or lower the current limit, after each move.
- **A planetary gearbox is not strictly self-locking.** It holds by the motor's detent
  torque and friction, multiplied by the ratio. To test: push on the tower by hand,
  unpowered, and watch the encoder.
- **Check what the Tic does after a de-energize:** it may flag the position as uncertain
  and want a rehome. Lowering the current limit instead may avoid that.
- **Exact gear ratio:** the software uses exactly 100 (`GEAR_RATIO = 100`, 160 000
  microsteps per tower turn). Some "100:1" planetary gearboxes are not exactly 100. Check
  the HG100 datasheet; an error would build up over full turns.
- **Encoder on the motor shaft:** absolute within one motor turn (3.6 degrees of tower),
  so the turn count is kept in software. Proposal: count turns while moving; save the
  turn count and raw angle to disk after each move; at start, if the raw angle matches
  the saved one, keep the count, otherwise rehome. It does not see gearbox backlash or
  coupling slip; the limit switch covers those.
- **Heat without the motor:** about 4 to 6 W steady (Pi 5 idle, converter, Tic), from
  parts mounted on the floor, away from the carrier. The Pi 5 is the part to watch
  (`vcgencmd measure_temp`); a fan-cooled heatsink is the fix if it runs above about 70 C,
  and has to fit under the HAT that is chosen.

**kc, 2026-12-05 (follow-up):**

- A **holding-torque state** may be needed while a robot move, or anything else touching
  the tower, is expected.
- **Rotation speed is limited** so that a motor turn is never missed.
- A **temperature sensor** will go inside the base as a check of the internal temperature;
  it can be done along with the bring-up.

Agent's proposals for these, not decided:

- Three motor states: *moving* (full current), *holding* (energized, possibly at a lower
  current, while an interaction is expected) and *released* (off). The control software
  exposes hold and release, or holds for a set time after each move.
- Turn counting by polling needs less than half a motor turn between two encoder reads,
  so the limit depends on the polling rate (at 50 reads a second with a factor of two in
  hand: 12.5 motor turns a second, 7.5 tower turns a minute). A stalled read loop is a
  larger risk than speed. More robust: take the turn number from the Tic's step position
  and use the encoder only for the fraction of a turn; if the two disagree by more than
  about a quarter of a motor turn, steps were lost: stop and rehome.
- Temperature: put the sensor under the deck near the carrier (the warmest air, and the
  PLA that carries the load); log it and the Pi's CPU temperature in `bringup.py` at the
  start and end of the load test, plus a closed-housing soak of about an hour.

## 7. Decisions and CAD changes, 2026-12-05 (evening)

**kc's decisions (in the chat with the agent):**

- Pi HAT: SparkFun Qwiic pHAT v2.0 (DEV-15945); "5v power goes into there to power pi".
- Standoffs: "yes 40mm f-f standoff and screw underneath".
- SS-5: kc has M2 x 10, not M2 x 12; "if you need to modify housing then do that".
- Self-tapping screws: "go ahead and replace"; for the Tic, kc taps M2 and uses machine
  screws today and will check the board for a reason an insert was not used.

**Fusion changes made by the agent (not checked by a human, not printed):**

| Design | Version | Change |
|---|---|---|
| `base_floor` | v15 | Standoff positions: M4 insert holes replaced by countersunk M4 clearance holes from below |
| `base_deck` | v13 | SS-5 nut channels 4 to 4.5 mm deep (wall 1.5 mm), so an M2 x 10 passes through the captive M2 nut. The pedestal already had the sliding nut channel, open at the top |
| `as5600_encoder_mount` | v9 | Posts unchanged at 4.5 mm; 2.7 mm clearance holes; M2.5 insert holes (3.86 mm, 3.5 mm deep) from the back face. v8 (6 mm posts) touches an LED on the board: do not use |
| `assembly_bottom_housing` | v23 | Updated to the above; 4 floor inserts removed, 4 M4 x 10 flat screws from below, 2 M2 x 10 and 2 M2 nuts on the SS-5, 4 M2.5 inserts and 4 screws on the AS5600 |

**Findings:**

- Components on the AS5600 board sit within 2.3 mm of its screw holes, so a boss for an
  insert does not fit on the board side. That is the likely reason for the self-tapping
  screws there. Inserts from the back of the mount avoid it.
- With the inserts at the back, an M2.5 x 6 screw has only 1 mm of thread. It needs
  M2.5 x 8 pan head, which is not in the OTS library. The CAD shows M2.5 x 6 as a placeholder.
- Tic bosses: the tip is 4.5 mm across and an M2 insert needs about 5.5 mm. Left as built
  until kc checks the board.

**Still to do in the CAD:** models of the two standoffs; the Pi 5 (STEP downloaded, 77 MB,
not uploaded); the Qwiic pHAT (no model); the M2.5 x 8 screw. Fusion crashed twice during
this work, each time while a script opened or closed documents.

## 8. Limit switch mount split from the deck, 2026-12-05 (late)

kc's requests, in his words:

- "is there a way to self contain a nut on the backside but still have freedom to slide up
  and down the slot?" and later "right now its very difficult to attach."
- "if were changing the deck can you make it two parts? its kind of weird to have to reprint
  the top plate if i want to change the limit switch mount design"
- "the way thos wires are being fed into the housing is kind of odd. i would like to use some
  faston tabs but theres not enough room for that to feed down. so i have to solder the two
  wires from the limit switch rightnow, not ideal."

What the agent found: the deck's nut channels were open at the back of the pedestal. They
stopped the nut turning but did not hold it, so a finger was still needed behind it. The
agent's earlier statement that the nut was already captive was wrong.

What changed in CAD (agent, no human check yet):

- **New part `limit_switch_mount` (v3).** The pedestal, with two side wings as its foot. Two
  M3 x 10 flat-head screws go down through the wings into M3 heat-set inserts in the deck.
  The M2 nuts drop into closed pockets from the top (2.5 mm thick, 4.1 mm wide): the nut
  cannot turn or fall out the back, and still slides 1.5 mm for adjustment. The M2 x 10
  screw gets the full nut and stops 0.4 mm short of the back wall.
- **Why side wings.** The turntable carrier is 0.6 mm behind the pedestal, so the foot cannot
  extend backward. A first version with the foot behind the pedestal clashed with the carrier
  and was replaced.
- **Deck (v15).** Pedestal, slots and nut channels removed. Two M3 insert holes (through the
  6 mm plate) at 40 mm spacing. The 6 mm cable hole under the switch is now a 24 x 8 mm
  window, so receptacles on the switch terminals can hang straight down through the deck.
- **Assembly (v26).** Mount, two inserts and two screws added; the switch is jointed to a
  mounting point on the mount. Timeline healthy, nothing hidden. Interference near the mount:
  only inserts in plastic and the as-found switch-to-hub contact (2.4 mm3).

Open points:

- The switch position is unchanged, but the switch moved 0.05 mm sideways (the old model
  used 4.70 mm for a 4.75 mm half spacing).
- The two M3 screws sit under the turntable hub. The mount can be changed without reprinting
  the deck, but the hub has to come off to reach the screws.
- The wire window is sized for 2.8 mm (0.110 in) receptacles. Whether kc's SS-5 has
  quick-connect or solder terminals is not confirmed (BOM B12); the BOM line C1 lists 0.187 in
  receptacles, which do not fit an SS-5.
- The deck and the mount both need printing; nothing has been printed or fitted.

Decision, kc, 2026-12-05: "sur switch the switch and open it up. i dont want a roller just
the bare button. i think thats more accuracte but needs more precise position tuning which
im ok with". The switch becomes the SS-5T (pin plunger, quick-connect tabs) with 2.8 mm
receptacles; the wire window is the one already in deck v15. The CAD model is still the
solder-terminal SS-5, which has the same body and mounting holes.

## 9. Changes, 2026-12-08

- **Lower standoffs to 8 mm hex.** kc: "i want the same hex". HWS-0004 (McMaster 95947A549,
  F-F, 8 mm hex, 40 mm) replaces HWS-0001 (6 mm hex) under the floor, matching HWS-0002 above.
  Assembly v28. Not ordered yet: the unit still has the 6 mm hex standoffs.
- **Deck to shell screws to flat heads.** kc: "why not m3 flatheads? i would prefer that".
  The five deck holes change from counterbore (6.5 x 3.5 mm) to countersink (6.6 mm x 90°),
  `base_deck` v17. The screws change from M3 x 10 button head (HWB-0012) to M3 x 10 flat head
  (HWB-0007), which ends at 48 mm and engages the full shell insert (48.2 to 52 mm).
  Assembly v29. The printed deck on the unit still has counterbores: a flat head does not
  seat in them, so the unit keeps button heads until the deck is reprinted.
- **Pi powered through the Qwiic pHAT.** kc fitted a replacement Qwiic pHAT v2.0 and powers
  the Pi from the SD-15 through it, with no separate USB-C supply (kc: "we use the pihat and
  get rid of the shim and need for the external 5v"). `bringup.py --only pi,encoder` on
  2026-12-08 passed: no under-voltage alarm at the time of the test, encoder AGC 38, magnitude 2099,
  no noise at rest. Not yet checked on this supply: under-voltage at boot or with the motor
  running (the first bring-up on the SD-15 had one at boot), and the Pi 5's 600 mA USB limit
  on a supply it cannot identify as 5 A. Run the full bring-up and load test on it before
  the SD-15 (3 A) is accepted for the build.
- **Panel: no USB-C service port.** kc: "lets drop both usb-c service ports". The port went to
  a Pi USB-A port, which can neither power the Pi nor give a laptop a login. The backup way in
  when the network is down is a laptop cable to the panel RJ45, with a fixed second address
  on the Pi's Ethernet (to be set up and tested with kc at the unit). The shell is to be
  reprinted: drop the USB-C cutout, and fix the as-found clashes (RJ45 coupler, rocker, DC
  jack). kc thinks the rocker CAD model is wrong; check it before the reprint.
- **Open: make the base smaller** (kc, 2026-12-08: "theres a tone of empty space"). kc's
  view: the outer mounting holes, set by the extrusion frame, are the only fixed spacing, and
  they can sit on a larger flange or ears while the body shrinks. Not decided. kc, 2026-12-08:
  the height cannot change (80 mm standoff stack stays, so the OTS order is not affected);
  footprint study waits until Fusion is free.

## 10. 225 mm base, 2026-12-09

Agent's summary of the redesign, worked through with kc in one session. Fusion versions:
`base_deck` v19, `base_shell` v21, `base_floor` v22, `assembly_bottom_housing` v34.

- **Footprint:** 225 mm round shell with a flat front for the panel, printed in PETG. The
  front panel is one row: rocker at x -38, DC jack at 0, RJ45 at +38.
- **Floor:** a 232 mm square plate with R10 corners instead of four ears, M6 flat heads at
  the four frame holes (±90, ±104). The frame interface was checked against the original
  Dynamixel-era bottom housing and has not changed. kc to confirm the M6 x 15 thread length
  below the floor (8.5 mm, against about 5 mm before) against the frame.
- **Standoffs (kc, 2026-12-09: "go with option 1 please"):** three stacks at (0, 66) and
  (±32, -58). Each stack is HWS-0005 (35 mm M-F) under HWS-0002 (40 mm M-F), the lower stud in
  an M4 heat-set insert in a 5 mm raised floor pad, with HWB-0018 M4 x 15 deck screws.
  HWS-0004 drops out.
- **Ribs vs standoffs (kc, 2026-12-09: "yes 3 standoffs no ribs"),** in answer to "Keep 3
  standoffs with no ribs?" after the study in `analysis/base_225_fea/study_ribs_vs_standoffs/`.
  Seat sag at 20 kg: 0.32 mm with the three standoffs, 0.54 mm with nothing under the deck,
  0.37 mm with full-span ribs and a hub ring. The standoffs carry about half the load in
  aluminium, which does not creep. The rib features in `base_deck` v19 are suppressed, not
  deleted; delete them before the deck is released.
- **Layout (kc, 2026-12-09):** for room to route wires near the panel, the Pi 5 moved 7 mm
  back and 4 mm out, the SD-15 4 mm back (6 mm put its corner on a standoff pad), and the Tic
  is rotated 45 deg CCW (`tic_angle`) and 6.5 mm back, so its terminal blocks face open space
  and its USB end faces the Pi. The Tic's USB connector is not modelled: check the cable bend
  room on the printed floor.
- **Print the deck dense** (100 % infill, or 6 or more top and bottom layers with 50 % or more
  infill): the FEA assumes a solid deck, and a sparse one bends noticeably more.
- **To measure on the first unit:** hub height with a dial indicator, tower loaded, at day 0,
  day 1, week 1 and month 1 (creep); Pi, motor and carrier temperatures after an hour closed.

### 10.1 Radial bearing 6809-2Z in place of the 6807 (2026-12-09)

kc damaged the 6807 and asked for a larger bearing so the four gearbox M4 screws under it can
be reached: they sit on a 35 mm circle, the 6807 bore is 35 mm, and its inner ring covered half
of each 8 mm head. Options put to kc: A 6809-2Z (45 x 58 x 7), B 6810-2Z (50 x 65 x 7), C keep
the 6807 fixed to the hub. **Decision (kc): "A go".**

- HWM-0006, McMaster 6656K225 (library PR #38); model in Fusion `OTS library/HWM`.
- `turntable_hub` v8: `bearing_bore` = 45 mm, journal `bearing_bore/2 - journal_clearance/2`
  (0.05 mm slip, bearing stays in the carrier); shoulder above the inner ring r 24.
- `turntable_carrier` v6: `bearing_od` = 58 mm, `seat_clearance` = 0.15 mm (agent-proposed:
  the 6807 seat cut at size had to be sanded; adjust to the printer); relief r 29.5; shoulder
  bore r 26.5 so only the outer ring is held and the M4 heads (to r 21.5) pass through the bore.
  Wall to the M4 insert holes 5.7 mm; thrust washer still supported from r 29.5.
- `assembly_bottom_housing` v38: bearing swapped, joint re-made, no new interference.
  `assembly_plate_resort_v3` v3 points to it.
- Not checked: the FEA was not re-run with the larger hub and carrier.
- Base v35 was a recovered copy saved with a stray LSN-A-0002 board; v34 was promoted (v36).

### 10.2 Hub disc, tray fasteners, tray check (2026-12-09)

- kc: "the hub can be slightly bigger so that the din rail actually rests entirely on the hub".
  The rail feet reach r 66.2 mm, so the 130 mm disc left them overhanging. `turntable_hub` v9:
  new user parameter `hub_od` = 140 mm drives the disc. `assembly_bottom_housing` v39 has no
  new interference.
- kc: "we should still install all standoffs because we want to be able to freely swap the
  trays". `Tower 600 mm 40 plates` v5 fills all 10 holes of each of the 8 tray stacks:
  80 each of 93590A106 coupling nut, HWB-0028 M6x10 flat and HWB-0032 M6x10 button (was 32).
  Each set is jointed to its hole, the same way as the existing sets.
- `assembly_plate_resort_v3` v4 uses base v39 and tower v5. The lowest tray is at z 119.7.
  The highest static base part is the Oldham disc at z 87.3, and the hub top is at z 98.5.
  The trays interfere with nothing.
- Tray stiffness, FEA (`analysis/tower_tray_fea/`, MAPDL, 18 k quadratic tets at 3 mm, solid PETG
  E = 2000 MPa, held at the two M6 holes on the back face, 10 N spread over the plate
  footprint; 42 s, lowest free RAM 1.1 GB): the front edge drops 0.57 mm at 10 N, nearly the
  same across the width (0.56 mm at the centre). The tray tilts forward as a whole, about 0.34 deg,
  because the 4 mm spine bends around the two screws; the shelf itself bends little. Peak stress
  2.4 MPa at the top hole. Linear, so per plate: 0.1 kg about 0.06 mm, 0.35 kg deep-well about
  0.2 mm. Real infill and PETG creep make it larger, perhaps 2 to 3 times. The agent's first
  hand estimate (0.05 mm) was wrong: it treated the walls as fixed and missed the spine.
  Stiffer options if wanted: thicker spine, side walls carried further forward, or ribs.
- The tray has no fillets. The only edge treatment is the lip chamfer. The shelf-to-wall and
  shelf-to-spine inside corners are sharp, which is where the cantilever moment peaks.
  `Gusset cut sketch` is not fully constrained.
- Shelf top to the next shelf's underside is 46 mm: SBS plates at 14.4 mm fit. A deep-well
  plate of about 44 mm does not leave room to lift it over the 3 mm lip.
- The OTS model HWB-0028 holds two overlapping bodies (Screw 1, Screw 2). It shows up as 80
  self-interferences in the tower. This is a library model defect and was not fixed here.

### 10.3 Oldham coupling play (2026-12-09)

- kc: "there is some backlash for the oldham coupling im not sure i like it", and asked whether
  the bearing, which sits flush with the top surface, needed to go deeper.
- Bearing: the flush position is correct. The 6809 pocket is 7 mm deep and the bearing is 7 mm
  wide. The hub height is set by the thrust stack, with a 0.5 mm gap above the inner ring.
- Cause found in the CAD: the printed tongue on `turntable_hub` was full width only from
  z 87.9 to 85.7, with a 1 mm chamfer below that. It gripped the disc's 3.7 mm deep slot over
  only 1.6 mm. The width fit (7.88 mm tongue in a 7.92 mm slot, `oldham_fit` 0.02 mm a side)
  is tighter than a print holds, so the real play is set by the print.
- Change, kc "Yes, lengthen it": `turntable_hub` v10, with new parameter `oldham_tongue_len`
  = 3.9 mm (was 3.2) and the lead-in chamfer at 0.3 mm (was 1). The tongue is now full width
  from z 84.3 to 87.9, so it engages 3.0 mm, and its tip is 0.35 mm above the slot floor. No
  interference. Base v40 and top v5 use it.
- Not checked: the gearbox's own backlash (HG100 spec not found). The encoder is on the motor
  shaft and sees neither the gearbox play nor the coupling play.
- Software option, not done: end every move in the same direction (overshoot and come back),
  and keep the motor energized while the robot works at the tower.
- Tray decision (kc, 2026-12-09): "0.34 deg doesnt sound awful"; the tray stays as is. Constraint
  for any later tray redesign, from kc: "any stiffer and more material added underneath limits how
  much room there is to put a tray underneath", so stiffening must not add depth below the shelf.

### 10.4 Tower tipping and a hub hold-down (2026-12-09)

- kc: "if someone knocks into it i think theres a good chance this thing just falls over".
  Nothing holds the hub down; it rests on the thrust stack. A tower of about 600 mm tips over the
  thrust bearing edge (r 39 mm) at a push at the top of about 6 % of its weight (estimate).
- kc: "for the current build of the 80 storage solution, i have a top bearing so it wont come
  off. but for other designs im not sure becuase shorter ones should just be freestanding".
  Superseded below: kc wants the hold-down for the first build.
- Concept for freestanding variants (sketched, not modelled): a retaining ring under the 6809
  inner race (r 15-25.5, about z 66-70.5, 4 x M3 into heat-set inserts in the 8.5 mm hub
  journal wall, 0.2 mm gap so it does not preload the bearing), and a 1.5 mm cover ring over
  the outer race, held by 4 x M2.5 into the carrier. The carrier's thrust-washer face drops from
  z 79.5 to 78 to make room, so the stack height is unchanged. The ring clears the gearbox M4
  heads by about 3 mm and the carrier pocket wall by 1 mm. Open: the hub, bearing and ring go
  in as one unit, so the bearing seat must be a slip fit; and a hard knock still loads printed
  parts in tilt.
- kc, 2026-12-09: "i still want this option? the first build will actually be freestanding with the
  3m one i think". A retainer under the inner race and a cover over the outer race were
  modelled first (hub v11, carrier v7, base v41) and then dropped: drawing the exploded view
  showed they cannot be assembled. The cover screws end up under the thrust stack and the hub
  disc, and the retainer screws can only be driven from inside the carrier. They also stopped the
  hub dropping in. Hub v12 and carrier v8 restore v10 and v6. The two designs are in
  `v3/base/Obsolete`, named `OBSOLETE ...` (never released).
- kc: "remember i still need to be able to pretty much drop this thing in", then "Yes, model the
  ring". Modelled:
  - New `hub_lip_ring_half` v1 (sizes below were changed in v2), used twice: a 180 deg L-section ring. Wall d 142-150 from the
    deck up, 1 mm clear of the 140 mm hub disc. Lip from d 135, 2.5 mm thick, 0.3 mm over the hub
    disc top (`lip_gap`), 1.3 mm clear of the DIN rail feet. Flange d 150-168, 3 mm, on the deck,
    3 x HWB-0006 (M3 x 6 flat head) per half. Parameters `lip_ring_*`, `hub_top_h`, `lip_gap`,
    `lip_t`.
  - The ring is split because a one-piece ring cannot pass over the disc: the lip overlaps it.
    Each half slides in from the side at lip height, after the hub is in; the tower can stay on.
  - `base_deck` v20: 6 x HWN-0008 holes (5.23 mm, through) at r 80 (`lip_ring_screw_r`),
    30 deg + n x 60, so the split lines are at 0 and 180 deg.
  - `assembly_bottom_housing` v43, `assembly_plate_resort_v3` v7. No interference from the ring,
    its screws or inserts.
- Load path: a knock lifts the hub until its disc rim hits the lip, and the deck takes it at r 70
  instead of the bearing and carrier at r 25. In normal running nothing touches.
- Not checked: the lip only overlaps the flat top of the disc by 0.5 mm (r 67.5-68); outside r 68
  the disc has a 2 mm edge break, so on a hard lift the lip bears on that edge. Strength of a
  4 mm printed wall 43 mm tall is not estimated. The ring also covers the pinch point at the
  disc rim (RISK-004): check this when the risk file is next reviewed.
- kc, 2026-12-09: "how much of a gap is there between the din rail and the lip ring we need some
  tolerance there". It was 1.3 mm radial. The lip cannot simply open up: the hub disc's flat top
  ends 2 mm inside its rim (edge fillet). So `hub_od` 140 -> 146 (`turntable_hub` v13), lip ID
  135 -> 139, wall ID 142 -> 148, flange OD 168 -> 180, screws r 80 -> 83 (`hub_lip_ring_half` v2,
  `base_deck` v21). Measured in `assembly_plate_resort_v3` v8: lip to DIN rails 3.3 mm, lip over
  the flat top of the disc 1.5 mm, ring to hub 0.3 mm. Base v44.
- kc: "the outer lip should just be optional ... for my big configuration 80 one, i wont need it".
  Proposed: the deck always has the 6 inserts; the ring is fitted or not per build, and nothing
  else depends on it. Decision open.
- Seen in the same check, not caused by this change: the hub's `home_cam` overlaps the SS-5 lever
  by 2.4 mm3 at the modelled position, and the hub touches a 4844N111 gusset (the part being
  replaced).
- Gusset (kc, 2026-12-09): "repalce with this gusset" (McMaster 4844N124). New OTS part HWX-0006,
  supplier simplified STEP in `OTS library/HWX`, bracket black, screws and T-nuts silver. In
  `Tower 600 mm 40 plates` v6 the four 4844N111 gussets are replaced, each jointed to the spine end
  face with its back faces on the same planes as before (bracket 25 mm tall, 22 mm wide, centred on
  the slot). The model's spine-side T-nut overlaps the slot lips (64.6 mm3): the supplier model
  shows the nut higher than it sits when tightened.
- Checked in `assembly_plate_resort_v3` v10 (tower v6, base v44): each gusset's bottom-leg hole is
  on a hub HWN-0011 insert, as before, and the kit's button head screw reaches 6 mm into it. The
  bottom-leg T-nut is not used on this build (the screw goes into the insert); in the model it
  sits inside the hub. `RG_tower` was rebuilt after the swap (it held the removed gussets).
- **Where the ring is fitted (2026-12-17):** on freestanding builds only. The 80-plate tower is held
  by its own top bearing and does not need it (kc, above). The deck always has the 6 inserts.
- **Halves screwed together, lip thicker (2026-12-17, B001).** kc: "I would like to be able to
  screw in the lip ring half. Ideally just this part gets changed but anything we can do to make
  this more secure would be nice." Only `PST-0009 Hub lip ring half` changed, v2 to v3 (the PN
  design; the versions in section 11 are the earlier file's):
  - A tab on each end of each half, outside the wall at flange level: r 76 to 90 (into the wall,
    so it is not a thin tangent attachment), 12 mm tall above the flange (`split_tab_h`), 2 mm
    fillets to the wall. One M3 x 10 flat head (HWB-0007) crosses each split line, tangentially,
    at r 84, 9 mm above the deck (`split_screw_r`, `split_screw_z`), into an M3 heat-set insert
    (HWN-0008) in the other half's tab: insert hole 5.2324 x 7 mm, flat bottom, opening on the
    split face (`split_insert_hole_d`, `split_insert_hole_depth`); the insert side tab is 9 mm
    long (`split_tab_insert_len`), the head side 5 mm with a 6.9 mm 90 deg countersink
    (`split_tab_head_len`). The screw reaches 5.45 mm past the split: the whole 3.81 mm insert,
    and 1.6 mm spare in the hole. Boss around the insert 12 x 12 mm, twice the 5.59 mm insert OD.
  - Each half has the insert at one end and the screw head at the other, so the two halves are
    still one design, the second turned 180 deg. Both still slide in from the side over the hub
    rim after the hub is in, with the tower on: the tabs are outside the wall and end at the
    split line, so the second half's tab meets the first's face to face. The driver reaches each
    split screw along the split line over the flange; nothing is there within 35 mm (checked in
    the top assembly).
  - Lip 2.5 to 4 mm (`lip_t`), upward: lip top from 43.3 to 44.8 mm above the deck; the 0.3 mm gap
    to the hub disc is unchanged. Checked through a full turn: the lowest rotating parts over the
    lip band (r 69.2 to 78.5) are the rail coupling nuts at 66.4 mm and the trays at 69 mm, so
    21.6 mm stays clear.
  - Deck screws M3 x 6 to M3 x 10 flat head (HWB-0007), as the deck is unchanged: the deck is 6 mm
    thick at r 83 and the insert 3.81 mm long, so the 6 mm screw engaged about 3 mm and the 10 mm
    one takes the whole insert. Its tip ends 1.45 mm below the deck underside; nothing is within
    37 mm below the six holes. One screw size for the whole ring (8 per unit).
  - Print: flange on the bed, as before. The split holes are horizontal: the 5.23 mm insert hole
    and the 3.4 mm clearance hole print with a slight droop at the top (the iron and the screw
    clear it); the countersink overhang is 45 deg. No supports.
  - In `PST-A-0001 Plate Resort` v6: ring v3, 8 HWB-0007 and 2 HWN-0008, all jointed. Interference
    around the ring: the insert press fits and the screw heads' seating in their countersinks
    (1.6 mm3) only; no contact with the hub, rails or brackets.
  - More overlap on the disc would need the hub changed (not done). Now the lip covers the flat
    top of the disc by 1.5 mm (r 69.5 to 71); outside that the disc has its 2 mm edge break, so on
    a hard lift the lip bears on the rounded edge. The lip cannot move inward instead: the DIN rails
    stand 3.3 mm inside it, the clearance kc asked for. A hub change would gain it: a 0.5 mm edge
    break on the disc instead of 2 mm doubles the flat bearing to 3 mm, and a 3 mm larger disc (with
    the ring wall moved out to match) would give 4.5 mm. Not checked: the ring's strength under a
    knock (not calculated).
- **Stiffer ring, one-band window (2026-12-17, later, B001).** kc: "Can you make it more rigid? Holes
  stay the same but other ring add more rigidity." Then, on the window: "No, let's reprint this not
  with two lines, but one thick line, where it can be touching. That's both easier to print and
  easier to read. We could even do a second colour with AMS." `PST-0009` v3 to v4:
  - Wall 4 to 4.5 mm, outward only (inward is the hub disc gap). Not 5 mm: a 1/4 in bit holder
    on the deck screws (r 83) would then clear the wall by only 0.35 mm; at 4.5 mm it clears 0.85 mm.
    `split_screw_r` is now fixed at 84 mm instead of following the wall, so no hole moved.
  - A rim on the lip top, r 75 to 78.5, 6 mm tall (`lip_rim_w`, `lip_rim_h`): the lip and wall now
    form an L with a flange at each end, which is what stiffens the long thin arc. Lip top 50.8 mm
    above the deck; 15.6 mm clear of the lowest rotating part (coupling nuts at 66.4 mm).
  - Four gussets between the flange and the wall, 3 mm thick, 20 mm tall, out to 1 mm inside the
    flange edge, at 45, 75, 105 and 135 deg from the split (`gusset_h`, `gusset_t`,
    `gusset_start_angle`, `gusset_pitch`): 15 deg from each deck screw and clear of the split screw's
    driver path along the split line. No root fillets yet.
  - Window: the two 1 mm lines are replaced by one band, `reference_window_gap` wide (2.11 mm, same
    formula and limits), r 69 to 75, pocketed 0.6 mm and filled by a separate body,
    `Reference band inlay`, for a second filament. A column passes while the visible hub mark lies
    within the band; its edge touching the band edge is exactly REQ-001's 1 mm at the plate. Making
    "touching the line" itself the pass rule does not work: with a 1 mm hub mark the line would be
    0.1 mm wide. To tighten the check, lower `position_tolerance` (0.75 mm gives a 1.83 mm band).
  - Holes checked unchanged (deck countersinks at r 83, 30/90/150 deg; split holes at x +/-84, z 9).
    Top `PST-A-0001` v7: interference unchanged (insert press fits and head seating only); the rim,
    gussets and inlay touch nothing. Still not checked: strength (not calculated).
- **B001, 2026-12-21 (RL-B001-T01).** kc: "It's the tray that touches the top of the lip. It needs to be lowered
  ever so slightly. I don't see what it actually does anyway, that upper extrude." Then: "How about just make
  it 2 mm high and we're good, if it helps with stiffness." The upper extrude is the stiffening rim; it has no
  other function. `lip_rim_h` 6 to 2 mm (`PST-0009` v7; v5 had 3 mm, v6 none): ring top 50.8 to 46.8 mm above
  the deck, 2 mm above the reference band. The 4 mm lip over the hub disc, the wall, the gussets, the holes and
  the band are unchanged. Stiffness with the lower rim is not calculated.
  - Top `PST-A-0001` v10: no interference at the ring; the nearest moving part is a DIN rail, 3.3 mm from
    the lip. The model has the lowest tray 26.6 mm above the ring top, so it does not show the contact.
  - Why (read from the B001 photos, not confirmed by kc): on the unit the lowest tray stack hangs from the
    rail's first slot; the model has it one slot (25 mm) higher. First slot, nut at the top end: tray bottom
    48.4 mm above the deck, 2.4 mm into the v4 ring (kc: "2-3 mm") and 1.6 mm clear of the v7 ring.
    Open: make the tower model match the unit, or move the stack up a slot on the unit.

## 11. G2 design changes, 2026-12-10

- **Alignment marks (REQ-013):** `PST-0001 Turntable hub` v15 has 24 radial marks on the top face,
  15 deg apart (1 mm wide, 0.6 mm deep, from r 63 mm to the edge), and a longer home mark at
  90 deg (from r 54 mm). `PST-0009 Hub lip ring half` v3 has a matching mark on the lip top at
  90 deg; both halves are the same design, so there are two reference marks 180 deg apart. The
  part of each hub mark that shows is r 63 to 69.5 mm (the lip covers the rest). Parameters:
  `alignment_mark_count`, `alignment_mark_depth`.
- **Reference window (REQ-013, REQ-001):** `PST-0009` v4 replaces the single lip mark with a
  go/no-go window: two 1 mm lines, 6 mm long (r 69 to 75), 0.6 mm deep, with a 2.11 mm clear gap
  between them. The gap is the 1 mm hub mark plus REQ-001's tolerance on each side, scaled from the
  plate (seat centre 124 mm from the axis, the larger of 121 to 124 mm in the tower CAD) to r 69:
  `reference_window_gap = alignment_mark_w + 2 * window_check_r * position_tolerance /
  plate_centre_radius` (about +/-0.46 deg). A column passes when a gap shows on both sides of the hub
  mark. It checks the hub angle only; REQ-001's measured test still covers tray flex and column
  fit. A 6-column tower with a different plate radius changes `plate_centre_radius`.
- **Inside temperature (REQ-006, RISK-003):** the BME280 board (ECM-0001) sits on the floor
  (`PST-0005` v26), between the motor and the panel-side standoff, sensor side up (kc 2026-12-11:
  moved for easier assembly; it was under the deck, deck v22 to v23). Two M3 heat-set bosses, 9 mm across, 4 mm tall (to the Pi boss step),
  5.23 x 7 mm holes, 1.5 mm base fillets, on the board's diagonal H1/H2 holes (20.32 mm square,
  SparkFun board file); pattern centre on the floor's y axis, 40 mm from the centre. Board 6 mm
  from the motor and 6 mm from the standoff pad; about 40 mm from the AS5600, so the 100 mm Qwiic
  cable reaches. 2 HWN-0008 and 2 HWB-0011 M3 x 6 button heads from above. It now reads the air
  at floor level, which is cooler than under the deck: the REQ-006 test reading is less
  conservative. Deck v24 has the bosses removed. Base v56.
- **Pi 5 moved 8 mm toward the centre** (kc 2026-12-11), floor v26 (pattern 38.5 to 30.5 mm from
  the floor centre), so a 90 deg USB adapter can stay plugged in and be reached with the case
  open. Board edge now 5.8 mm from the motor and 3.5 mm from the Tic board, at the same height.
- **Thermal protector (REQ-014):** no printed part. Held flat on the motor case with a cable tie
  and Kapton tape; leads to the 12 V feed of the motor controller with the E-stop loop.
- **E-stop socket (REQ-012):** `PST-0004 Base shell` v23 has a 15.4 mm hole at x -17, z 64 (panel
  wall right of the RJ45 coupler, above the jack), 1 mm x 45 deg chamfer outside for the socket's
  O-ring, and a 28 mm x 2 mm pocket inside so the panel is 3 mm (Phoenix PG9 drawing: hole 15.3
  +0.1, panel 2 to 3 mm). Model ECJ-0006 is Phoenix's STEP, jointed flange to the hole in
  `PST-A-0002` v47.
- **Base assembly** `PST-A-0002 Base` v45 updated to these versions (v47 with the window and the
  E-stop socket). Interference check: only the
  intended overlaps (heat-set inserts, screws into the SD-15, panel parts in their cutouts) and
  the known home cam vs SS-5 (2.4 mm3).
- **Open, waiting on files:**
  - Home cam vs SS-5T: done 2026-12-10, see section 14.
  - Oldham coupling: in the model the gearbox shaft end reaches about 2 mm into the coupling
    disc's tongue. Check on the unit how far the clamp hub sits on the shaft.
  - RJ45 coupler model overlaps the shell wall by 687 mm3: check its cutout against the model.
- **Deck ribs:** the suppressed rib features (unhealthy, kept from the 2026-12-09 study) are still
  in `PST-0003`; delete them before the deck is released.

## 12. Assembly split: the tower is built on the hub, 2026-12-10

- **Order of build:** the tower is assembled on its turntable hub, then dropped onto the base,
  then the hub lip ring halves are screwed down over the hub rim. The CAD follows that order:
  - `PST-A-0003 Tower` v9: `PST-0001 Turntable hub` is the grounded part, with its 8 M6 inserts.
    The spine's four corner gussets sit on four of the hub inserts (the other four are spare).
  - `PST-A-0002 Base` v48: carrier and its screws, 6809 bearing, thrust washers and needle
    bearing, Oldham hub and disc, deck with the M3 inserts for the lip ring. The hub, its
    inserts and the lip rings are no longer in the base. Nothing screws the hub to the carrier;
    it sits on the upper thrust washer and its tongue drives the Oldham disc.
  - `PST-A-0001 Plate Resort` v12: base, tower (hub seated on the upper thrust washer, rigid
    joint), the two lip ring halves and their six M3 x 6 flat heads.
- **Tray screws:** every rail hole keeps its M6 x 10 button head and coupling nut (80 each). The
  M6 x 10 flat heads from the trays into the coupling nuts are cut to the top, middle (5th of 10)
  and bottom hole of each five-tray part on each rail: 24 in place of 80.
- **Threadlocker:** Loctite 243 (HWA-0001, ghost design) on each button head into its coupling
  nut, so the nut does not loosen on the rail. Not on the tray flat heads.

## 13. Tray gusset clears a plate with lid, 2026-12-10

- **Problem:** the support gusset under each tray was a quarter-ellipse 31 mm deep that ran from
  the tray floor below up to the tray above. A plate taller than about 16 mm (most plates with a
  lid) hit it at the plate's back edge, 2 mm in front of the spine.
- **Change (`PST-0007 Well plate tray stack` v4; configuration `5 trays` v7):**
  - new user parameters `plate_clear_h` = 25 mm and `gusset_depth` = 46 mm;
  - the gusset now starts `plate_clear_h` above each tray floor at the spine face and reaches
    `gusset_depth` out, tangent to the underside of the tray above;
  - side wall depth = `gusset_depth` + 4 mm;
  - `Gusset cut sketch` redrawn and fully constrained;
  - `Lip chamfer` had lost one edge (back inner edge, right half); re-selected.
- **Clearance above the tray floor** (checked on the solid at the gusset): 29 mm at 1 mm from the
  spine, 31 mm at the plate's back edge, 38 mm at 10 mm, 46 mm from 45 mm out. A plate with lid
  up to 25 mm tall clears it, including the 3 mm lift over the lip.
- **Pocket left as is** (128.0 x 85.5 mm, chamfered lip): kc confirmed plates drop in neatly.
- **Open:** the tray FEA behind REQ-008 (0.57 mm at 10 N) was run on the old gusset. The new
  gusset is shallower at the spine (21 mm high, was 46 mm), so the tray may droop more; re-run the
  FEA before REQ-008 is verified. The tower still references `5 trays` v6 until its references
  are updated.
- **Tray FEA re-run on v4, 2026-12-10** (same setup as the first run: one tray unit cut from the
  stack, MAPDL, 17.6 k quadratic tets at 3 mm, solid PETG E = 2000 MPa, both M6 holes of the unit
  held, 10 N over the plate footprint; `step/PST-0007 v4 5 trays.step`, results in
  `results/result_tray_v4.txt` and `results/tray_v4_*.png`):
  - front edge drops 0.81 mm at 10 N (was 0.57 mm with the old gusset), 0.80 mm at the centre;
  - peak stress 4.1 MPa (was 2.4) at the gusset root on the spine, about 30 mm above the floor.
  - The shorter gusset costs about 40 % in stiffness. Solid PETG is still under REQ-008's 1 mm,
    but with real infill and creep (2 to 3 times) it would not be.
  - Not modelled: only 3 of the 10 holes per five-tray part now carry a tray screw (section 12),
    and the spine bearing on the rail between screws. The single-unit model holds every unit at
    both holes, so it flatters the trays between screws.
- **Material (kc, 2026-12-10): the trays are printed in PLA.** The PETG in the FEA was carried
  over from the base, which is PETG because of the heat inside it. The trays sit in the tower at
  room temperature. PLA is stiffer (printed, about 3 to 3.5 GPa against about 2 GPa for PETG;
  typical values, not measured). The model is linear, so the v4 result scales to about 0.46 to
  0.54 mm at 10 N in PLA (old gusset: about 0.33 to 0.38 mm). Watch: PLA softens from about
  50 to 60 C (keep the tower out of incubators and warm spots), and it cracks more readily (do
  not over-torque the M6 flat heads in their countersinks).
- **Five-tray stack FEA, PLA, 2026-12-10** (`make_stack_cases.py`, `case_stack.tpl`,
  `run_stack.py`; results `results/result_stack_A.txt`, `_B.txt`, `stack_*.png`). The whole
  `PST-0007` v4 stack, solid PLA E = 3000 MPa (low end of printed PLA), 10 N on every tray. The mesh
  is 3.7 mm (59 k quadratic tets, 119 k nodes), because the student MAPDL licence allows 128 k nodes. On
  the single unit, 3.7 mm gives 0.83 mm against 0.81 mm at 3 mm (PETG), so the mesh is good to about 3 %.
  - Case A, held only at the 3 holes with a tray screw: front edge drops 0.32 to 0.36 mm on trays
    1 to 4 and 0.55 mm on tray 5 (the top tray of the part).
  - Case B, A plus the other 7 coupling-nut faces stopping the spine front-to-back: 0.31 to 0.34 mm
    on trays 1 to 4, 0.54 mm on tray 5.
  - A and B differ by under 7 %: the spine carries the load between screws, so cutting the tray
    screws to 3 per part costs almost no stiffness.
  - Trays 1 to 4 are stiffer than the single-unit model because the spine continues above them.
    The top tray has no spine above it and behaves like the single unit; it is the weakest tray.
  - Peak stress 5.4 MPa at the top screw hole. PLA strength is about ten times that.
  - Against REQ-008 (1 mm): 0.55 mm at 10 N for the top tray, solid. A real plate (0.1 to 0.35 kg)
    gives about 0.05 to 0.2 mm. The full 10 N with a 2 to 3 times allowance for infill and creep
    gives 1.1 to 1.7 mm on the top tray only. If that matters, carry the spine a few mm above the
    top tray or add a rib over it. kc decided to leave the top tray as it is (2026-12-10).

## 14. G2 decisions, 2026-12-10 (evening)

kc's answers to the open G2 points:
- **Inlet fuse:** dropped (kc, 2026-12-10, late). A short in the 12 V wiring is limited by the
  wall adapter, which must be a certified limited power source (checked at inspection, REQ-014);
  the controller, thermal protector and E-stop cover a stall. Was a 2 A slow-blow inline fuse.
- **Qwiic cable:** the 100 mm cable (ECW-0001) is long enough; the 200 mm line is dropped.
- **Patch cable:** kc has one; a short Mouser patch cable goes on the BOM anyway.
- **Terminals and connectors:** picked by the agent. The DC-DC converter takes insulated fork
  (spade) terminals, kc's preference; the unit has ring terminals on it now.
- **12 V adapter (ECP-0004, was ECP-0003):** 2026-12-11, changed to the MEAN WELL GST36U12-P1J,
  whose datasheet states it passes LPS (UL62368-1). The Same Sky SWI36-12-N-P5 was dropped because
  no LPS or Class 2 rating could be confirmed for it. REQ-014's inspection still reads the label.
- **Second Qwiic cable:** 2026-12-11, ECW-0001 goes from 1 to 2: one from the pHAT to the AS5600
  board, one from the AS5600 board to the BME280.
- **Gusset hardware:** the screws and T-nuts that come with the gusset kits are not used. The BOM
  lists our own M6 screws and T-nuts, so every screw is a BOM line.
- **Temperature:** no thermocouple. REQ-006 uses the BME280 inside the base. REQ-014's stall test
  asks for the motor case and printed-part temperatures; the BME280 reads the air, not the case.
- **RJ45 coupler:** no clash with the shell on the unit; the overlap in the CAD is the model.
- **Front panel:** the DC barrel jack sits directly in front of a standoff. Rearrange the four
  panel parts in one line: E-stop socket beside the RJ45 coupler, barrel jack beside the rocker
  switch, rocker turned 90 degrees for room. Done in PST-0004 v24: all four at z 40.6 mm on the
  shell, 28 mm apart (RJ45 +40, E-stop +12, barrel jack -12, rocker -40, vertical); the jack now
  clears the standoff. Base assembly v49: panel joints follow, rocker joint at 90 deg.
  Interference: the rocker's snap clips in the wall (modelled free, smaller than before the turn),
  a thin ring of the E-stop thread in its hole, and the RJ45 model overlap above.
- **SS-5T model:** kc downloaded the supplier model (TraceParts, SS-5T, quick-connect tabs). It
  replaces the solder-terminal stand-in in ECX-0002 (v2); frame, holes and plunger match the old
  model, the tabs reach 4.2 mm further down and touch nothing. The home cam shows no overlap with
  it in the v49 check (the stand-in overlapped 2.4 mm3); plunger travel at home is not checked in
  CAD and is checked on the unit.
- **Home offset:** set once per build by eye: home, jog until the home mark is centred in the
  window, save the offset (REQ-013).
- **Tic mounting:** the two M2 holes on the Tic have parts within about 2 mm (the terminal block
  at one, the header at the other), too close for a 5.5 mm heat-set insert boss. The 4.5 mm
  printed bosses stay; the holes are tapped M2 and take M2 x 6 socket heads (HWB-0001; changed
  from M2 x 10 by kc, 2026-12-10, night). This
  departs from the heat-set insert rule for printed parts, by kc's decision (2026-12-10).
- **Tic current limit:** set in software and adjustable at any time over USB; 0.7 A proposed,
  tuned at the first build.
- **REQ-014 temperature test:** no stall test and no contact thermometer (kc, 2026-12-10). The
  test is the normal duty cycle run continuously for 4 h, base closed, with the internal air
  temperature from the BME280 logged; pass at or below 40 deg C, levelled off. The motor is energized while the
  robot works at the tower and released when idle (kc, 2026-12-10); the run keeps it energized
  throughout, and the Tic holds the set current whether the motor turns, holds or is
  stalled, so this run heats the motor about as much as a stall does. The 40 deg C air limit is an
  agent estimate, set low because the air reads below the motor case; the thermal protector
  (opens at 70 deg C) stays as the backstop. Confirmed or revised at the G3 review.
- **12 V adapter:** kc supplies a 12 V 3 A adapter for the first build; ECP-0003 stays the BOM part.

## 15. G2 decisions, 2026-12-10 (night)

- **Colours:** the tray stack (PST-0007) prints black; the tower rail is black anodized. The
  black rail is its own part, HWX-0007 (McMaster 4633N13), not a recolour of HWX-0001.
- **Rail on the hub:** the rail now sits directly on the hub top, jointed to the hub centre, with
  no bottom end cap. It floated 6 mm above the hub in the earlier CAD (tower v10); fixed in v11.
- **Extended corner brackets:** four HWX-0008 (McMaster 4844N122, black, 2 holes per leg, 4 mm
  legs) replace the HWX-0006 gussets. Each base leg takes two M6 x 10 button heads (HWB-0032)
  into the hub's M6 inserts at 25 and 50 mm from the centre; each upright leg takes two HWB-0032
  into HWN-0014 T-nuts in the rail, holes 12.5 and 37.5 mm above the hub. The bracket's own
  hardware is not used. Tower v14.
- **Three rail adapters:** a third PST-0008 at z 348.9 mm, midway between the two, with the same
  4 inserts, spacers and HWB-0033 rail screws as the others. No interference with the trays.
- **Interference, tower v14:** only the heat-set insert press fits and the screw-in-insert thread
  overlap.
- **T-nuts:** eight HWN-0014 (McMaster 5278N52 supplier model) sit in the rail under the bracket
  upright holes: flange on the 2.1 mm slot lip, shoulder in the slot opening, long side along the
  rail. The M6 x 10 screws pass the 4 mm leg and engage the full 4.5 mm nut. No interference.
  Tower v17.
- **Part Number properties:** set on HWX-0002, HWX-0004, HWX-0007, HWN-0013, HWS-0003 and
  PST-0008 and HWN-0014; every component in the tower now has its PN.
- **SD card:** ECX-0001, any card of 16 GB or more; nothing heavy runs on it.
- **Quick-connect:** ECJ-0003 bought without a datasheet check; crimped on 22 AWG wire, the same
  gauge as the Dupont leads (ECJ-0003 is rated 22-18 AWG).
- **Rocker switch model:** the oversized stand-in is replaced by Adam Tech's own STEP for
  SW-R2-1A-F-XX-0 (ECX-0003 v2), checked against its data sheet: bezel 21.0 x 15.0 mm, cutout
  19.2 x 13.2 mm, tabs 7.0 mm apart and 8.2 mm long. The model's tab width (7.1 mm) differs from
  the drawing (4.75 mm, 0.187 in) and is unconfirmed; it affects only the wiring. The panel
  window is right. Base assembly v51: rocker rejointed to the window centre, long side vertical,
  terminals inside; only the snap clips overlap the wall (1.1 mm3).
- **Tic screws:** M2 x 6 socket heads (HWB-0001) in place of M2 x 10 (kc). The tapped holes in the
  floor (PST-0005 v23) are 1.7 mm x 6 mm deep: 4.4 mm of thread through the 1.6 mm board plus
  1.6 mm spare. Both screws are now in the base assembly (v52); the only overlap is the thread in
  the tap holes.
- **Rail adapter fasteners in the CAD:** the 12 HWB-0031 M6 x 25 flat heads and their 12 HWN-0014
  T-nuts were on the BOM but not modelled. Tower PST-A-0003 v19: each screw sits in an adapter
  countersink, each nut 1.43 mm below the rail face as at the brackets; the screw passes through
  the nut and ends 5.7 mm from the rail axis. No interference with the rail, nuts or adapters.
- **Fusion folders (2026-12-10, kc):** the product folder is `PST-A-0001 Plate Resort` (was
  `plate RESORT`), with the top assembly in its root and the sub-assemblies in
  `PST-A-0002 Base` and `PST-A-0003 Tower 600 mm 4x10`; the `v3` folder is gone. Retired v3
  designs are in `Obsolete`; the original (Rev A) designs are in `Archive - original design`.
  The `tree topper` folder is not part of this product and was left where it was.
- **Saved views:** every PST design was re-saved with sketches, construction geometry, origins
  and joints hidden (parts and assemblies; base v53, tower v20, top v17). The top assembly's
  RG_tower rigid group was rebuilt from the tower and all its children: it still listed the
  deleted gussets. PST-0003 base deck has four suppressed rib features; they are suppressed on
  purpose, not broken.
- **CAD against the BOM (2026-12-11):** 16 designs in the assembly had no Part Number property
  (the hub carrier, floor, encoder mount, limit switch mount, Pi 5, Tic, motor, Oldham hub and
  disc, thrust bearing and washers, both standoffs, barrel jack, RJ45 coupler, DC-DC converter);
  all set. 14 parts that are on the BOM but not worth modelling are ghost designs in the base's
  `OTS parts/BOM only` group (23 occurrences); the BME280, Qwiic cable and microSD designs moved
  from the LSN folder to the shared OTS library. Hookup wire and heat-shrink have no PN yet, so
  they are not in the CAD. Fastener counts that differ between the CAD and the BOM are listed in
  the worklog for kc; not changed.
- **Inlet fuse dropped** (kc, 2026-12-11): see the "Inlet fuse" entry above.

## Fusion designs renamed by PN (2026-12-11)

The browser shows a design's root component name, which the API cannot change. Each design that
showed a working name was replaced by a Save As copy named by its PN (full timeline kept; the
copy's version history starts at v1). The old designs are prefixed `OBSOLETE` and kept in
`PST-A-0001 Plate Resort/Obsolete` with their history. Nothing had a milestone yet (pre-G2).

| PN | Was | Last old version | New design |
|---|---|---|---|
| PST-A-0001 Plate Resort | assembly_plate_resort_v3 | v21 | v1 |
| PST-A-0002 Base | assembly_bottom_housing | v66 | v1 |
| PST-A-0003 Tower | Tower 600 mm 40 plates | v23 | v1 |
| PST-0001 Turntable hub | turntable_hub | v17 | v1 |
| PST-0003 Base deck | base_deck | v25 | v1 |
| PST-0004 Base shell | base_shell | v26 | v1 |
| PST-0008 Rail adapter | 4 channel 8020 rail adapter | v12 | v1 |
| PST-0009 Hub lip ring half | hub_lip_ring_half | v6 | v1 |
| PST-0010 Limit switch mount | limit_switch_mount | v6 | v1 |

- The tower folder is renamed `PST-A-0003 Tower`.
- PST-0007 still shows `5 trays`: it is a configuration row, left as is (kc).
- All joints in the base, tower and top checked healthy after the swap.
- 12 off-the-shelf designs that showed a supplier name were replaced the same way earlier the
  same day (old ones in `OTS library/Obsolete`).

## Wiring walk-through, 2026-12-11

A draft wiring table (`build_document/wiring.csv`) and assembly steps (`build_document/steps.json`,
checked by `check_steps.py`) were written from the BOM. The steps needed parts the BOM did not
have. kc's decisions:

- **Added:** USB cable, controller to Pi (ECW-0004); 2 receptacles 0.187 in for the rocker
  (ECJ-0017); 2 WAGO 221 inline lever splices (ECJ-0013): one joins the E-stop socket lead to the
  thermal protector lead, one sits in the barrel jack's negative lead so the shell comes off
  without undoing the converter screws; cable tie (HWX-0009), Kapton tape (HWT-0001) and Loctite
  401 (HWA-0002, for the encoder magnet). All lab stock except as ordered below.
- **Quantities:** M4 inserts HWN-0009 8 to 11 (3 floor pads); forks ECJ-0009 4 to 6 (to order;
  the unit has rings); ferrules ECJ-0002 4 to 5 and ECJ-0001 2 to 3.
- **Motor controller:** stays the version without connectors (ECM-0008); kc solders the supplied
  terminal blocks and header pins. This is the one soldered job in the build.
- **5 V into the Qwiic pHAT:** screw terminals; ferrules if they fit, bare stranded wire otherwise.
- **Pi cooler under the pHAT:** stays on the BOM; fit not checked. If it does not fit, the unit is
  built without it on a deviation and the Pi temperature is watched.
- **Open:** the 24 AWG thermal protector lead is below the lever splice's listed range (18 AWG
  stranded and up); the rocker's tab thickness against ECJ-0017; the USB plug length at the
  controller; the splice count at the barrel jack (1 assumed, on the negative lead).

## 15. Nut comb and tray alignment, 2026-12-13

- **Problem (kc):** the coupling nuts go through 6.3 mm slots at 25 mm centres. A nut tightened partway along
  its slot puts its tray hole off pitch and the tray stack will not fit. On the earlier unit every nut was pushed
  to one end of its slot. Single trays were hard to line up and had to be checked after fitting.
- **Change:** new build tool `PST-0011 Nut comb` (Fusion, `PST-A-0003 Tower` folder, v1): a 200 x 24 x 11 mm
  printed strip with 8 hex pockets at 25 mm (`nut_pitch`), 10.3 mm across flats (`nut_af` 10 + 2 x
  `pocket_clear` 0.15), 8 mm deep with a 0.8 mm lead-in. The nut protrudes 11.5 mm past the rail flanges, so the
  rail rests on the nuts clear of the comb. The comb holds 8 nuts at pitch and stops them turning; the rail is
  pushed toward its marked BOTTOM end so every screw bears on the bottom of its slot, then tightened. The comb is
  optional (kc, 2026-12-13): the builder may use any method; check P4 measures the pitch with calipers. The comb is
  moved along with its first pocket on the last tightened nut (8 + 7 + 5). It is a build tool: in the make files,
  not on the BOM.
- **Correction (B001, 2026-12-18, RL-B001-T02):** every coupling nut goes to the TOP end of its slot, not the
  bottom: with the nuts at the bottom, the rail adapter's rail screw cannot go into the slot it shares with a nut.
  `PST-A-0003 Tower` v4: the 8 tray stacks are jointed to the top ends of their slots (every tray 11.7 mm
  higher, the slot travel); the 3 rail adapters are 11.7 mm lower, so each adapter's rail screws sit at the
  bottom ends of their slots; the rails still stand on the hub (z 40.5). v4 also has 1 screw and 1 T-nut per
  adapter (RL-B001-T04). The "BOTTOM end" wording above is superseded.
- **Rails:** each rail's BOTTOM end stands on the hub top (rail z 40.5 = hub top in the CAD), so the four rails
  start at the same height.
- **Trays:** lower stack on nuts 1 to 10, upper on 11 to 20; screws in holes 1, 5 and 10; all three started
  before any is tightened. Check P2 now measures tray 1 and tray 10 heights on all columns (proposed limit 1 mm,
  to confirm with the robot) and slides a plate into every tray. New check P4: the comb drops over every run of
  nuts.

## 16. Limit switch moved to the motor-controller side, 2026-12-16 (B001)

- **Problem (kc, 2026-12-16):** "we moved the tic without moving the limit switch. now we just need a
  longer wire to reach the back. not a dealbreaker but its better to move the limit switch. ... lets
  just redesign the deck and flip it". The switch sat at 90 deg (the panel side, r 55 mm); the Tic is
  directly opposite at 270 deg, on the floor about 62 mm below the deck (B001 redline RL-B001-18).
  Later the same day, in the B001 session: "Priority is to reprint the deck. That limit switch
  position must be swapped. Let's make sure it gets reprinted tonight."
- **Change (agent, not checked by a person):**
  - `PST-0003 Base deck` v3: the 24 x 8 mm wire window (now y -52.6 to -60.6 mm) and the two M3
    insert holes for the mount (y -51.6 mm, 40 mm apart) turned 180 deg about the axis. Both sketches
    fully constrained. Nothing else changed: the carrier is round, the six lip ring inserts repeat
    every 60 deg.
  - `PST-0010 Limit switch mount` v3: `switch_travel` 1.5 to 4 mm. The switch slots now run 13.4 to
    19.8 mm above the deck, the nut pockets 12 to 23 mm; mid travel stays at 16.6 mm, so the nominal
    switch height is unchanged. This is the up-down adjustment kc asked for (RL-B001-08); the switch
    is set in the top assembly with the hub on, as the instruction already says. The M3 hole pattern
    is unchanged, so the new mount also fits the B001 deck.
  - `PST-A-0002 Base` v8: deck v3, mount v3. The mount-to-deck joint was remade (mount hole 2 on
    deck hole 1, rigid, 180 deg) so the switch still faces outward. The pedestal is 0.6 mm from the
    carrier as before; the mount's foot ends are about 1.7 mm from the countersunk heads of the two
    rear standoff screws. Interference near the switch: only inserts in plastic and screws in inserts.
  - `PST-A-0001 Plate Resort` v4: base v8; the tower turned 180 deg on `J_tower_hub_on_thrust_washer`
    so the model shows home. The only overlap is the cam on the SS-5T plunger: pressed 0.9 mm at home.
- **Home position: hub and lip ring unchanged (no hub reprint).** The home cam (`PST-0001`, r 55 mm,
  under the hub at its home mark) now reaches the switch half a turn later. At home the hub's home
  mark sits in the reference window of the lip ring half on the controller side (both halves are the
  same design, each with its window). The home offset is set at each build by eye anyway (REQ-013).
  On a 4-column tower the column that faces a given side at home shifts by two; the top-assembly
  window step must name the window on the controller side. Not decided: whether home must face the robot (kc did not answer; if it
  must, the cam moves on the hub and the hub is reprinted).
- **Wire W5:** about 100 mm from the switch tabs straight down through the window to the controller
  (CAD estimate, the controller's RC and GND pins are not modelled), against more than 200 mm along
  the old route. The 150 mm jumpers (ECW-0005) stay and now have slack.
- **For B001:** the printed deck (v2) stays, with a longer W5 (kc). The deck v3 is for the reprint.
