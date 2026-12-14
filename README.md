# Plate Resort

**[Project tracker](https://accelerationconsortium.github.io/plate-RESORT/)**: where the project stands, what is next and what needs a decision, with links to every record. It follows the work in progress on each branch.

A motorized, rotating plate store for lab automation. A stepper-driven base turns a tower of plate hotels so that the requested column of well plates faces a robot arm.

<!-- TODO: photo -->

## What it is

The Plate Resort has two parts:

- **Base.** A compact turntable with a geared NEMA 17 stepper, a Pololu Tic T825 controller, a home switch and a Raspberry Pi. It bolts to the frame's 45 mm rails. The current design is **v3**.
- **Tower.** Four [plate hotels](hardware/plate-hotel/) (static columns of well-plate trays on DIN rails) mounted on the hub. They carry 20 trays each, so the resort holds 80 plates.

The Pi indexes the tower so the selected hotel column faces the pickup position. You control it over Ethernet (SSH and `ticcmd` for now; a REST and SiLA 2 server is planned).

### Standalone plate hotel

A single plate hotel works on its own too. A fixed column bolted to the breadboard next to an instrument and a robot arm adds vertical plate storage on a crowded deck, with no motor or electronics. The standard build holds 11 plates on a 600 mm rail, and longer rails hold more. See [hardware/plate-hotel](hardware/plate-hotel/).

<!-- TODO: photo of a standalone hotel beside an instrument and arm -->

## Why build it

<!-- TODO -->

## How to build it

- **Plate Resort:**
  1. Build the four hotel columns: [hardware/plate-resort/tower](hardware/plate-resort/tower/) and [hardware/plate-hotel](hardware/plate-hotel/).
  2. Build the v3 base by following the illustrated guide in [hardware/plate-resort/base](hardware/plate-resort/base/). It covers parts, harnesses, assembly and bring-up.
- **Standalone plate hotel:** follow [hardware/plate-hotel](hardware/plate-hotel/). It is printed parts and McMaster hardware only, bolted to an M6 breadboard.

## How to install it

Mount the base on the frame rails, home it, then lower the tower onto the hub (step 16 of the base guide). <!-- TODO: software install once the server exists -->

## Repository layout

| Folder | Contents |
| --- | --- |
| [`hardware/plate-resort/`](hardware/plate-resort/) | The resort: v3 base and the tower |
| [`hardware/plate-hotel/`](hardware/plate-hotel/) | The plate hotel: a column used in the resort tower, or a standalone hotel beside equipment |
| [`software/`](software/) | Control software for the Pi (rewrite in progress) |
| [`docs/`](docs/) | Design notes |

## License

Hardware: [CERN-OHL-P-2.0](LICENSE-HARDWARE). Software: [MIT](LICENSE).
