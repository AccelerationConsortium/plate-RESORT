"""Mesh the 225 mm base for MAPDL. Usage: python mesh_gmsh.py ribs|noribs|v2 [size_factor]
v2 = layout of 2026-12-09: deck v19 (no ribs), shell v21, floor v22 (square, standoff pads).
Writes mesh_<variant>_<factor>.inp (nodes, SOLID187 elements; REAL 1 carrier, 2 deck, 3 shell, 4 floor)."""
import gmsh, sys, json, os
var = sys.argv[1]; fac = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "step")
if var in ("v2", "v2ribs", "v2ring"):
    deck, shell, floor = "base_deck v19", "base_shell v21", "base_floor v22"
else:
    deck, shell, floor = "base_deck v18" + ("" if var == "ribs" else " no ribs"), "base_shell v20", "base_floor v17"
# (name, STEP file, z offset in the assembly, element size mm)
groups = [[("carrier", "turntable_carrier v5", 58.0, 8.0), ("deck", deck, 52.0, 5.0)],
          [("shell", shell, -28.0, 10.0), ("floor", floor, -34.2, 12.0)]]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.option.setNumber("General.NumThreads", 2)
gmsh.model.add("m")
partvols = {}; sizes = {}
for g in groups:
    ents = []
    for name, f, tz, h in g:
        v = gmsh.model.occ.importShapes(os.path.join(P, f + ".step"))
        if name == "deck" and var in ("v2ribs", "v2ring"):
            # study only, not in the CAD: 7 ribs 4 x 15 mm under the deck, spanning from the carrier
            # (r 45) to 3 mm inside the wall (r 105); the two front ribs stop at r 78, behind the panel parts
            import math
            boxes = []
            for ang, r1 in ((0, 105), (60, 78), (120, 78), (180, 105), (-150, 105), (-90, 105), (-30, 105)):
                b = gmsh.model.occ.addBox(45, -2, -15, r1 - 45, 4, 15.2)
                gmsh.model.occ.rotate([(3, b)], 0, 0, 0, 0, 0, 1, math.radians(ang))
                boxes.append((3, b))
            if var == "v2ring":   # ring rib 4 x 15 mm at r 43-47 that the radial ribs butt into
                o = gmsh.model.occ.addCylinder(0, 0, -15, 0, 0, 15.2, 47)
                i = gmsh.model.occ.addCylinder(0, 0, -15.1, 0, 0, 15.4, 43)
                ring, _ = gmsh.model.occ.cut([(3, o)], [(3, i)])
                boxes += ring
            v, _ = gmsh.model.occ.fuse(v, boxes)
        gmsh.model.occ.translate(v, 0, 0, tz)
        ents.append((name, v, h * fac))
    out, omap = gmsh.model.occ.fragment(ents[0][1], ents[1][1])   # bonded within a group
    k = 0
    for name, v, h in ents:
        vols = []
        for _ in v:
            vols += [t for d, t in omap[k] if d == 3]; k += 1
        partvols[name] = vols; sizes[name] = h
gmsh.model.occ.synchronize()
for name, vols in partvols.items():
    pts = gmsh.model.getBoundary([(3, t) for t in vols], recursive=True, oriented=False)
    gmsh.model.mesh.setSize(pts, sizes[name])
gmsh.option.setNumber("Mesh.MeshSizeMax", 15 * fac)
gmsh.option.setNumber("Mesh.MeshSizeMin", 3)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
gmsh.option.setNumber("Mesh.Algorithm3D", 1)
gmsh.model.mesh.generate(3)
tags, xyz, _ = gmsh.model.mesh.getNodes()
xyz = xyz.reshape(-1, 3)
order = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
fn = "mesh_%s_%g.inp" % (var, fac)
ne = 0
with open(fn, "w") as f:
    for t, p in zip(tags, xyz):
        f.write("N,%d,%.5f,%.5f,%.5f\n" % (t, p[0], p[1], p[2]))
    mat = {"carrier": 1, "deck": 2, "shell": 3, "floor": 4}
    for name, vols in partvols.items():
        f.write("MAT,1\nTYPE,1\nREAL,%d\n" % mat[name])
        for v in vols:
            et, etags, en = gmsh.model.mesh.getElements(3, v)
            for ty, conn in zip(et, en):
                assert ty == 11, ty
                for r in conn.reshape(-1, 10)[:, order]:
                    f.write("E,%d,%d,%d,%d,%d,%d,%d,%d\nEMORE,%d,%d\n" % tuple(r)); ne += 1
print(fn, "nodes", len(tags), "elements", ne, {k: len(v) for k, v in partvols.items()})
gmsh.finalize()
