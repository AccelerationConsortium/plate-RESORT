# PST-A-0001 Plate Resort: operating and service guide

| | |
|---|---|
| Product | `PST-A-0001` rev `A` |
| Guide status | Draft (G2 outline) |
| Software it runs with | Plate resort control software: not released; the bring-up tool `software/scripts/bringup.py` for set-up |
| Written from | `00_planning/plan.yaml`, `01_requirements/requirements.yaml`, `01_requirements/risks.csv`, the build document PST-A-0001 rev A |

## 1. What it is for
A turntable that turns a tower of plate hotel columns so the requested column faces a robot arm.
It stores SBS-footprint labware (well plates, vial trays, tip racks) on a lab automation deck.

## 2. What it is not for
- Labware taller than about 40 mm (deep-well plates): it does not fit the shelf gap.
- Loads above the design load of 25 kg on the hub.
- Use without the base bolted down (REQ-005, RISK-007).
- Temperature-controlled storage (incubators, warm rooms): the printed trays creep when warm.
- Checking that a plate is present: that is the robot's job (RISK-002).

## 3. Warnings and conditions of use

| Condition or warning | Why | Label on the unit | Source |
|---|---|---|---|
| Keep hands clear of the tower while it turns; use an E-stop or keep the shorting plug only where nothing can be caught | Pinch between the turning tower and anything fixed beside it | yes | RISK-004, REQ-012 |
| Bolt the base down and fit both lip ring halves before loading the tower | The tower can tip or lift off | no | RISK-007, REQ-007 |
| Use only the supplied 12 V limited-power adapter | A wiring fault is limited by the adapter, not a fuse | yes, beside the jack | RISK-010, REQ-014 |
| Do not block the base vents | Heat inside the base | no | RISK-003, REQ-006 |
| Home the unit after every power-up before the robot uses it | The position is not kept through a power cut | no | RISK-002, REQ-004 |

### E-stop connection
The M12 socket on the panel (A-coded, 4-pin) breaks the motor's 12 V supply. Connect a
normally closed contact between pins 1 and 2; pins 3 and 4 are not used. The contact carries
the motor current, up to about 1 A at 12 V DC. Without an E-stop, the shorting plug joins pins 1
and 2. This stop cuts the motor only; it is not a safety-rated stop function, and the Pi and the
network stay on. After the contact closes again, the motor does not move until it is told to and
the unit is homed.

## 4. Setting up and starting
Not decided in detail. Outline: bolt the base to the frame (4 x M6), fit the tower and the lip ring,
connect Ethernet and the E-stop (or the shorting plug), connect the 12 V adapter, switch on at the
rocker, home, check the home mark in the reference window, teach the robot on one slot.

## 5. Normal operation
Not decided: depends on the control software. After a power cut the unit must be homed again.

## 6. If something is wrong

| What you see | Likely cause | What to do |
|---|---|---|
| Homing stops with an error | Limit switch plug off or switch faulty | Switch off; open the base; check the plugs on the controller (GND and RC) and the switch tabs |
| Motor does not move; controller reports no supply | Thermal protector open (motor hot) or E-stop open | Let the motor cool; check the E-stop or shorting plug; find why the drive stalled |
| Column off position | Lost steps or play in the coupling | Home again; check the coupling and the lip ring screws |

## 7. Service

| Task | When | Steps | Check afterwards |
|---|---|---|---|
| Reach the wiring and boards | On a fault | Remove the tower and lip ring, then the deck screws | P5 to P7 in A03 |
| Replace the SD card | On a fault | Pi is on the floor; card reached with the deck off | Unit reachable over the network (T10) |
| Re-set the home offset | After any drive or deck work | Home; jog to the window; save the offset | F2 and T4 in A03 |

## 8. Software
The control software is its own item and is not released with this hardware revision. Set-up uses
`software/scripts/bringup.py`. The motor controller settings are kept as a saved settings file
(RISK-010).

## 9. Disposal
Electronics recycling; erase the SD card.
