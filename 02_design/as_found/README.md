# Plate Resort: as found

This folder keeps the design as it was found before it was brought under minimalQMS
(SOP-004 section 7a). Nothing in it is edited after it is captured. The as-found state has no
revision letter. Revision A is the first revision released under minimalQMS.

Captured 2026-12-03 by an agent (Claude) through the Fusion API, at kc's request, before
G0. No Fusion design was changed or saved. Every file was exported from the latest version of
its design at that time.

## CAD (`cad/`)

Source: Autodesk Fusion, hub `AC`, project `Tech`, folders `for SDL3/plate RESORT` and
`for SDL3/plate hotel`.

| Path | Contents |
|---|---|
| `fusion_versions.csv` | Every design in both folders, with its version number and lineage id at capture. Any as-found design can be reopened from Fusion's version history by these numbers. |
| `assembly_bottom_housing v19.step` | v3 base assembly (`plate RESORT/v3`). |
| `base_parts/` | The six v3 custom parts, each as `.f3d` (editable timeline) and STEP: turntable_hub v6, turntable_carrier v4, base_deck v12, base_shell v18, base_floor v14, as5600_encoder_mount v7. |
| `revA_resort/assembly_plate_resort v33.step` | Rev A whole resort: Dynamixel base, tower and frame. |
| `revA_resort/parts/` | Rev A tower parts as `.f3d` and STEP: 4 channel 8020 rail adapter v9, fixed top disc v59, din rail coupler v4, well plate base coupler v7, well_plate_regrip_tray v3, well_plate_tray v8, well_plate_tray_multiple v3, multi-piece top bearing servo mount v3. |
| `plate_hotel/assembly_plate_hotel v10.step` | Standalone plate hotel assembly. |
| `plate_hotel/parts/` | plate_hotel_base v14, well_plate_tray v11, well_plate_tray_reoriented v2, as `.f3d` and STEP. |

## What the exports do not contain

- Fusion leaves hidden components out of STEP files.
  - In `assembly_bottom_housing v19`, `turntable_hub` is hidden, so it is missing from the
    assembly STEP. Its own files are in `base_parts/`.
  - In `assembly_plate_resort v33`, the Rev A base parts are hidden: the bottom housing, the
    XM430 and XL430 servos, the servo mount and the base hardware. They are missing from the
    assembly STEP.
- A `.f3d` written through the Fusion API does not include designs that the part references.
  `din rail coupler v4` (1 occurrence) and `well plate base coupler v7` (4 occurrences)
  contain components; open their Fusion versions for the complete design.
- Off-the-shelf models (`plate RESORT/v3/OTS parts` and others) are not exported one by one.
  They are in the assembly STEP files and are listed in `fusion_versions.csv`.

## Still to add at G0

- Photos of the built unit, if kc has them (recommended, not required).
- The pre-QMS repo content, from the git tag `baseline-pre-QMS`: BOMs, the base assembly
  guide and its PDF, `electronics.md`, the hotel STL and `.f3z` files.
- The original Rev A BOM spreadsheets from git history: `plate hotel/plate hotel BOM RevA
  2025-02-20.xlsx` (commit ba98b68) and `plate-resort-multiple/plate-resort-BOM-RevA.xlsx`
  (commit 679210a).
- The bench bring-up report of 2026-12-02 (`bringup.json` on the Pi).
- The as-found inventory, `inventory.csv` (SOP-004-A07).
