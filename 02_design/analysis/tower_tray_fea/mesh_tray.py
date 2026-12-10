"""Mesh one tray unit of well_plate_tray_multiple v2 (lowest tray: spine z 0-50, shelf z 46-50, lip 50-53).
Usage: python mesh_tray.py [size_mm] [step file in step/] [tag]. Writes mesh_tray_<tag><size>.inp (N/E commands, SOLID187).
PST-0007 v4 (2026-12-10): gusset starts 25 mm above the floor; run with tag v4_."""
import gmsh, sys, os
h = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
step = sys.argv[2] if len(sys.argv) > 2 else "well_plate_tray_multiple v2 5 trays.step"
tag = sys.argv[3] if len(sys.argv) > 3 else ""
here = os.path.dirname(os.path.abspath(__file__))
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.option.setNumber("General.NumThreads", 2)
gmsh.model.add("tray")
v = gmsh.model.occ.importShapes(os.path.join(here, "step", step))
box = gmsh.model.occ.addBox(-80, -100, -1, 160, 110, 54.5)        # z -1 .. 53.5: one tray unit
out, _ = gmsh.model.occ.intersect(v, [(3, box)])
gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeMin", h / 3)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
gmsh.option.setNumber("Mesh.Algorithm3D", 1)
gmsh.model.mesh.generate(3)
tags, xyz, _ = gmsh.model.mesh.getNodes(); xyz = xyz.reshape(-1, 3)
order = [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]
fn = os.path.join(here, "mesh_tray_%s%g.inp" % (tag, h)); ne = 0
with open(fn, "w") as f:
    for t, p in zip(tags, xyz):
        f.write("N,%d,%.5f,%.5f,%.5f\n" % (t, p[0], p[1], p[2]))
    f.write("MAT,1\nTYPE,1\nREAL,1\n")
    for d, vt in gmsh.model.getEntities(3):
        et, _, en = gmsh.model.mesh.getElements(3, vt)
        for ty, conn in zip(et, en):
            assert ty == 11, ty
            for r in conn.reshape(-1, 10)[:, order]:
                f.write("E,%d,%d,%d,%d,%d,%d,%d,%d\nEMORE,%d,%d\n" % tuple(r)); ne += 1
bb = gmsh.model.getBoundingBox(-1, -1)
print(os.path.basename(fn), "nodes", len(tags), "elements", ne, "bbox", [round(x, 1) for x in bb])
gmsh.finalize()
