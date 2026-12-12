# Software

Control software for the Plate Resort. It runs on the Raspberry Pi that is connected to the Tic stepper controller.

> **Status:** rewrite in progress. The earlier Dynamixel/Prefect software has been removed. So far this folder has only the hardware bench tool.

## Available now

- `scripts/bench_stepper.py`: reads the AS5600, checks Tic status, and makes a bounded jog. **It predates the v3 base.** It expects the home switch on Pi GPIO17, but in v3 the switch is on the Tic RC pin, so only `status` and `stop` work as-is. See [docs/stepper-design-notes.md](../docs/stepper-design-notes.md#legacy-bench-script).
- `scripts/bringup.py`: **v3 bring-up test.** It runs interactively on the Pi and tests each component in turn: preflight checks, Pi supply, Tic, Tic settings, home switch, encoder, jog, homing, indexing with column-offset alignment, then a load test (repeated 90° indexes with weight on the hub; the encoder checks every move for lost steps, and no homing is needed). Use it on a base that is wired but not yet closed up (assembly guide step 17).

  ```bash
  python3 -m pip install smbus2            # for the encoder test
  python3 software/scripts/bringup.py      # all tests, in order
  python3 software/scripts/bringup.py --only switch,encoder
  python3 software/scripts/bringup.py --skip home,index    # before the home switch is aligned
  python3 software/scripts/bringup.py --report bringup.json   # saves results and column positions
  ```

  Motion tests ask for confirmation first, and run at 3,000 usteps/s (6.75 tower deg/s) unless you pass `--speed`. Keep a hand on the rocker switch.
- `tests/`: offline unit tests. Run them with `python -m unittest discover -s tests`.

## Planned

```
software/
├── pyproject.toml         # package `plate-resort`; extras [rest], [sila]
└── src/plate_resort/
    ├── drivers/           # tic.py (USB serial; also reports home switch on RC), as5600.py
    ├── carousel.py        # stations, unit conversion, homing, moves, encoder supervision
    ├── config.py
    ├── service.py         # sole owner of the hardware; state machine; stop path that can interrupt a move
    ├── rest/              # FastAPI server + small CLI client
    ├── sila/              # SiLA 2 server (feature definitions + implementation)
    └── cli.py             # plate-resort serve --rest --sila | bench ...
```

The REST and SiLA servers are both thin layers over one `CarouselService`. Either one, or both, can run in the same process.

## Safety behaviour the service must have (from the G2 review, DR-002)

These come from the hardware's risk controls; they are tested with the software item before G3.

- **Homing has a limit:** if the home switch is not found within one turn, stop and report an
  error (a limit switch plug that comes off reads as open; RISK-005, G2-F2).
- **No restart after a supply loss:** when the motor supply is lost (thermal protector or E-stop
  open, the controller reports low VIN), the service stops, marks the position as lost and never
  sends exit-safe-start on its own. Motion resumes only after an operator command and a new
  homing run (REQ-014, G2-F2). The controller's `disable_safe_start` setting stays false.
- The bench script `scripts/bench_stepper.py` sends exit-safe-start with every move; it is for
  the bench only, not for a unit in service.
