# Work log

Check-ins and notable working decisions (SOP-003 §7). Newest at the top. Not approvals.

## 2026-12-23: design agent (agent), lip ring rim 1 mm with a sight gap at the band (B001)
- Relayed by the plate resort session. kc: "I think it does help with stiffness. I would keep a very small
  upper lip. But it also blocks my view when I try to do the testing for the offset." "Yeah, bigger notch
  around both sides of the white tick?" "White mark extend all the way." "No, not full height. I mean in
  the XY plane: since we have a notch it can go all the way through there."
- **Changed (agent, Fusion):** PST-0009 v9, then v10 the same day.
  - `lip_rim_h` 2 to 1 mm. Ring top 46.5 mm above the deck.
  - A gap cut through the rim, centred on the reference band, down to the lip top (`rim_notch_w`,
    `rim_sight_notch_cut`): 12 mm in v9, 30 mm in v10 (14 mm clear on each side of the band). Chosen over
    a chamfer: a chamfer on a 1 mm rim changes almost nothing.
  - v10: the band runs from `window_check_r` (inside the lip edge) to the wall outer face, 9.5 mm long
    instead of 6 mm; width and 0.6 mm depth unchanged. The pass rule still reads at the lip edge.
  - `lip_gap` 1 mm, `lip_t` 4 mm, wall, gussets and holes unchanged.
  - PST-A-0001 v13: no interference at the ring. Make files re-exported; README and BOM note updated.
- **Tray clearance (estimate, stack in the first slot, not measured):** tray bottom 48.4 mm, ring top
  46.5 mm above the deck: 1.9 mm.
