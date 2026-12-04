# Handoff: PLATE-RESORT v3 base (from the Claude.ai chat)

This folder is the single source of truth. CAD stays with the Claude.ai chat agent (Fusion MCP,
with Kelvin's CAD preferences); everything else is the IDE agent. See "Who does what".

## Who does what
| CAD agent (Claude.ai chat + Fusion MCP) | IDE agent (this repo) |
|---|---|
| Fusion parts, sketches, joints, assembly | `bom.csv`, `electronics.md`, `README.md`, this file |
| CAD exports into `cad/` (STEP, 3MF) | `assembly/tools/` build scripts |
| Step captures into `assembly/captures/` (`step*.png` + `captures.json`) | Merge `captures.json` into `steps.json`; rebuild HTML, PDF, draw.io |
| `cad/CHANGELOG.md` entry after every CAD change | Software (`software/scripts/bringup.py`, etc.) |

The CAD agent never edits `steps.json` or generated files; the IDE agent never edits Fusion.
Both follow `CAD_STANDARDS.md`.

## Where things are
| What | Where |
|---|---|
| Assembly guide | `assembly/index.html`, `assembly/plate-resort-v3-base-assembly.pdf` |
| Guide data (single source) | `assembly/steps.json`: `bom`, `labels`, `cables`, `harnesses`, `steps` (images + callout pixel coords) |
| Step images / part thumbnails | `assembly/step*.png`, `assembly/bom/` (P,B png renders; F,H,C,W svg icons) |
| Wiring diagram | `assembly/plate_resort_v3_wiring.drawio` (images embedded) |
| Old guide versions | `assembly/drafts/` (v1 regenerated first draft, v2-v5 PDFs) |
| BOM / electronics notes | `bom.csv`, `electronics.md` |
| Bring-up script | `software/scripts/bringup.py` (component-by-component test; offline tests in `software/tests/test_bringup.py`). Merge any chat-era `tic_bringup.py` features into it. |

## Fusion (Autodesk hub, project folder `plate RESORT/v3`)
| File | Lineage URN suffix |
|---|---|
| assembly_bottom_housing | (open from v3 folder) |
| turntable_carrier (P2) | duGA2NrVSHer26wRFS05Ww |
| turntable_hub (P1) | 40IScT7-QoWF8s2HpvDExg |
| base_floor (P5) | hi9t3I0YT62UQL_JxCfb4A |
| base_shell (P4) | HPvFJO6fRj6lj8DHDw2jdA |
| base_deck (P3) | A2MZ2zvmSnmfjQGkguUdoA |
| as5600_encoder_mount (P6) | KhokZNwLQICadDEX6VWO9g |
| usb_c_panel_coupler_FF (OTS) | df44e8ujTT-ZzRh4d4Ka5g |
Full id = `urn:adsk.wipprod:dm.lineage:` + suffix. OTS parts live in `v3/OTS parts`.

Assembly world frame: tower axis at (x, y) = (-6.857, 14.363) mm; panel faces +Y
(outer face y = axis + 110); gearbox face is the carrier origin; floor top -28.0 mm.

## How the guide is built
1. **Capture (Fusion script, non-read-only):** for each step, set occurrence visibility
   (`isLightBulbOn`), orthographic camera, `vp.fit()`, `vp.saveAsImageFile(...)`, then project
   callout points with `vp.modelToViewSpace(p)` **divided by 1.25** (Windows display
   scaling; images are logical px). Restore visibility + camera after. Write into
   `steps.json` (`img`, `w`, `h`, `callouts[{id,qty,action,pts}]`, `wires[{id,a,b,color}]`).
2. **Build:** regenerate `index.html` from `steps.json` (P/B/F/H/C/W badges, picture BOM,
   Section B harness cards from `harnesses`, Section C steps with balloons + legend),
   then print PDF with Edge headless:
   `msedge --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=<pdf> <file:///index.html>`.
   Fasteners are labelled by size (`labels.F`), not ID.
3. **Wiring diagram:** draw.io XML with fixed exit/entry points and per-wire channels
   (no overlapping runs); images embedded as `data:` URIs from `assembly/bom/`.
The original generator code lives in the chat history; port it into `assembly/tools/`
(`capture_steps.py` for Fusion, `build_guide.py`, `build_wiring.py`).

## Current design state (v3)
- Drive: 17HS08-1004S + HG100 (100:1), Tic T825 over USB to Pi 4 (`ticcmd`), open loop + SS-5 homing
  (Tic RC = limit switch reverse, pull-up). 1/8 step: 160,000 usteps per tower rev.
- Motor -> Tic: black A1, green A2, red B1, blue B2.
- Power: 12 V Bel SWI36 -> jack -> rocker -> SD-15A-5 +Vin/-Vin (input screws are the 12 V junction,
  rings stacked) -> Tic VIN; SD-15 5 V (trim 5.1 V) -> Qwiic pHAT v2.0 5V/GND pads -> Pi.
- Panel, 3 columns: rocker over DC jack | RJ45 | USB-C service (to Pi). No micro-USB port.
- Encoder (not fitted yet): AS5600 on rear mount, 1/4 in magnet, Qwiic from pHAT.
- Assembly order: deck over gearbox before coupling/carrier; Oldham hub bottom 9 mm above gearbox
  face; 6807 fixed on the hub journal (Loctite 641), carrier seat sanded to slip.

## Open items
- v3.1: carrier 6807 seat slip + hub journal press (or 6809 thin bearing) so carrier screws stay reachable.
- Model the Qwiic pHAT (no CAD yet; thumbnail is a generic icon). Replace the oversized rocker model.
- Export P1-P6 as STEP/3MF into `cad/`.
- Verify `ticcmd --status --full` field names and settings-file keys on hardware. `bringup.py` uses the ticcmd 1.8.2 names and warns if any are missing.
- Port the generator scripts into `assembly/tools/`.

## Lessons
- Fusion `modelToViewSpace` is display-scaled (125%): divide by 1.25.
- Visibility changes need a non-read-only script.
- Close stale unmodified part documents before scripted edits; Fusion hangs when many pile up.
- Fusion scripts fail while a command dialog is open.
- Sketch intent: dimension hole-pattern spacing on a construction rectangle, locate its centre to
  one datum; constraints over dimensions.
