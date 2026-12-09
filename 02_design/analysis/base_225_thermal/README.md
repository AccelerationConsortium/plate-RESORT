# Heat inside the 225 mm base: hand estimate

Agent (Claude), 2026-12-09, at kc's request ("is pi generating the most heat? are our vents
sufficient?"). This is a hand calculation, not a simulation, and it has not been measured.

## Question

Which part makes the most heat, and do the shell vents carry enough of it away? The
deciding number is the air temperature inside the closed base. The PETG parts should stay
well below about 75 C, and the Pi 5 starts to slow itself down at 80 to 85 C on the chip.

## Method

[heat_estimate.py](heat_estimate.py) balances the heat sources against two paths out:

- **Through the walls.** Shell side, deck top and half the floor (the other half sits on
  the frame), 0.123 m². Natural convection plus radiation outside (10 W/m²K) and still air
  inside (5 W/m²K), so UA = 0.41 W/K.
- **Through the vents.** The 16 slots (4 × 30 mm, eight per side wall) are all at the same
  height, so no air is drawn in low and pushed out high. Air only swaps in and out through
  each slot (two-way flow through a vertical opening, discharge coefficient 0.6).

## Assumptions (from parts data recalled by the agent: not checked against datasheets)

| Source | Heat | Note |
|---|---|---|
| Stepper 17HS08-1004S at a 1.0 A limit | 3.5 W | 3.5 Ω per phase; when microstepping, the two coils together dissipate Ipk²R |
| Same stepper at a 0.5 A limit | 0.9 W | the current limit can be lowered over USB while the tower is still |
| Raspberry Pi 5 | 3 W idle, about 8 W busy | board only, no USB loads |
| SD-15A-5 converter | 0.8 to 2 W | about 80 % efficient |
| Tic T825 driver | 0.5 W | DRV8825, about 0.45 Ω per bridge |

## Results

| Case | Heat | Air rise inside | Through the walls | Through the vents |
|---|---|---|---|---|
| Idle, motor held at 1 A | 7.8 W | 17 K | 6.8 W | 1.0 W |
| Pi busy, motor held at 1 A | 14 W | 29 K | 11.8 W | 2.2 W |
| Idle, motor held at 0.5 A | 5.2 W | 11 K | 4.6 W | 0.6 W |
| Any of these with a small 40 mm fan (0.002 m³/s) exhausting through the slots | 8 to 14 W | 3 to 5 K | | |

## Findings

1. **The Pi is the largest source only when it is busy** (about 8 W). At idle it makes about
   3 W, which is about what the motor makes when held at 1 A (3.5 W). The motor's heat goes
   into the gearbox and the carrier, the part that takes the tower's weight.
2. **The vents do little.** They carry 1 to 2 W, or about 15 % of the heat. The walls carry
   the rest. The slots are narrow and all at one height, so they cannot set up a draught.
3. **Inside air in a 23 C room:** about 40 C at idle and about 52 C with the Pi busy. PETG is
   fine at either. A busy Pi 5 with no heatsink in 52 C air will reach its slow-down
   temperature.

## Recommendation (for kc to decide)

1. Lower the motor current limit when the tower is not moving. It is software only, saves
   about 2.5 W, and keeps the carrier cool. The 100:1 gearbox should hold the tower, but
   that is not checked.
2. Fit the Pi 5 Active Cooler (or at least a heatsink) if the Pi will do sustained work.
3. Do not add vents. More slots at the same height barely help. Only a fan, or vents low
   and high, would change the numbers, and the walls already keep the PETG safe.
4. Measure before deciding anything else: after an hour powered and closed, read the Pi
   temperature (`vcgencmd measure_temp`) and the motor and carrier temperatures.

## Limits

- Hand estimate. The film coefficients are textbook values for still air, ±50 %.
- Heat from parts that only run for a short time (the motor while turning) is averaged in
  as if it were steady.
- The gap around the carrier at the top of the deck is treated as closed. If air can rise
  through it, the inside will be a little cooler.
