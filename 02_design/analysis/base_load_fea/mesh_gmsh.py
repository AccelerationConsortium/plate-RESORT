import gmsh, numpy as np, json
P = r"C:\Users\kthch\Documents\github\plate-resort\02_design\as_found\cad\base_parts"
groups = [[("carrier","turntable_carrier v4",58.0,8.0),("deck","base_deck v12",52.0,7.0)],
          [("shell","base_shell v18",-28.0,13.0),("floor","base_floor v14",-34.2,15.0)]]
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.option.setNumber("General.NumThreads", 2)
gmsh.model.add("m")
partvols = {}; sizes = {}
for g in groups:
    ents = []
    for name, f, tz, h in g:
        v = gmsh.model.occ.importShapes(P + "\\" + f + ".step")
        gmsh.model.occ.translate(v, 0, 0, tz)
        ents.append((name, v, h))
    out, omap = gmsh.model.occ.fragment(ents[0][1], ents[1][1])
    k = 0
    for name, v, h in ents:
        vols = []
        for _ in v:
            vols += [t for d, t in omap[k] if d == 3]; k += 1
        partvols[name] = vols; sizes[name] = h
gmsh.model.occ.synchronize()
print({k: v for k, v in partvols.items()})
for name, vols in partvols.items():
    pts = gmsh.model.getBoundary([(3, t) for t in vols], recursive=True, oriented=False)
    gmsh.model.mesh.setSize(pts, sizes[name])
gmsh.option.setNumber("Mesh.MeshSizeMax", 15)
gmsh.option.setNumber("Mesh.MeshSizeMin", 5)
gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
gmsh.option.setNumber("Mesh.Algorithm3D", 1)
gmsh.model.mesh.generate(3)
tags, xyz, _ = gmsh.model.mesh.getNodes()
xyz = xyz.reshape(-1, 3)
print("nodes", len(tags))
order = [0,1,2,3,4,5,6,7,9,8]
with open("mesh.inp", "w") as f:
    for t, p in zip(tags, xyz):
        f.write("N,%d,%.5f,%.5f,%.5f\n" % (t, p[0], p[1], p[2]))
    mat = {"carrier":1,"deck":2,"shell":3,"floor":4}
    ne = 0
    for name, vols in partvols.items():
        f.write("MAT,1\nTYPE,1\nREAL,%d\n" % mat[name])
        for v in vols:
            et, etags, en = gmsh.model.mesh.getElements(3, v)
            for ty, conn in zip(et, en):
                assert ty == 11, ty
                c = conn.reshape(-1, 10)[:, order]
                for r in c:
                    f.write("E,%d,%d,%d,%d,%d,%d,%d,%d\nEMORE,%d,%d\n" % tuple(r)); ne += 1
        print(name, "vols", vols, "ne", ne)
print("elements", ne, "maxnode", int(tags.max()))
json.dump({"maxnode": int(tags.max())}, open("mesh.json", "w"))
gmsh.finalize()
