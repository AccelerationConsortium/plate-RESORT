# PST-A-0003 rev A: make files (appendix A02)

Exported 2026-12-12 by the design agent for the G2 review. Each file comes from the Fusion
version listed; that version is the one marked as a milestone after approval.

| PN | Part | Qty per unit | Material | STL | Fusion design and version |
|---|---|---|---|---|---|
| PST-0001 | Turntable hub | 1 | PETG | PST-0001_turntable_hub_rev_A.stl | PST-0001 Turntable hub v2 |
| PST-0007 | Well plate tray stack, 5 trays | 8 | PLA (as the design notes) | PST-0007_well_plate_tray_stack_5_rev_A.stl | well_plate_tray_multiple v6, configuration "5 trays" |
| PST-0008 | Rail adapter | 3 | PETG | PST-0008_rail_adapter_rev_A.stl | PST-0008 Rail adapter v2 |
| PST-0011 | Nut comb (optional build tool, not in the unit; not on the BOM) | 1 per build | PLA or PETG | PST-0011_nut-comb_rev_A.stl | PST-0011 Nut comb v1 |

Print settings: at least 4 walls and 50 % infill for the load-carrying parts (deck, carrier, hub, rail adapters, trays);
default settings for the rest. Final settings and the sliced plates are recorded here at G3, from the parts that passed.

**CAD backup:** each part as `.f3d` (its full timeline), same versions.

Where a part shows v2, it differs from v1 only in the Part Number property and the description
(set 2026-12-12 so the exports carry the PN); the geometry is unchanged.

B001 (2026-12-17): PST-0007 printed lying on its spine (spine face on the bed), no supports, 4 walls, 50 % infill. The layer lines then cross each shelf root, so the shelves are weaker in bending than the upright FEA; check tray droop at the load test.
