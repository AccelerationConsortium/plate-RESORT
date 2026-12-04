# v3 base electronics

The wiring diagram is in [`assembly/plate_resort_v3_wiring.drawio`](assembly/plate_resort_v3_wiring.drawio). Step-by-step harness instructions are in section B of the [assembly guide](assembly/index.html). Part refs follow [`bom.csv`](bom.csv).

## Power

```
B18 12 V 3 A adapter -> B13 DC jack -> B14 rocker -> B9 SD-15A-5 +Vin/-Vin
                                                      |-> B7 Tic VIN/GND       (12 V, W2)
                                                      '-> 5 V out -> B19 pHAT 5V/GND pads -> B8 Pi 5 V rail (W3)
```

- The SD-15 input screws are the 12 V junction. W1 and W2 ring terminals are stacked back to back on each screw.
- Trim the SD-15 output to 5.1 V, measured at the pHAT 5V pad under load.
- The SD-15 is isolated. Its grounds tie together through the Tic USB cable (W4).
- No fuse is needed if B18 is listed as LPS/Class 2.

## Panel

There are three columns, seen from outside: the rocker above the DC jack, then the RJ45, then the USB-C service port (with dust cap). The RJ45 runs to the Pi Ethernet port, and the USB-C runs to a Pi USB-A port.

## Harnesses

| ID | Run | Cable | Ends |
| --- | --- | --- | --- |
| W1 | DC jack to rocker to SD-15 input | Jack leads + 20 AWG red, ~120 mm | C1 FASTON x2 at the rocker, C2 ring x2 at the SD-15 |
| W2 | SD-15 input to Tic VIN/GND | 20 AWG red + black, twisted, ~150 mm | C2 ring x2 at the SD-15, C3 0.5 mm² ferrule x2 at the Tic |
| W3 | SD-15 output to pHAT 5V/GND pads | 22 AWG red + black, twisted, ~250 mm | C2 ring x2 at the SD-15, soldered at the pHAT |
| W4 | Tic to Pi | USB micro-B to A, right-angle, 15 to 20 cm | Off the shelf; cable-tie both ends |
| W5 | pHAT Qwiic to AS5600 | Qwiic cable, 200 mm | Off the shelf |
| W6 | Motor to Tic | Motor lead, trimmed | C4 0.25 mm² ferrule x4 at the Tic |
| W7 | SS-5 to Tic | 24 AWG twisted pair, ~150 mm | Soldered at the switch; C5 Dupont 1x3 at the Tic: NO to RC, middle empty, COM to GND |
| W8 | RJ45 coupler to Pi | Cat5e patch, 15 cm | Off the shelf |
| W9 | USB-C coupler to Pi | USB-C to USB-A, 15 to 20 cm | Off the shelf |

## Motor (W6)

Black to A1, Green to A2, Red to B1, Blue to B2. Check the pairs with a meter first: black-green and red-blue should each read low resistance. Swapping the two wires of one coil reverses the direction.

## Tic settings

Configure these on the Pi with `ticcmd` and save them to the Tic:

- Control mode: Serial / I2C / USB
- Step mode: 1/8
- Current limit: about 700 mA. The T825 has no separate hold-current setting, so it holds at `current_limit`.
- RC pin: limit switch reverse, pull-up on
- Homing: reverse, at slow homing speeds
- Command timeout: enabled, 1 s

## Checks before power-up

- Check 12 V polarity at B9 +Vin/-Vin and at B7 VIN.
- After power-up, `i2cdetect -y 1` should show the AS5600 at `0x36`.
