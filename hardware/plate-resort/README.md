# Plate Resort hardware

The Plate Resort is a rotating base that carries a tower of four [plate hotels](../plate-hotel/). The base indexes the tower so the selected hotel column faces a fixed pickup position for a robot arm.

| Folder | Contents | Status |
| --- | --- | --- |
| [`base/`](base/) | v3 drive base: turntable, stepper, Tic T825, Raspberry Pi, power and panel. Contains the assembly guide, BOM and electronics. | **Current** |
| [`tower/`](tower/) | Four hotel columns on 1 m DIN rails with rail adapters, regrip plates and top bearing | Carried over from Rev A |

## Build order

1. Build the tower's hotel columns ([tower/](tower/)).
2. Build the base ([base/](base/), steps 1 to 15 of the assembly guide).
3. Mount the base on the frame rails, home it, then lower the tower onto the hub (step 16).
4. Bring up the base (step 17).

## Revision history

- **Rev A:** Dynamixel servo drive in a printed three-part bottom housing. Retired.
- **v3 base:** geared stepper with a Tic T825, an Oldham coupling, a 6807 radial bearing plus a needle thrust stack, and a home switch on the Tic. It is a drop-in replacement under the existing tower, and the tower height is unchanged.
