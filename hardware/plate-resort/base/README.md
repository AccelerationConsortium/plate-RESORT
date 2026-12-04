# Plate Resort v3 base

The v3 base is a drop-in replacement for the Rev A base under the existing tower. It indexes the roughly 1.1 m tower between hotel columns, mounts on the frame's 45 mm rails, and leaves the tower height unchanged.

To test a wired base, run [`software/scripts/bringup.py`](../../../software/scripts/bringup.py).

**[Open the assembly guide](assembly/index.html)** (open the HTML locally) or the [PDF](assembly/plate-resort-v3-base-assembly.pdf). The guide has illustrated steps covering:

- A: parts
- B: making the harnesses W1 to W9
- C: assembly (steps 1 to 16)
- Bring-up (step 17)

## Files

| Path | Contents |
| --- | --- |
| [`assembly/`](assembly/) | Assembly guide (`index.html`, PDF), step images, part thumbnails (`bom/`), and the guide's data (`steps.json`) |
| [`assembly/plate_resort_v3_wiring.drawio`](assembly/plate_resort_v3_wiring.drawio) | Wiring diagram (open it in draw.io) |
| [`bom.csv`](bom.csv) | Bill of materials. The refs match the guide: P = printed, B = bought, H = heat-set inserts, F = fasteners, C = wiring consumables. |
| [`electronics.md`](electronics.md) | Power, wiring, harness table and Tic settings |
| [`cad/`](cad/) | **TODO:** export the Fusion v3 parts (P1 to P6) as STEP and STL/3MF |

## Design summary

- **Drive:** a STEPPERONLINE 17HS08-1004S NEMA 17 with an HG100 100:1 planetary gearbox, driven open loop by a Pololu Tic T825 over USB from the Pi.
- **Coupling:** a McMaster 9889T2 Oldham hub (8 mm clamp) with a 59985K63 acetal disc, driving a printed tongue on the turntable hub.
- **Bearings:** a 6807-2Z radial bearing fixed on the hub journal, and a 5909K22 needle thrust bearing between two 5909K82 washers.
- **Homing:** an Omron SS-5 switch on a deck pedestal, actuated by a cam on the underside of the hub. It is wired to the Tic RC pin as the reverse limit switch, so the Tic does the homing itself.
- **Encoder:** an AS5600 on a rear-shaft mount with a 1/4 in diametric magnet, connected over Qwiic to the pHAT. It is fitted but not used yet; it is reserved for encoder supervision later.
- **Service:** SSH over the panel RJ45, plus a USB-C service port to the Pi.

## Motion constants

| Quantity | Value |
| --- | --- |
| Microstepping | 1/8 |
| Microsteps per motor revolution | 1,600 |
| Microsteps per tower revolution (100:1) | 160,000 |
| Microsteps per tower degree | about 444.4 |
| Microsteps per 90° index | 40,000 |
| Tic speed units | microsteps per 10,000 s |
| Tic acceleration units | microsteps per 100 s² |
| Tic command timeout | 1 s; keep it alive with `ticcmd --reset-command-timeout` |

## Open items (v3.1)

- Carrier and bearing fit: the carrier seat for the 6807 currently has to be sanded to a slip fit, and the bearing is fixed to the hub journal. The proper fix is a slip-fit seat in the carrier and a press fit on the hub journal, or a switch to a thin-section 6809.
- Model the Qwiic pHAT in CAD. Confirm the rocker switch part, because the current model is oversized.
- Verify `ticcmd` status and settings field names on the first run. `bringup.py` uses the names in ticcmd 1.8.2 and warns about any it cannot find.
- Run `software/scripts/bringup.py` on the first build and record the column offsets it reports.
- Export the CAD (see above).
