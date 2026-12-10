# Work log

Check-ins and notable working decisions (SOP-003 §7). Newest at the top. Not approvals.

## 2026-12-10 (afternoon): design-agent (agent), with kc
- **Changed:** G0 + G1 passed (DR-001, DEV-001 approved). PST registered in the parts library
  (branch projects/pst, not merged). Allocated PST-A-0001 top, PST-A-0002 base, PST-A-0003 tower;
  PST-0001 to PST-0010 custom parts (02_design/bom_proposal.csv). The 2-tray stack and single tray
  are not allocated (not built).
- **Fusion (no design saved, names and folders only):** the 13 v3 designs renamed to
  `<PN> <name>`; 11 OTS models moved from `v3/OTS parts` to the shared OTS library under their PNs
  (ECA-0001, ECX-0002, HWM-0001 to 0005, HWN-0013, HWS-0003, HWX-0002, HWX-0004); 7 unused models
  moved to `v3/Obsolete`. Every reference in PST-A-0002 and PST-A-0003 resolves. Still in
  `v3/OTS parts` (no library PN yet or open check): 10-03609, 4633N79 extrusion (library HWX-0001
  is 4633N77), meanwell-sd-15, RCP-5SPFFH RJ45 coupler, rocker switch, Tic T825.
- **Fusion, Rev A retired:** 24 Rev A designs in the `plate RESORT` root moved to
  `plate RESORT/Obsolete` with an `OBSOLETE` prefix. Kept in place because other projects use them:
  the Vention frame assembly and its rails, side mounts, spacers and top bearing mount
  (SDL3 Lab Design), and the XL-430 and XM/H-430 motor models. `plate hotel` and `tree topper`
  folders untouched.
- **Next:** G2: Part Number properties (set with the next real save of each design), E-stop connector, Tic screw terminals, home cam vs SS-5,
  alignment marks, BOM for the 2026-12-11 order.
- **Blocked / unsure:** where per-assembly BOM sources live for a three-assembly repo (rev A has one
  build_document/bom.csv); bom_proposal.csv holds the allocations until then.
- **Time:** not yet logged.

## 2026-12-10: design-agent (agent), with kc
- **Changed:** project brought to minimalQMS 1.0.0 (template rendered beside the repo; missing
  files added, existing ones kept). Plan, requirements and risks updated from the design work of
  2026-12-09/10 (tower hold-down, tray check, Oldham play, 4844N124 gussets). DEV-001 drafted.
  Involvement proposed as balanced so G0 + G1 can be approved before G2.
- **Next:** G0 + G1 review DR-001; then allocate PST part numbers and organize the Fusion CAD.
- **Blocked / unsure:** problem statement, whether the lip ring goes on every build, agent-proposed limits.
- **For the next review:** DR-001.
- **Time:** not yet logged for this project; the sessions of 2026-12-04 to 12-10 are to be estimated.

## YYYY-MM-DD: <who> (human / agent)
- **Changed:** <what, by whom>
- **Next:**
- **Blocked / unsure:**
- **For the next review:**
- **Time:** agent <h> on <activity>; human hands-on <h> on <activity>
