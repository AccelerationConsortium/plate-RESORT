# PST-A-0001 rev A: make files (appendix A02)

Exported 2026-12-12 by the design agent for the G2 review. Each file comes from the Fusion
version listed; that version is the one marked as a milestone after approval.

| PN | Part | Qty per unit | Material | STL | Fusion design and version |
|---|---|---|---|---|---|
| PST-0009 | Hub lip ring half | 2 | PLA (PETG allowed), black | PST-0009_hub_lip_ring_half_rev_A.stl | PST-0009 Hub lip ring half v10 (re-exported 2026-12-23; v2, v3, v4, v7, v8, then v9, before) |
| PST-0009 | Hub lip ring half: reference band inlay, printed with the ring in a second colour (AMS) | 2 | PLA, white (same material as the ring: PLA does not bond to PETG) | PST-0009_hub_lip_ring_half_band_inlay_rev_A.stl | PST-0009 Hub lip ring half v10 |

Print settings: at least 4 walls and 50 % infill for the load-carrying parts (deck, carrier, hub, rail adapters, trays);
default settings for the rest. Final settings and the sliced plates are recorded here at G3, from the parts that passed.

**CAD backup:** each part as `.f3d` (its full timeline), same versions. The top assembly STEP goes here once the top assembly references base v5 and the tower's latest version.

Where a part shows v2, it differs from v1 only in the Part Number property and the description
(set 2026-12-12 so the exports carry the PN); the geometry is unchanged.

**Fixes found in build B001 (revision letter kept, Fusion skill, release step 7):**

- 2026-12-17: the lip ring halves are screwed together at both split lines (a tab on each end, one
  M3 x 10 flat head across each split into an M3 heat-set insert in the other half), and the lip is
  4 mm thick instead of 2.5 mm (PST-0009 v3). Both halves are still the same part. Deck screws M3 x 10
  instead of M3 x 6. Top assembly PST-A-0001 v6. Print flange down, no supports.
- 2026-12-17, later: the ring is stiffer (wall 4.5 mm, a 6 mm rim on the lip, four gussets 20 mm tall),
  and the two-line reference window is one 2.11 mm band, inlaid 0.6 mm in a second colour (PST-0009 v4,
  top PST-A-0001 v7). Every hole is where it was. Load both STLs as parts of one object (they share
  coordinates), or open `PST-0009_hub_lip_ring_half_rev_A.3mf`, which holds both bodies; give the inlay
  the second filament. Print flange down, no supports.
- B001 redline RL-B001-T01 (2026-12-21): the stiffening rim is 2 mm tall instead of 6 mm, so the ring top
  is 4 mm lower (46.8 mm above the deck, 2 mm above the reference band); on B001 the lowest tray touched
  the rim top (PST-0009 v7, top PST-A-0001 v10). The lip, wall, gussets, holes and reference band are
  unchanged. Rings printed from v4 are replaced. Print with tree supports from the build plate only
  (the lip overhangs the wall by 4.5 mm), as the v4 rings were.
- B001, 2026-12-23: the gap between the hub disc top and the lip underside is 1 mm instead of 0.3 mm
  (`lip_gap`; PST-0009 v8, top PST-A-0001 v11). On B001 the lip underside, printed on supports, rubbed the
  hub disc and the tower juddered; kc, 2026-12-22: "Yes, I loosened the ring and the jitter went away."
  The lip, the band and the ring top are each 0.7 mm higher (ring top 47.5 mm above the deck); lip
  thickness, rim, wall, gussets and holes are unchanged. Rings printed from v7 are replaced.
- B001, 2026-12-23: the stiffening rim is 1 mm tall instead of 2 mm, with a 30 mm gap in it centred on the
  reference band (`lip_rim_h`, `rim_notch_w`), and the band runs across the whole ring top, from the lip
  inner edge to the wall outer face, through the gap (PST-0009 v10, top PST-A-0001 v13). kc: "I think it
  does help with stiffness. I would keep a very small upper lip. But it also blocks my view when I try to
  do the testing for the offset." "Bigger notch around both sides of the white tick?" "In the XY plane,
  since we have a notch it can go all the way through there." Ring top 46.5 mm above the deck.
- 2026-12-17: ring material PLA (PETG allowed); it is not heated. kc: "It needs to be PETG? This one can be PLA,
  right? It isn't really heated." B001 rings sliced in PLA Matte black with a PLA Basic white inlay.
