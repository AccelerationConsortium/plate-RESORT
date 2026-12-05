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

The standoffs sit about 25 to 30 mm inside the corners, in parallel with step 3, the
strongest part of the path. They do not shorten the deck span in step 2. They also compete
with the printed shell: two standoffs are exactly 80 mm, the shell is 80 mm plus or minus
print tolerance, and the screws bend the deck to close the difference.

**Options:**

| Option | Change | Cost |
|---|---|---|
| Scrap (agent's recommendation) | Remove 8 standoffs, 4 inserts, 4 screws; delete the holes at the next reprint | 16 fewer parts |
| Keep, screw from below (kc: "maybe ok") | Female-female standoff, flat-head M4 up through the floor; one 80 mm standoff per corner, or a 40 mm female-female under an existing male-female | Floor holes become countersunk clearance holes |

**Not verified:** deck thickness and ribs; where the M6 frame holes sit relative to the
shell wall; a source for an 80 mm female-female M4 standoff.

**How to settle it:** rerun the load test in `software/scripts/bringup.py` on the built unit
with the standoffs removed, and compare hub sag and wobble. A simulation was started and
stopped (section 4).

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

**Simulation:** an Ansys Mechanical run (carrier, deck, shell, floor from the as-found STEP)
was started on 2026-12-05 and stopped: kc's computer had to be restarted during it. The
computer has 15.5 GB of memory and Fusion was open. No result exists.