- **Print:** `builds/B001/B001_print_P1S_lip_ring_v10_pla_supports.3mf`: 2 halves, PLA Matte black with a
  PLA Basic white band, tree supports from the build plate only, no prime tower; about 3.3 h, 109 g.
  Sliced only: not opened in Bambu Connect, not printed (needs kc's OK). The v7 plate is superseded; the
  v9 plate was replaced before it was sent and is not kept. The underside of the lip still prints on
  supports, so it will have the same scars as the v4 rings.
- **Time:** agent about 1 h design and print preparation; human none here. Product time.

## 2026-12-23: design agent (agent), lip ring gap over the hub disc 0.3 to 1 mm (B001)
- Relayed by the plate resort session: kc approved raising `lip_gap` to 1 mm. kc, 2026-12-22: "Yes, I
  loosened the ring and the jitter went away." On B001 the supported lip underside rubbed the hub disc
  (about 7 Hz stick-slip, about 0.5 mm at the trays).
- **Changed (agent, Fusion):** PST-0009 v8: `lip_gap` 0.3 to 1 mm; lip underside 41.5 mm, ring top
  47.5 mm above the deck (+0.7). Lip thickness, 2 mm rim, wall, gussets, holes and band unchanged.
  PST-A-0001 v11: no interference at the ring. Make files re-exported (ring STL, inlay STL, 3MF, f3d);
  README and BOM note updated. RL-B001-T01, the design notes and the print log are left to the B001 session.
- **Tray clearance:** with the lowest stack in the rail's first slot (read from the photos, not confirmed),
  the tray bottom is 48.4 mm above the deck: 0.9 mm above the ring top (was 1.6 mm with v7). The model
  still has the stack one slot higher (25.9 mm clear).
- **Not done:** nothing sliced or printed for v8 (needs kc's OK). The v7 plate is superseded.
- **Time:** agent about 0.4 h design; human none here. Product time.

## 2026-12-21: design agent (agent), lip ring rim lowered to 2 mm (B001 RL-B001-T01)
- kc: "Please redesign it. It's the tray that touches the top of the lip; it needs to be lowered ever so
  slightly. I don't see what it actually does anyway, that upper extrude." "How about just make it 2 mm
  high and we're good, if it helps with stiffness." "Print it at home please. Headache."
- **Changed (agent, Fusion):** PST-0009 v7: stiffening rim 6 to 2 mm, ring top 4 mm lower (46.8 mm above
  the deck); nothing else changed (v5 had 3 mm, v6 no rim, both superseded the same day). PST-A-0001 v10:
  PST-0009 v7 and base v12; no interference at the ring. Make files re-exported (ring STL, inlay STL,
  3MF, f3d); make-files README, BOM note and design notes updated.
- **Print:** `builds/B001/B001_print_P1S_lip_ring_v7_pla_supports.3mf`: 2 halves, PLA Matte black with a
  PLA Basic white band, tree supports from the build plate only, no prime tower (the settings of the v4
  plate that printed); about 3.3 h, 110 g. Sliced with the playbook's `slice_bambu.py` (main) plus
  those support settings and fixed part positions, because auto-arrange failed with supports on. Opened
  in Bambu Connect for headache (black in AMS slot 3, white in slot 1); kc presses Print. The print log
  is kept by the B001 session.
- **Found:** the model does not show the tray contact (lowest tray 26.6 mm above the ring). From the
  B001 photos, the unit's lowest tray stack hangs from the rail's first slot, one slot lower than the
  model; that gives 2.4 mm of overlap with the v4 ring and 1.6 mm of clearance with v7. Not confirmed by kc.
- **Open:** RL-B001-23 three-way WAGOs (ECJ-0026): WAGO's CAD portal needs kc's sign-in.
- **Time:** agent about 1.5 h design and print preparation; human about 10 min. Product time.

## 2026-12-18: design agent (agent), B001 CAD redlines
- kc (relayed by the B001 session): "Pass it along to the redesign base deck session then." Redlines
  RL-B001-T01, T02, T04, T07, 15 and 23 (records in `builds/B001/` on the B001 branch).
- **Changed (agent, Fusion):**
  - HWM-0002 v2: black (RL-B001-15). HWS-0003 v2: white (RL-B001-T07). Both shared OTS corrections; their
    Part Number property held an upload timestamp and now holds the PN; descriptions filled.
  - PST-A-0003 Tower v4/v5: nuts at the TOP end of their slots, trays +11.7 mm, adapters -11.7 mm, rails
    re-jointed and still on the hub (RL-B001-T02); 1 screw and 1 T-nut per adapter (RL-B001-T04); v5 takes
    HWS-0003 v2. Interference: press fits only.
  - PST-A-0001 Plate Resort v8: tower v5, `RG_tower` rebuilt.
  - PST-A-0002 Base v12: +Vin has one ring terminal (ECJ-0025 6 to 5); HWM-0002 v2.
  - Design notes section 15 (nut comb): TOP-end correction.
- **Open:** RL-B001-T01 (lip ring 2-3 mm lower): the CAD shows 22.6 mm from the ring top to the lowest tray
  and 27.3 mm to the lowest nut, so it does not show the contact seen on B001; asked kc which part touches
  before cutting (option: rim 6 to 3 mm). RL-B001-23 three-way WAGOs: ECJ-0026 needs WAGO's STEP; asked kc
  to approve the download. Top assembly still references base v11 until then.
- **Found:** the tower CAD uses HWN-0014 T-nuts; the BOM uses HWN-0015 since 2026-12-11 (no HWN-0015 model).
- **Time:** agent about 1.5 h design (CAD); human about 5 min. Product time.

## 2026-12-17: design agent (agent), lip ring stiffened, one-band window (B001)
- kc (relayed by the B001 session): "Can you make it more rigid? Holes stay the same but other ring
  add more rigidity." kc, here: "No, let's reprint this not with two lines, but one thick line, where
  it can be touching. That's both easier to print and easier to read. We could even do a second
  colour with AMS."
- **Changed (agent, Fusion):** PST-0009 v4: wall 4.5 mm, 6 mm rim on the lip, 4 gussets; the two-line
  window is one 2.11 mm band inlaid 0.6 mm as its own body. Top PST-A-0001 v7. Every hole unchanged.
  Ring STL, inlay STL, two-body 3MF and f3d exported; README, BOM note, REQ-013 test, checks F2 and
  T12, design notes 10.4 updated.
- **Next:** kc picks the band colour and prints the two halves (flange down, no supports).
- **Not checked:** ring strength; gussets have no root fillets.
- **Time:** agent about 0.8 h design, 0.2 h documentation; human about 10 to 15 min (questions on the
  window). Product time.

## 2026-12-17: design agent (agent), lip ring halves screwed together (B001)
- kc (relayed by the plate resort session): "I would like to be able to screw in the lip ring half.
  Ideally just this part gets changed but anything we can do to make this more secure would be nice."
- **Changed (agent, Fusion):** PST-0009 Hub lip ring half v3: a tab at each split line with one
  M3 x 10 flat head across the split into an M3 insert, lip 2.5 to 4 mm (design notes 10.4).
  PST-A-0001 Plate Resort v6: ring v3, deck screws HWB-0006 to HWB-0007 (6), plus 2 HWB-0007 and
  2 HWN-0008 at the splits, all jointed. Hub, deck and tower unchanged; base unchanged. Ring STL
  and f3d re-exported; top bom.csv, step 4, check F1 and RISK-007 updated.
- **Checks:** lip clears every rotating part by 21.6 mm through a full turn; tabs and driver path
  clear within 35 mm; interference only the insert press fits and head seating.
- **Next:** kc reviews, then reprints the two halves (flange down, no supports). The build document
  (03_build_package) is regenerated by the B001 session with its other changes.
- **Not checked:** ring strength under a knock.
- **Time:** agent about 1.3 h on design (CAD) and 0.3 h on documentation; human hands-on none (kc
  away). Product time, by the agent's reading.

## 2026-12-17: design agent (agent), converter ring terminals modelled (B001)
- kc, 2026-12-16 (relayed by the B001 session): "Connectors shouldn't be ghost designs. They can be
  imported because I think we would have been able to see interference of the fork had it been in there."
- **Changed (agent, Fusion):** ECJ-0025 Ring terminal M3 22-16 AWG red v4 in `OTS library/ECJ`, from
  TE's STEP for 8-31880-1 (downloaded 2026-12-16 with kc's OK; kc accepted TE's ECAD model terms),
  recoloured red sleeve and tin-look metal. ECW-0013 Patch cable Cat6 slim 15 cm (ghost) v1 in
  `OTS library/ECW`. PST-A-0002 Base v10 (ECW-0003 ghost replaced by ECW-0013, six ECJ-0009 fork
  ghosts removed) and v11 (six ECJ-0025 jointed to the SD-15A-05 screw seats: two stacked on each
  12 V input, one on each 5 V output). PST-A-0001 Plate Resort v5 (base reference v11).
- Base v9 was saved by mistake into a stale v7 copy held open by kc's xArm scratch layout, so v9 has
  the switch back on the panel side. v10 was saved from v8 and replaces it; its description says so.
- **Interference (base v11, rings vs converter, barriers and shell):** ring tongues overlap the
  converter model's screw heads, which the supplier model draws seated on the plate (expected, a
  model simplification). The lower rings' sleeves sit about 1 mm into the terminal block's front
  lip, so the real rings tilt up slightly. The two stacked rings on each input overlap each other when
  modelled flat; the real upper ring rides up on the lower one, and the space above the terminal row
  is clear up to the deck. No ring touches a barrier (tongue 5.54 mm, barriers 6.62 mm apart).
- **CAD BOM check (base v11):** ECJ-0025 6 and ECW-0013 1 match the B001 base bom.csv. Differences
  already known: HWB-0003 8 in CAD against 4 (HWB-0003 stands in for HWB-0037), and HWB-0029,
  HWM-0002, -0003, -0004 and -0006 are modelled in the base but listed on the top BOM.
- **Next:** the B001 session sets `cad_source` for ECJ-0025 and ECW-0013 in the base bom.csv and drops
  the "ghost design still ..." notes; the parts library gets `model` and `model_source` for both
  (PR #52 branch) and their rows in the private `models.csv`.
- **Time:** agent about 1.5 h on design (CAD) and 0.2 h on documentation; human hands-on about 0.1 h
  (the TE download approval, the terms, and handing Fusion back). Product time, by the agent's reading.

## 2026-12-16: design agent (agent), CAD for B001 redlines RL-B001-18 and RL-B001-08
- **Changed (agent, Fusion):** limit switch moved to the motor-controller side for the deck reprint
  (design notes section 16). PST-0003 Base deck v3 (wire window and mount inserts turned 180 deg),
  PST-0010 Limit switch mount v3 (`switch_travel` 4 mm: up-down adjustment), PST-A-0002 Base v8,
  PST-A-0001 Plate Resort v4 (tower turned 180 deg to show home). Deck and mount STL and f3d
  re-exported into the A02 make files; revision stays A (a fix found in B001).
- kc, 2026-12-16 (B001 session): "Priority is to reprint the deck. That limit switch position must be
  swapped. Let's make sure it gets reprinted tonight." Nothing printed by the agent.
- Base v8 and top v4 were saved on top of kc's base v7 and top v3 (moving and hiding only, which kc
  said could be discarded); nothing in either is hidden and every joint is healthy.
- **Next:** kc slices and prints the deck v3 (same settings as the B001 deck); the B001 session updates
  base steps 9 and 16, W5 in wiring.csv and the top-assembly window step; redlines RL-B001-08 and
  RL-B001-18 answered there with the text this session hands over.
- **Blocked / unsure:** whether home must face the robot (if so, the cam moves and the hub is
  reprinted). Not updated: `agent-models.csv` in the private playbook (it has uncommitted changes on
  another branch).
- **Time:** agent about 1.5 h on design (CAD) and 0.3 h on documentation; human hands-on about
  0.1 h on design (messages relayed through the B001 session). Product time, by the agent's reading.

## 2026-12-14
- **G2 approved** (DR-002, kc: "im happy with g2 lets approve"). Build documents set to Approved for
  build. Findings G2-F1 to F7 and F9 closed; G2-F8 (thermal protector DC rating, before the order)
  and G2-F10 (fit items, at the first build) open.
- Callout and dashed-line positions fixed on views captured after a Fusion display-scale change.
- 23 stale agent worktrees removed from the github folder; rulebook PR #89 (worktree rule) merged.
- kc started printing the base in PETG; finds the half-printed part flexible.
- G2-F8 closed: the protector's DC rating accepted as is (kc). Merged sub-branches `qms/as-found`,
  `qms/bom-proposal`, `qms/design-notes` and `feat/v3-bringup` deleted (no commits outside the gate
  branch). PR #7 into `main` closed unmerged (kc); the work stays on `qms/g0-g1-review`.
- Milestones `<PN> rev A` marked on the exported versions of 10 custom parts: PST-0001 v2, 0002 v11,
  0003 v2, 0004 v2, 0005 v27, 0006 v13, 0008 v2, 0009 v2, 0010 v2, 0011 v1. Not marked:
  - PST-0007 v6: a configured design; the API cannot milestone it.
  - PST-A-0001, 0002, 0003: kc saved newer versions (top v3, base v7, tower v3, 2026-12-14
    13:29 to 13:31, no description) after the exported v2, v6, v2.
- kc: today's assembly saves (top v3, base v7, tower v3) were only moving and hiding, and can be
  discarded; rev A is the exported top v2, base v6, tower v2.
- The API marks a milestone only on a design's latest version, whichever version is asked for:
  `PST-A-0001 rev A` landed on top v3, not v2. To fix by hand in the Data Panel: remove it from
  v3, mark top v2, base v6, tower v2 and PST-0007 v6 (a configured design, refused by the API).
- **Next:** those four milestones (kc); top assembly STEP.

## 2026-12-12: design-agent (agent), with kc
- **Changed:** G2 package drafted. `bom.csv` filled from the BOM proposal with callouts (A custom,
  B bought, C wire-making, H hardware; 76 lines, steps match). `build_document.py` writes the
  instruction (text only), A01, A02, A03 and A04 into `03_build_package/`. A03 has P1 to P8,
  F1 to F4 and T1 to T13. Operating and service guide outline. As-found inventory (DR-001 A-001)
  built from the proposal's old refs: 69 lines. RISK-005 control reworded for the jumper plugs
  and a software homing limit (kc: a loose plug only means the switch reads open). DR-002 drafted
  with a review copy in Claude Docs; independent review by a fresh subagent.
- **Fusion:** the 10 custom parts opened one at a time (the photoreactor session had its
  assembly open with unsaved changes, so the heavy top assembly was left closed). Part Number and
  description set where missing and saved (PST-0001, 0003, 0004, 0008, 0009, 0010 now v2); STL and
  `.f3d` exported from each. Top assembly still references base v1; its STEP is not exported.
- **Later (kc):** build package split into three build documents, base, tower and top, each in
  its own folder, with a purchasing BOM (A01 flat) generated for the top; quantities match the
  earlier single BOM. Rulebook PR #88 makes this the rule (not merged). Independent review raised
  G2-F1 to G2-F10 (open). Paused here: Fusion busy with other work.
- **Next:** picture-led instructions for the three documents, starting from the old drafts in
  `hardware/plate-resort/base/assembly/drafts/` (check their corrections first); dispositions
  for G2-F1 to F10 (column markers on the rails and labels on trays, no tray configurations;
  thermal protector: raise the limit for parts on the motor to 70 C or a 60 C protector, and
  confirm its DC rating); BME280 to the DigiKey cart; then kc's G2 approval and the order; top
  assembly references and STEP; milestones.
- **Pictures (kc: before G2 approval):** every step of the three instructions has a CAD picture with
  callout bubbles by BOM ref, and each document has a cover picture. Captured from base, tower and
  top (latest versions) by scripts kept in `02_design/build_document/capture/`; designs closed
  without saving (visibility only). Not done from the skill: parts gallery, separate wire
  pictures, the CAD access and routing checks. Ghost parts point at the part they sit on.
- **Joints hidden (kc):** each joint in the tower (296), base (90) and top (9) was switched on one
  by one, so glyphs showed even with the Joints folder off (one on the tower end cap). Hidden and
  saved: tower v2, base v6, top v2. The top now references base v6 and tower v2 (was v1 and v1);
  all joints healthy. Tower and top pictures recaptured. 18 joints refuse to hide individually
  (Fusion error); their folder is off, and nothing shows.
- **Parts pictures and exploded view (kc):** each parts-list line has a CAD picture (sub-assemblies
  use their cover; ghosts say "no model"; HWB-0037 and HWN-0015 have none, the CAD has stand-ins).
  Top step 3 shows the bearing stack exploded (parts shifted only for the picture; base closed
  without saving). Cover pictures keep their aspect ratio.
- **Next:** kc reviews the pictures and marks corrections; then the G2 approval.
- **Next pooled order (kc, 2026-12-12):** test E-stop: a second M12 plug (ECJ-0007) and a cheap
  normally closed pushbutton on a short 2-core cable. Not on the December order; the shorting
  plug can test REQ-012 until then.
- **Time:** agent about 3 h on design (G2 package), 0.5 h on qms (rulebook PR #88); human hands-on about 25 to 35 min.

## 2026-12-11: design-agent (agent), with kc
- **Changed:** inlet fuse and holder dropped (kc): BOM, REQ-014, RISK-010, notes. BME280 board
  mounted in the base CAD (v55) with 2 inserts and 2 M3 x 6 button heads (BOM: HWN-0008 to 15,
  HWB-0011 x 2 added). 12 ghost designs made, 23 ghost occurrences in the base. Part Number set
  on 16 designs. Library: 12 parts model = ghost.
- **Later the same session:** top assembly v18 (base v55). Then, on kc's word, the BME280 moved
  from under the deck to the floor (floor v26, deck v24, base v56, top v19) and the Pi 5 moved
  8 mm toward the centre for a 90 deg USB adapter.
- **Decided by kc, late 2026-12-11:** a wall adapter rated as a limited power source goes on the
  BOM (now ECP-0004, MEAN WELL GST36U12-P1J; datasheet: passes LPS); a second Qwiic cable (ECW-0001
  x 2); reconcile fasteners from the CAD; the BME280 position and the Pi position stand. Done in
  records only; the CAD is not changed yet.
- **Done after that (same session):** base v60 and top v20: ECP-0004 ghost in place of ECP-0003,
  second ECW-0001 ghost; 31 base designs have descriptions (what it is, manufacturer and MPN,
  supplier PN) and the base points at their new versions. BOM fasteners reconciled with the CAD
  and the 2026-12-09 standoff decision: HWB-0017 12, HWB-0007 8, HWN-0008 14, HWS-0002 3,
  HWS-0004 dropped, HWS-0005 3, HWB-0018 3, HWB-0029 4 added. Playbook PR #42 (names, descriptions).
- **Browser names and grouping (kc, later 2026-12-11):** 12 off-the-shelf designs that showed a
  supplier name (10-03609, 9889T207 ..., tic-t825-..., 8961K96 ..., and others) were replaced by Save As copies named by PN;
  the old uploads are marked OBSOLETE and moved to OTS library/Obsolete. Custom parts and the three assemblies then got the same fix on kc's
  word, before any milestone exists (design notes, "Fusion designs renamed by PN"). The tray stack shows `5 trays` because it is a configuration row; the API
  cannot rename it. Base v66, tower v23, top v21: browser is Custom parts / OTS parts
  (Electronics, Mechanical, Fasteners, BOM only); all joints healthy. HWX-0002 Part Number set.
  Grounding the floor conflicted with J_floor_to_shell and was undone: what fixes the base is
  still to be checked. Playbook PR #42 updated (STEP product name via step_reduce --name,
  Mechanical group, crash note).
- **Wiring and assembly draft (2026-12-11):** `02_design/build_document/wiring.csv` (12 runs),
  `steps.json` (7 built wires, 31 steps; text only, no renders) and `check_steps.py`. Every BOM
  line is used in the steps at its BOM quantity except ECJ-0001 (BOM 2, used 1). The steps need
  parts the BOM does not have: 2 quick-connect receptacles 0.187 in for the rocker, an inline
  splice, a USB micro-B to A cable (controller to Pi), 3 more M4 inserts (floor pads), 2 more
  forks, 1 more 0.25 mm2 ferrule, cable tie, Kapton tape, magnet adhesive. For kc to decide;
  the BOM is not changed.
- **BOM gaps closed (kc, 2026-12-11):** 6 new library parts (ECW-0004, ECJ-0017, ECJ-0013,
  HWX-0009, HWT-0001, HWA-0002; library PR #42) and 4 quantity changes on the BOM (design notes,
  "Wiring walk-through"). `check_steps.py`: 77 BOM lines, 0 differences. Airtable purchases show
  lab stock of WAGO 221 assortments, 15 cm USB micro-B cables, Loctite 401, Kapton tape and cable
  ties; the quick-connects kc bought (McMaster 4916K81) are 0.110 in, not the rocker's 0.187 in.
  Nothing added to the pooled order: kc wants a review document first.
- **CAD:** 6 ghost designs made in `OTS library` (ECW-0004, ECJ-0017, ECJ-0013, HWX-0009,
  HWT-0001, HWA-0002; new subfolder `HWT`) and inserted in the base's `BOM only` group, with 2 more
  ECJ-0009, 1 more ECJ-0002 and 1 more ECJ-0001; base saved as v2, all joints healthy. Not done:
  the top assembly still references base v1, and the 3 floor inserts were added later the same day (base v3).
- **Order review:** a Claude Doc, "Plate resort: order review, December pooled order"
  (https://claude.ai/artifact/F3deNDQQXs7mXmENMbjg1a), lists what to buy, what comes from stock and
  two mismatches on the pooled list (HWB-0032 80 against 96, HWB-0028 80 against 24) for kc.
- **Order decisions (kc, 2026-12-11):** `needs/plate-resort.csv` on the December pooled order
  rewritten to 24 lines: 5 kept (HWS-0005, HWX-0008, HWB-0018, HWB-0029, ECP-0004); 4 removed as on
  hand (HWN-0013, HWB-0028, HWB-0032, HWN-0008; HWN-0009 also on hand); 16 added on kc's list
  (ECX-0002, ECX-0003 x2, ECM-0007 x2, ECJ-0006, ECJ-0007, ECS-0001 x2, ECM-0001, ECW-0001 x5,
  ECW-0003 x2, ECJ-0003/-0010/-0011 x10, HWM-0006, HWN-0001 pack, HWX-0007, HWX-0004); forks and
  both ferrules x10. Bare hookup wire is not on the BOM yet (kc: later). Five lines have no supplier
  PN or price in the library yet: ECP-0004, ECM-0007, ECJ-0006, ECJ-0007, ECS-0001.
- **T-slot nut:** the BOM line changes from HWN-0014 to the economy nut HWN-0015 (McMaster 4976N24,
  lab stock). The tower CAD still shows the HWN-0014 models.
- **Part number clash:** the 0.187 in receptacle was renumbered ECJ-0012 to ECJ-0017, because
  ECJ-0012 was allocated earlier the same day on the library branch `parts/photoreactor-fans`.
  The ghost design was remade under ECJ-0017 and the old one moved to `OTS library/Obsolete`.
- **Parts library on `main`:** by the library's rule (new parts go straight to `main`), the part
  rows of `parts/pst-g2`, `parts/hws-35mm-mf`, `parts/hwm-6809-bearing` and
  `parts/photoreactor-fans` were merged into `main`: 138 parts, no duplicate number, no gap,
  `check.py` 0 errors. Only the tools PR (#43) stays open.
- **Carts (2026-12-11):** all 24 pooled lines added to the supplier carts in Chrome, each tagged
  `<PN> PST B001` (build B001; the pooled list says `PST-A-0001 build B001`) where the site has a reference field: Mouser 11 lines (rocker switch moved from
  DigiKey to Mouser), DigiKey 3 (wall adapter, pHAT, thermal protector; not stocked or not sold to
  Canada at Mouser), McMaster 8. Crimp housing and pins (ECJ-0010, ECJ-0011) dropped: W5 is two female-female jumper wires
  (ECW-0005, lab stock) with the 2.8 mm receptacles crimped on the cut ends (kc). Base CAD v5 has 2 ECW-0005 ghosts in their place. Pololu cart emptied. Rocker switch (ECX-0003) taken off the order: kc has the same part in stock. DigiKey cart: 42 old lines from earlier orders moved to Save for Later, so it
  holds only these 3. Nothing ordered; G2 not approved.
  BME280 (474-SEN-15440) is on backorder at Mouser.
- **CAD:** base v3 has the 3 floor inserts (HWN-0009, 11 in all) jointed to the pad holes; base v4
  has the ECJ-0017 ghost. Not done: the top assembly still references base v1; the tower still
  shows HWN-0014 nut models.
- Instruction pictures, version 2 (kc's markup): several views per step (58 in all): top-down views for
  insert steps with a small 3D view, exploded views (magnet, encoder, motor and coupling, limit switch,
  panel, deck, tower nuts, adapters, rail spacers, tray screw, lip ring), close-ups. One leader per part with
  a dot on each instance. Part pictures at a stated scale; to-scale sketches for the 22 parts with no model;
  a diagram per built wire. Captured from base v6, tower v2, top v2, each closed without saving.
- 2026-12-13: nut comb PST-0011 designed (v1) and exported; tower steps 3, 6 and 7 rewritten for nut pitch and
  tray alignment; checks P2 and P4. Each step's parts line now names the parts (short_names.csv).
- **Still open:**
  1. CAD: AS5600 screws are HWB-0003 placeholders for HWB-0037 (no model yet); the floor's 3
     M4 inserts under the standoffs are not in the CAD (HWN-0009 shows 8; the BOM keeps 8 until
     checked). HWB-0029 thread length against the frame is unchecked.
  2. Full CAD BOM read in small pieces; private models.csv rows for the ghosts and ECP-0004;
     reduce the Pi 5 model (271 components, likely why Fusion crashes). Then the G2 package.
  - ECP-0004 still needs its supplier PN and CAD price (DigiKey and Mouser block automated reads).
- **Fastener differences, CAD v55 against the BOM (not changed):** HWB-0003 M2.5 x 6 pan head
  CAD 8, BOM 4 (the AS5600 uses HWB-0037 M2.5 x 8 on the BOM; no model of HWB-0037 yet).
  HWB-0007 M3 x 10 flat CAD 8, BOM 9. HWB-0017 M4 x 10 flat CAD 12, BOM 20. HWB-0018 M4 x 15
  flat CAD 3, not on the BOM. HWB-0029 M6 x 15 flat CAD 4, not on the BOM. HWN-0008 CAD 14,
  BOM 15. Standoffs: CAD 3 HWS-0002 and 3 HWS-0005 (M4 x 35); BOM 4 HWS-0002 and 4 HWS-0004
  (F-F, no model placed).
- **Blocked / unsure:** the adapter's LPS rating (now the only wiring-short control) is
  unconfirmed until its label is checked at inspection.
- **For the next review:** DR-002 (G2).
- **Time:** agent about 2.5 h product (design/CAD); kc about 0.4 h (Fusion restarts, layout calls).

## 2026-12-10 (late night, cleanup): design-agent (agent), with kc
- **Changed:** Fusion folders: `v3` removed; product folder renamed `PST-A-0001 Plate Resort`,
  sub-assembly folders by PN and name, old designs in `Archive - original design`. Tower v19:
  12 rail adapter screws (HWB-0031) and 12 T-nuts (HWN-0014) added. All PST parts and
  assemblies re-saved with sketches and joints hidden; RG_tower rebuilt (top v17).
- **QMS (playbook PR #41, merged on kc's word "merge the skill"):** fusion-cad: relationships
  hidden on save; folders named by PN and name, no version folders. Applied to LSN in Fusion
  (folder renamed, 4 designs re-saved; LSN session told); Photoreactor left to its own session,
  which had unsaved work open (told). About 0.2 h agent, qms.
- **Next:** G2 package.
- **Blocked / unsure:** none.
- **For the next review:** DR-002 (G2).
- **Time:** agent about 1 h (0.6 h product design, 0.4 h Fusion cleanup); kc about 0.1 h. QMS
  (playbook rules) about 0.1 h agent.

## 2026-12-10 (late night): design-agent (agent), with kc
- **Changed:** ECX-0003 rocker switch: Adam Tech's STEP (kc chose it over building from the data
  sheet) replaces the oversized stand-in, v2, checked against the data sheet. Base assembly
  PST-A-0002 v50 (saved by kc after the Fusion MCP link hung mid-edit: reference updated, joint
  deleted) and v51 (rocker rejointed). Library ECX-0003 model = supplier; private models.csv row.
- **Also:** USB-C coupler, cap and cable confirmed dropped (already out of the BOM and CAD since
  2026-12-08). Tic screws changed to M2 x 6 (HWB-0001, kc); floor PST-0005 v23 holes 6 mm deep;
  2 screws added to the base assembly (v52); BOM line F9 updated.
- **Next:** timeline item Group4 in the base
  assembly reports health 5 (seen in v50, not investigated). Then the G2 package.
- **Blocked / unsure:** none.
- **For the next review:** DR-002 (G2).
- **Time:** agent about 0.5 h on design; kc hands-on about 0.1 h (Fusion reset).

## 2026-12-10 (night, continued): design-agent (agent), with kc
- **Changed:** tower PST-A-0003 v13-v16: third PST-0008 rail adapter at z 348.9 with its 4 inserts,
  spacers and screws; 16 HWB-0032 bracket screws (8 into the hub inserts, 8 into the rail);
  interference only at insert press fits and screw threads; references updated. Part Number
  property set on HWX-0002 v2, HWX-0004 v2, HWX-0007 v3, HWN-0013 v2, HWS-0003 v2, PST-0008 v10;
  every tower component has its PN. Library: HWX-0007/0008 model = supplier (PR #42); private
  models.csv rows added. Design notes section 15.
- **Also:** kc downloaded the 5278N52 STEP; HWN-0014 design uploaded (Part Number set on the
  second save) and 8 T-nuts placed in the tower (v17, no interference). The agent's Fusion close
  call closed the other chat's open document 'Photoreactor transmission unit assembly' by mistake.
- **Next:** ask kc: rocker model, USB-C coupler/cap/cable, Tic boss depth.
  Then the G2 package (BOM from CAD, make files, traveller, purchase list, DR-002).
- **Blocked / unsure:** none.
- **For the next review:** DR-002 (G2).
- **Time:** agent about 1 h on design; kc hands-on under 0.1 h (one message).

## 2026-12-10 (night, paused): design-agent (agent), with kc
- **Changed:** BOM updated for kc's batch (3 rail adapters, Pi 8 GB, perfboard and spare HWB-0033 line dropped,
  HWX-0007 black rail, HWX-0008 extended brackets x4 with own screws and T-nuts). Fusion: HWX-0007 black rail
  design (v2); HWX-0008 McMaster 4844N122 supplier model, bracket body only, black (v3); tray stack PST-0007 black (v5);
  tower PST-A-0003 v11 (saved by kc) and v12: rail jointed on the hub top (6 mm float fixed), HWX-0006 gussets
  removed, four HWX-0008 brackets jointed to the hub inserts at r 25 / r 50 mm.
- **Next:** tower: bracket screws (8 HWB-0032 into hub inserts, 8 HWB-0032 + HWN-0014 T-nuts into the rail; HWN-0014
  has no model yet), third PST-0008 rail adapter at z 354.9 with 4 inserts, spacers and screws, interference check.
  Part Number property did not take on HWX-0007, HWX-0002, HWX-0004 (they show the upload timestamp): retry with the
  tower closed, else kc sets them in the Properties dialog. Library: HWX-0007/0008 into private models.csv; the
  HWX-0006 branch is superseded. Design notes for this batch. Ask kc: rocker model (cutout is right, model is
  oversized), USB-C coupler/cap/cable, Tic boss depth. Then the G2 package.
- **Blocked / unsure:** none.
- **For the next review:** DR-002 (G2).
- **Time:** agent about 1.5 h on design; kc hands-on about 0.25 h on design (estimate).

## 2026-12-10 (late evening): design-agent (agent), with kc
- **Changed:** assembly split (tower built on the hub; lip rings and their screws in the top
  assembly; PST-A-0001 v12, base v48, tower v9); tray flat heads cut to 24, threadlocker ghost
  HWA-0001. Tray gusset clears a 25 mm plate with lid (PST-0007 v4). Trays printed in PLA. Tray
  FEA re-run and a five-tray stack FEA (`02_design/analysis/tower_tray_fea/README.md`); REQ-008
  passed on analysis (kc). Home offset set by eye (REQ-013).
- **G2 decisions (design notes section 14):** 2 A slow-blow inline fuse, 100 mm Qwiic cable, 15 cm
  patch cable, fork terminals on the converter, own M6 screws and T-nuts in place of the gusset
  kit hardware, no thermocouple, RJ45 overlap is the model only, front panel in one line.
- **Library (PR #42):** HWN-0014 T-nut, ECS-0002/0003 fuse holder and fuse, ECW-0003 patch cable,
  ECJ-0009 fork terminal, ECJ-0010/0011 crimp housing and pins.
- **Fusion (after kc closed the top assembly):** PST-0004 Base shell v24 (front panel in one
  line), ECX-0002 SS-5T v2 (supplier model), base assembly PST-A-0002 v49 (references updated,
  rocker joint 90 deg, interference checked). Library: ECX-0002 model recorded as supplier.
- **Next:** top assembly picks up base v49 and tray v7 (kc); 12 V adapter label (LPS or Class 2); REQ-014 case
  temperature without a thermocouple; risks (kc); build package and G2 review.
- **Time:** agent about 4 h; kc about 1 to 1.5 h of messages (estimate from the session; correct
  if wrong). Split: product about 3.5 h agent, 1 to 1.5 h kc; qms (library parts) about 0.5 h agent.

## 2026-12-10 (evening): design-agent (agent), with kc
- **Changed:** G2 parts added to the OTS library (PR #42, not merged): ECM-0008 Tic T825 (connectors
  not soldered), ECJ-0005 RJ45 coupler, ECJ-0006/0007 M12 E-stop socket and plug, ECX-0003 rocker,
  ECF-0001 Pi 5 cooler, ECS-0001 thermal protector, HWB-0037 M2.5 x 8. Six models moved from
  `v3/OTS parts` to the shared OTS library under their PNs; that folder is now empty.
- **Safety:** REQ-014 and RISK-010 (stall and overcurrent, for the CSA SPE-1000 field evaluation):
  current-limited drive, thermal protector on the motor in the controller's 12 V feed, certified
  limited-power supply, inlet fuse. FI-004 torque limiter, FI-005 top bearing for the frame.
- **Fusion:** hub alignment marks (PST-0001 v15), lip ring mark (PST-0009 v3), BME280 bosses
  (PST-0003 v22), base assembly updated (PST-A-0002 v45). Part Number properties set on these four.
- **BOM proposal:** G2 parts, regrip tray dropped, top bearing later, M2.5 x 8 row fixed.
- **Next:** E-stop hole (needs the Phoenix STEP and PG9 drawing), home cam (needs the SS-5T model),
  inline fuse part, 12 V adapter LPS check, Tic current limit, build package.
- **Time:** agent about 3 h; kc about 1 to 1.5 h of messages (estimate from the session; correct
  if wrong). Split: product (PST design and records) about 2.5 h agent, 1 h kc; qms (library
  parts, agent-models list) about 0.5 h agent.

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
