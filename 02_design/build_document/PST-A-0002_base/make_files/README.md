# PST-A-0002 rev A: make files (appendix A02)

Exported 2026-12-12 by the design agent for the G2 review. Each file comes from the Fusion
version listed; that version is the one marked as a milestone after approval.

| PN | Part | Qty per unit | Material | STL | Fusion design and version |
|---|---|---|---|---|---|
| PST-0002 | Turntable carrier | 1 | PETG | PST-0002_turntable_carrier_rev_A.stl | PST-0002 Turntable carrier v11 |
| PST-0003 | Base deck | 1 | PETG, printed dense | PST-0003_base_deck_rev_A.stl | PST-0003 Base deck v3 (re-exported 2026-12-16; v2 for B001) |
| PST-0004 | Base shell | 1 | PETG | PST-0004_base_shell_rev_A.stl | PST-0004 Base shell v2 |
| PST-0005 | Base floor | 1 | PETG | PST-0005_base_floor_rev_A.stl | PST-0005 Base floor v27 |
| PST-0006 | Encoder mount | 1 | PETG | PST-0006_encoder_mount_rev_A.stl | PST-0006 Encoder mount v13 |
| PST-0010 | Limit switch mount | 1 | PETG | PST-0010_limit_switch_mount_rev_A.stl | PST-0010 Limit switch mount v3 (re-exported 2026-12-16; v2 for B001) |

Print settings: at least 4 walls and 50 % infill for the load-carrying parts (deck, carrier, hub, rail adapters, trays);
default settings for the rest. Final settings and the sliced plates are recorded here at G3, from the parts that passed.

**CAD backup:** each part as `.f3d` (its full timeline), same versions.

Where a part shows v2, it differs from v1 only in the Part Number property and the description
(set 2026-12-12 so the exports carry the PN); the geometry is unchanged.

**Fixes found in build B001 (revision letter kept, Fusion skill, release step 7):**

- 2026-12-16, B001 redline RL-B001-18: the limit switch wire window and the two M3 mount inserts in the
  deck turned 180 deg to the motor-controller side (PST-0003 v3), so wire W5 runs straight down to the
  controller. Base assembly PST-A-0002 v8, top assembly PST-A-0001 v4.
- 2026-12-16, B001 redline RL-B001-08: the limit switch mount's switch slots and nut pockets give 4 mm
  of up-down adjustment instead of 1.5 mm (PST-0010 v3). The M3 hole pattern is unchanged, so the new
  mount also fits the deck printed for B001 (v2).
- 2026-12-17, B001 (RL-B001-20 and the patch cable swap): the converter's ring terminals ECJ-0025
  (TE 8-31880-1) are modelled from TE's STEP and placed on the SD-15A-05 screw terminals, six in all
  (two stacked on each 12 V input screw, one on each 5 V output), in place of the six ECJ-0009 fork
  ghosts. The ECW-0003 patch cable ghost is replaced by ECW-0013. Base assembly PST-A-0002 v11, top
  assembly PST-A-0001 v5. No printed part changed. Base v9 was saved from a stale copy by mistake and
  has the switch on the panel side: do not use it; v10 replaces it.
- Deck print settings, as the B001 deck (2026-12-14, P1S): Bambu PETG HF, 0.2 mm layers, 4 walls,
  50 % grid infill, 6 top and 6 bottom layers, textured PEI, no supports, flat on the bed in the same
  orientation as `builds/B001/B001_print_P1S_deck.3mf`. About 3.5 h.
