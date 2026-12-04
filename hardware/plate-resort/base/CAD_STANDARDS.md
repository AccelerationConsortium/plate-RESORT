# Kelvin's Fusion CAD standards

Read this before any CAD work in this repo, whichever agent does it.

## Part modelling
- Design parts as symmetric as possible; first sketch at the origin, symmetric about the base planes.
- Parts are 3D printed unless stated otherwise.
- Printed-to-printed mating clearance is driven by a user parameter. Keep user parameters to key design drivers only.
- Fully constrained sketches, always. One sketch per feature.
- Avoid over-dimensioning; use constraints over dimensions; follow the datasheet's dimensioning scheme.
  Hole patterns: dimension hole-to-hole spacing both ways on a construction rectangle, then locate the
  pattern centre to one easy datum. Never dimension each hole from the arbitrary part origin.
- Sketch on existing body faces; use construction planes only where no suitable face exists.
- Holes are Fusion hole features, not extrude cuts. Prefer to-face extents over fixed depths.
- Fillets and chamfers at the end of the timeline where possible.
- Parts should flow: blend inside corners with fillets, keep adjoining top faces flush.
- Every custom part is its own Fusion file, xref'd into the assembly. No local components.
- Assemblies use joints, never Move. Each component insert is followed immediately by its joint(s).
- Opaque appearances only (windows: clear with a very light blue tint).

## Fasteners
- On hand: M3 and M4 pan + flat in 6, 10, 15, 20, 25 mm; M6 in 10 and 15 mm; M2 up to 10 mm; M2.5 some.
  Design part thicknesses and insert depths around those lengths.
- Prefer flathead over pan unless function needs pan. Screws from the underside of a part that must sit
  flat get countersunk holes.
- No self-tapping screw holes: machine screws into heat-set inserts.
- Minimise BOM lines: one head/length per size wherever reasonable.
- Heat-set bosses blend into walls with fillets; bosses near the top of a wall are short with a 45 deg
  cone/chamfer underside so they print without supports.

## Heat-set inserts (hole dia / min depth, mm)
| Size | Part # | Hole | Min depth |
|---|---|---|---|
| M2 | 2254-M20X100C-ND | 3.2004 | 3.302 |
| M2.5 | 94180A321 | 3.8608 | 3.4 |
| M3 | TH-M30-SV | 5.2324 | 5.715 |
| M4 | 5519-TH-M40-SV-ND | 5.842 | 5.461 |
| M5 | 5519-TH-M50-SV-ND | 7.6962 | 8.001 |
| M6 | 94180A371 | 8.8646 | 8.382 |
Go a few mm past the minimum depth when the part allows.

## Off-the-shelf parts
- Use real STEP files (McMaster non-threaded version by default). If none exists, model from a drawing
  supplied by Kelvin. Never guess OTS dimensions; ask.
- OTS files go in the project's `OTS parts` subfolder; assembly and custom parts in the root.

## Hardware on hand
- McMaster 4844N123 T-slot corner brackets (for 25 mm 4633N78 rail).
