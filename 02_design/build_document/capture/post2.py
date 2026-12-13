"""Crop the captured views, move callout points into each crop, write views into steps.json;
write part pictures (CAD, to scale) and schematics into pictures/parts with parts.json."""
import json, sys, csv, shutil, re
from pathlib import Path
from PIL import Image, ImageChops
SP = Path(__file__).parent
BD = Path(sys.argv[1])
SCALE = 1.25  # Fusion view coordinates are display-scaled (125 %); the saved image is not
MAP = {"base": "PST-A-0002_base", "tower": "PST-A-0003_tower", "top": "PST-A-0001_plate_resort"}
exec(open(SP / "schematics.py").read())
ths = json.load(open(SP / "th_scale.json"))
def crop(src, dst, m=24):
    im = Image.open(src).convert("RGB")
    box = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).point(lambda v: 255 if v > 12 else 0).getbbox()
    box = (max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, im.size[0]), min(box[3] + m, im.size[1]))
    im = im.crop(box)
    im.save(dst, optimize=True)
    return box, im.size
for name, folder in MAP.items():
    f = BD / folder
    pics = f / "pictures"
    for old in pics.glob("step*.png"):
        old.unlink()
    spec = json.load(open(SP / f"spec2_{name}.json"))
    res = json.load(open(SP / f"res2_{name}.json"))
    if name == "top":
        spec += json.load(open(SP / "spec2_topinbase.json"))
        res.update(json.load(open(SP / "res2_topinbase.json")))
    sj = f / "steps.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    for s in data["steps"]:
        for k in ("img", "w", "h", "callouts"):
            s.pop(k, None)
        s["views"] = []
    for v in sorted(spec, key=lambda v: v["id"]):
        if v["id"] not in res:
            print("missing", v["id"]); continue
        out = f"step{v['id'][-3:]}.png"
        src = SP / res[v["id"]]["img"]
        box, (w, h) = crop(src, pics / out)
        # Fusion's view coordinates follow the display scaling of the window at capture time
        SCALE = 1.25 if Image.open(src).size[0] == 1139 else 1.0
        call = {pn: [[round(min(max(x / SCALE - box[0], 0), w), 1), round(min(max(y / SCALE - box[1], 0), h), 1)] for x, y in pts]
                for pn, pts in res[v["id"]]["pts"].items()}
        tr = [[round(a / SCALE - box[0], 1), round(b / SCALE - box[1], 1), round(c / SCALE - box[0], 1), round(d / SCALE - box[1], 1)]
              for a, b, c, d in res[v["id"]].get("trails", [])]
        data["steps"][v["step"] - 1]["views"].append({"img": f"pictures/{out}", "w": w, "h": h, "size": v["size"],
                                                       "caption": v.get("caption", ""), "callouts": call, "trails": tr})
    data["note"] = ("Pictures are from the CAD. A callout bubble names the BOM line (ref) of a part fitted in that step; "
                    "where a part is used several times, its leader goes to one and a dot marks each. Exploded views show "
                    "parts pulled apart only to make the fit clear. Quantities are per unit.")
    open(sj, "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    pp = pics / "parts"
    shutil.rmtree(pp, ignore_errors=True); pp.mkdir()
    meta = {}
    for r in csv.DictReader(open(f / "bom.csv", encoding="utf-8")):
        pn = r["internal_pn"]
        th = SP / f"th_{pn}.png"
        if th.exists() and pn in ths:
            _, (w, h) = crop(th, pp / f"{pn}.png", 8)
            meta[pn] = {"file": f"pictures/parts/{pn}.png", "w_mm": round(w / ths[pn], 1), "h_mm": round(h / ths[pn], 1), "kind": "cad"}
        elif pn in S:
            (pp / f"{pn}.svg").write_text(S[pn], encoding="utf-8")
            w, h = [float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', S[pn]).groups()]
            meta[pn] = {"file": f"pictures/parts/{pn}.svg", "w_mm": w, "h_mm": h, "kind": "schematic"}
        else:
            sub = [k for k in MAP.values() if k.startswith(pn + "_")]
            if sub:
                shutil.copy(BD / sub[0] / "pictures" / "cover.png", pp / f"{pn}.png")
                meta[pn] = {"file": f"pictures/parts/{pn}.png", "kind": "assembly"}
            else:
                print("no picture", pn)
    json.dump(meta, open(f / "pictures" / "parts.json", "w", encoding="utf-8", newline="\n"), indent=1)
    print(folder, sum(len(s["views"]) for s in data["steps"]), "views,", len(meta), "part pictures")
