# PST-A-0001 rev A: make files (appendix A02)

Exported 2026-12-12 by the design agent for the G2 review. Each file comes from the Fusion
version listed; that version is the one marked as a milestone after approval.

| PN | Part | Qty per unit | Material | STL | Fusion design and version |
|---|---|---|---|---|---|
| PST-0009 | Hub lip ring half | 2 | PETG | PST-0009_hub_lip_ring_half_rev_A.stl | PST-0009 Hub lip ring half v3 (re-exported 2026-12-17; v2 before) |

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
