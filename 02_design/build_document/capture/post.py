"""Crop the captured step pictures, move callout points into the cropped frame, write them into steps.json."""
import json, sys
from pathlib import Path
from PIL import Image, ImageChops
SP = Path(__file__).parent
BD = Path(sys.argv[1])
SCALE = 1.25  # Fusion view coordinates are display-scaled (125 %); the saved image is not
MAP = {"base": "PST-A-0002_base", "tower": "PST-A-0003_tower", "top": "PST-A-0001_plate_resort"}
COVER = {"base": "base21", "tower": "tower09", "top": "top05"}
for name, folder in MAP.items():
    res = json.loads((SP / f"res_{name}.json").read_text())
    f = BD / folder
    (f / "pictures").mkdir(exist_ok=True)
    sj = f / "steps.json"
    data = json.loads(sj.read_text(encoding="utf-8"))
    def crop(pid, out):
        im = Image.open(SP / f"{pid}.png").convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        box = ImageChops.difference(im, bg).point(lambda v: 255 if v > 12 else 0).getbbox()
        m = 24
        box = (max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, im.size[0]), min(box[3] + m, im.size[1]))
        im.crop(box).save(f / "pictures" / out, optimize=True)
        return box
    for i, s in enumerate(data["steps"], 1):
        pid = f"{name}{i:02d}"
        box = crop(pid, f"step{i:02d}.png")
        w, h = box[2] - box[0], box[3] - box[1]
        call = {}
        for pn, pts in res[pid]["pts"].items():
            call[pn] = [[round(min(max(x / SCALE - box[0], 0), w), 1), round(min(max(y / SCALE - box[1], 0), h), 1)] for x, y in pts]
        s["img"], s["w"], s["h"], s["callouts"] = f"pictures/step{i:02d}.png", w, h, call
    crop(COVER[name], "cover.png")
    data["cover"] = "pictures/cover.png"
    data["note"] = ("Pictures are from the CAD; a callout bubble names the BOM line (ref) of a part fitted in that step. "
                    "Quantities are per unit.")
    open(sj, "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(folder, len(data["steps"]), "steps")
# Part pictures for the parts list: one per BOM line that has a model; sub-assemblies use their cover.
import csv, shutil
for folder in MAP.values():
    f = BD / folder
    (f / "pictures" / "parts").mkdir(parents=True, exist_ok=True)
    for r in csv.DictReader(open(f / "bom.csv", encoding="utf-8")):
        pn = r["internal_pn"]
        src = SP / f"th_{pn}.png"
        if src.exists():
            im = Image.open(src).convert("RGB")
            box = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).point(lambda v: 255 if v > 12 else 0).getbbox()
            im = im.crop((max(box[0] - 10, 0), max(box[1] - 10, 0), min(box[2] + 10, im.size[0]), min(box[3] + 10, im.size[1])))
            im.thumbnail((360, 360))
            im.save(f / "pictures" / "parts" / f"{pn}.png", optimize=True)
        else:
            sub = [k for k in MAP.values() if k.startswith(pn + "_")]
            if sub:
                shutil.copy(BD / sub[0] / "pictures" / "cover.png", f / "pictures" / "parts" / f"{pn}.png")
