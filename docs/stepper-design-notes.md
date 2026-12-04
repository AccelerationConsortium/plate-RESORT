# Stepper drive: design notes

These notes cover the stepper drive in the [v3 base](../hardware/plate-resort/base/) and the requirements for the control software. For the hardware, wiring and Tic settings, see the base [README](../hardware/plate-resort/base/README.md) and [electronics.md](../hardware/plate-resort/base/electronics.md). Bring-up is step 17 of the [assembly guide](../hardware/plate-resort/base/assembly/index.html).

## Position model

The base uses a STEPPERONLINE 17HS08-1004S (1.0 A/phase) with an HG100 100:1 planetary gearbox. It runs open loop on a Tic T825, with a home switch on the Tic RC input. Confirm the full-step angle and gearbox ratio of your actual motor.

- With 200 full steps per motor revolution at 1/8 microstepping, there are 1,600 microsteps per motor revolution and 160,000 per tower revolution. A 90° index is 40,000 microsteps, and one tower degree is about 444.4 microsteps.
- Homing establishes the tower reference. The Tic is configured with RC as the reverse limit switch (pull-up on), and the SS-5 is actuated by a cam once per **tower** revolution. Power loss, a Tic reset, de-energizing or a missed step invalidates the position, and the base must be homed again.
- Gearbox backlash is not measured. Approach every station from the same direction to keep positions repeatable.

### Encoder (fitted, not yet used)

An AS5600 on the motor's rear shaft (I2C bus 1, address `0x36`, connected through the Qwiic pHAT) measures one rotor turn, not absolute tower position. At 100:1, all four 90° stations read the same raw angle. One count is nominally 360 / 4096 / 100 = 0.000879 tower degrees, which is resolution, not accuracy. The encoder cannot detect backlash or slip downstream of the motor shaft. To use it for stall detection, unwrap it continuously (see requirement 4).

## Legacy bench script

`software/scripts/bench_stepper.py` predates v3. It expects an NC home switch on Pi GPIO17, and in v3 the switch is on the Tic, so its `watch` and `jog` modes report the switch as open and refuse to jog. Its `status` and `stop` modes and the AS5600 decoding still apply. For v3, use `software/scripts/bringup.py` instead.

## Software design requirements

These requirements guide the server in `software/`. The Dynamixel code they replace has been deleted; it is in the git history before commit `c62b80e`.

### 1. Separate hardware from carousel behavior

Keep the Tic transport and the AS5600 reader in separate driver modules. In v3 the home-switch state comes from the Tic status. Carousel operations (`home`, `move_to_station`, `move_to_angle`, `stop`, status) sit above them and never touch registers directly.

Use explicit configuration for Tic serial, full steps/revolution, microstep divisor, exact gear ratio, home direction, home offset, switch polarity, motor/encoder direction, speed in output degrees/second, acceleration, deadlines, and encoder discrepancy limits. Support configurable station names with evenly spaced positions and optional explicit calibrated angles. Do not carry forward the old servo's 19-degree offset without calibration.

### 2. One persistent hardware service

A single local service owns the Tic, encoder stream, homed state, and command queue; the REST and SiLA interfaces are thin layers over it. Enforce exclusive ownership across processes; an in-process lock is insufficient. Avoid automatic retries of motion after an uncertain result; use command IDs and explicit recovery.

Stop must preempt an active move rather than wait behind its lock. Report disconnected, unhomed, homing, ready, moving, and fault states. Fault/restart/de-energization invalidates position until verified recovery or homing.

### 3. Implement bounded homing

v3 homes on the Tic itself: RC is the reverse limit switch, and the Tic's homing routine seeks it. The software must still put bounds around homing. Command the Tic home with a deadline and verify that it reports itself homed. Then back off, re-approach at crawl speed if repeatability requires it, and apply the calibrated column offsets. Missing, stuck or bouncing switches must fail explicitly, as must a home that does not complete within one tower revolution plus a margin.

A cyclic home cam is not an end-of-travel stop. Check that the reverse limit setting does not block normal rotation through zero in the reverse direction outside homing. If it does, either always travel forward or stop treating the switch as a limit outside homing. Never home automatically at startup on a loaded machine.

### 4. Motion and encoder supervision

Convert output targets to microsteps, with explicit wrap/travel policy and one consistent final approach direction where mechanically possible. Continuously unwrap AS5600 rotor angles and compare encoder displacement to commanded motion with calibrated sign and tolerances. Fault on stale samples, magnetic faults, excessive following error, or inconsistent home reference. Do not repeatedly retry a stall by increasing current.

Use actual timestamps and a maximum allowed motor speed to bound unwrapping: motor travel between valid samples must stay below half a turn, with substantial margin. At 23 tower degrees/second and 100:1, the motor runs about 383 rpm, so half a turn takes only about 78 ms. Ordinary Pi scheduling or a subprocess can miss that deadline. The bench script intentionally does not unwrap or certify position. Use a persistent native USB transport and a dedicated sampling loop in production; if measured worst-case delays are inadequate, move encoder tracking to a microcontroller or use an output-side sensor. Never infer missed full turns from the same step command used to detect stalls.

### 5. Acceptance and deployment

Add offline tests for unit conversion, wrap boundaries, variable station counts, encoder alias/staleness, home switch stuck/missing, disconnect during motion, concurrent commands, stop preemption, and restart requiring rehome. Test hardware home repeatability, all station approaches, full travel, cable clearance, disconnects, stall detection, and motor/driver temperature under representative load.

Measure carousel accuracy independently at the output. The existing 0.5-degree tolerance is not guaranteed by motor-side sensing, because gearbox backlash is not measured (confirm the HG100 backlash specification). Agree on measured positioning acceptance before enabling plate transfers. Report telemetry the Tic cannot measure (such as winding current or motor temperature) as unavailable, not fabricated equivalents.

## References

- [Pololu Tic manual and setup](https://www.pololu.com/docs/0J71)
- [Pololu limit switches and homing](https://www.pololu.com/docs/0J71/4.14)
- [Adafruit AS5600 pinouts](https://learn.adafruit.com/adafruit-as5600-magnetic-angle-sensor/pinouts)
- [AS5600 manufacturer datasheet hosted by Adafruit](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf)
