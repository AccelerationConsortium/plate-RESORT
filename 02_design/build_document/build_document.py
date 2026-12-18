"""Build one controlled build document per assembly, with its appendices, into 03_build_package/.

    python build_document.py            -> PDFs, CSVs and the make-files zip in ../../03_build_package/<folder>/
    python build_document.py --no-pdf   -> HTML previews only (in each source folder; not records)

One source folder per in-house assembly, named <PN>_<short-name> (SOP-004 section 9): steps.json
(steps, wires, before you start), bom.csv (the assembly's direct parts, with callouts; a
sub-assembly is one line), wiring.csv if it has wires, inspection_checks.csv (A03), make_files/
(CAD exports and their README). The script stops if the steps do not use every BOM line at its
quantity. It also writes the top assembly's purchasing BOM (A01 flat): every part of one unit,
multiplied through the sub-assemblies.
Pictures: pictures/stepNN.png per step and pictures/cover.png, captured from the CAD by the scripts in
capture/; each step's callouts (part number -> points on its picture) are in steps.json.
"""
import csv
import html
import json
import subprocess
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
PACKAGE = ROOT.parent.parent / "03_build_package"
FOLDERS = sorted(p for p in ROOT.iterdir() if p.is_dir() and (p / "bom.csv").exists())
TOP = "PST-A-0001"


def load(folder):
    """Point the module at one assembly's sources (the generator below reads these globals)."""
    global HERE, OUT, data, bom, by_pn, wiring, checks, PN, REV, TITLE
    HERE, OUT = folder, PACKAGE / folder.name
    data = json.loads((HERE / "steps.json").read_text(encoding="utf-8"))
    bom = list(csv.DictReader(open(HERE / "bom.csv", encoding="utf-8")))
    by_pn = {r["internal_pn"]: r for r in bom}
    wiring = list(csv.DictReader(open(HERE / "wiring.csv", encoding="utf-8"))) if (HERE / "wiring.csv").exists() else []
    checks = list(csv.DictReader(open(HERE / "inspection_checks.csv", encoding="utf-8")))
    PN, REV, TITLE = data["assembly"], data["rev"], data["title"]
    global parts_pics
    pj = HERE / "pictures" / "parts.json"
    parts_pics = json.loads(pj.read_text(encoding="utf-8")) if pj.exists() else {}
COLOUR = {"A": "#e07b00", "B": "#1f77b4", "C": "#2a9d8f", "H": "#8e44ad"}
# Within a step each part gets its own colour, shared by its badge, bubble, leaders and dots.
PALETTE = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b", "#e377c2", "#17becf", "#7f7f00", "#393b79"]
STEP_COL = {}


def colour(pn):
    return STEP_COL.get(pn) or COLOUR[by_pn[pn]["ref"][0]]


def set_step_colours(s):
    """Colour every part used or called out in step s, in the order it is listed, then called out."""
    STEP_COL.clear()
    order = list(s.get("parts", {})) + list(s.get("shared", {}))
    for v in s.get("views", []):
        order += list(v.get("callouts", {}))
    for pn in dict.fromkeys(order):
        if pn in by_pn:
            STEP_COL[pn] = PALETTE[len(STEP_COL) % len(PALETTE)]
CLASS = {"A": "Custom parts", "B": "Bought parts", "C": "Wire-making parts and consumables", "H": "Hardware"}
e = lambda x: html.escape(str(x))


def check():
    used = Counter()
    for s in data["wires"] + data["steps"]:
        n = s.get("times", 1)
        for pn, q in s.get("parts", {}).items():
            used[pn] += q * n
        for pn, q in s.get("shared", {}).items():
            used[pn] += q
    bad = [f"{pn}: BOM {by_pn[pn]['qty'] if pn in by_pn else 0}, steps {used[pn]}"
           for pn in sorted(set(used) | set(by_pn)) if int(by_pn.get(pn, {}).get("qty", 0) or 0) != used[pn]]
    return bad


SHORT = {r["pn"]: r["short"] for r in csv.DictReader(open(Path(__file__).parent / "short_names.csv", encoding="utf-8"))}


def badge(pn, named=True):
    """Ref badge, followed by the part's short name so a step reads without the parts list."""
    ref = by_pn[pn]["ref"]
    b = f'<span class="bdg" style="background:{colour(pn)}">{ref}</span>'
    return f"{b} {e(SHORT[pn])}" if named and pn in SHORT else b


def fname(app, name, ext):
    return f"{PN}-{app}_{name}_rev_{REV}.{ext}" if app else f"{PN}_{name}_rev_{REV}.{ext}"


CSS = """body{font-family:Segoe UI,Arial,sans-serif;font-size:10.5pt;margin:18mm 16mm;color:#222}
h1{font-size:20pt;margin:0 0 4px}h2{font-size:14pt;margin:18px 0 6px;border-bottom:2px solid #333}
h3{font-size:12pt;margin:12px 0 4px}table{border-collapse:collapse;width:100%;margin:4px 0 8px}
td,th{border:1px solid #bbb;padding:3px 5px;vertical-align:top;text-align:left}th{background:#eee}
.bdg{color:#fff;border-radius:3px;padding:1px 5px;font-weight:600;font-size:9.5pt}
.step{page-break-inside:avoid;border:1px solid #999;border-radius:4px;padding:6px 10px;margin:8px 0}
.n{font-size:18pt;font-weight:700;margin-right:8px}.note{color:#444;font-size:9.5pt}
.tb td{border:none;padding:1px 8px 1px 0}.pb{width:auto;margin:4px 0}.pb td{border:none;padding:1px 6px 1px 0;vertical-align:middle}.pb .q{font-size:14pt;font-weight:700;text-align:right;min-width:12mm}.pb .pt{padding-left:4px}.lbl{font-weight:600}.do{font-size:11pt;font-weight:600;border-left:4px solid #333;padding:2px 8px;margin:4px 0;background:#f3f3f3}.gap{color:#a00}
.th{width:42mm;text-align:center;vertical-align:middle}.sc{font-size:7pt;color:#777}.wire{width:100%;margin:4px 0}.wd{width:100%;margin:6px 0;page-break-inside:avoid;max-height:235mm}.figs{display:flex;flex-wrap:wrap;gap:4px;align-items:flex-end}.v{margin:0}.v svg{display:block;width:100%;max-height:100mm}.v.main{flex:1 1 60%}.v.small{flex:0 0 30%}.v.small svg{max-height:45mm}figcaption{font-size:8.5pt;color:#555;text-align:center}\ntr{page-break-inside:avoid}.fig{display:block;width:100%;max-height:105mm;margin:6px 0}.cover{display:block;max-width:100%;max-height:150mm;width:auto;height:auto;object-fit:contain;margin:10px auto}"""


SCALES = (1, 2, 4, 5, 10, 20)


def thumb(pn):
    """Part picture at a stated scale (largest of SCALES that fits the column), so screws compare by size."""
    m = parts_pics.get(pn)
    if not m:
        return "<span class='note'>no picture</span>"
    if m["kind"] == "assembly":
        return f"<img src='{e(m['file'])}' style='max-width:38mm;max-height:24mm'>"
    k = next((k for k in SCALES if m["w_mm"] / k <= 40 and m["h_mm"] / k <= 24), SCALES[-1])
    return (f"<img src='{e(m['file'])}' style='width:{m['w_mm'] / k:.1f}mm;height:{m['h_mm'] / k:.1f}mm'>"
            )


def parts_table(parts, extra=()):
    """Borderless parts box: one row per part, quantity first and large, then the callout, its name and a
    small picture. extra: (label, text) rows for tools, wires and shared consumables."""
    rows = "".join(
        f"<tr><td class='q'>{q}&times;</td><td>{badge(p, False)}</td><td>{e(SHORT.get(p, by_pn[p]['description'] if p in by_pn else p))}</td>"
        f"<td class='pt'>{thumb_small(p)}</td></tr>" for p, q in parts.items())
    rows += "".join(f"<tr><td class='q'></td><td colspan='3'><span class='lbl'>{e(k)}:</span> {v}</td></tr>" for k, v in extra if v)
    return f"<table class='pb'>{rows}</table>" if rows else "<div class='note'>No parts.</div>"


def thumb_small(pn):
    """Hardware at one shared scale (1.5:1, so an M2.5 insert looks smaller than an M4); other parts fitted."""
    m = parts_pics.get(pn)
    if not m:
        return ""
    if by_pn.get(pn, {}).get("ref", " ")[0] == "H" and m.get("kind") != "assembly" and m.get("w_mm"):
        k = min(1.5, 14 / m["h_mm"], 40 / m["w_mm"])
        return f"<img src='{e(m['file'])}' style='width:{m['w_mm'] * k:.1f}mm;height:{m['h_mm'] * k:.1f}mm'>"
    return f"<img src='{e(m['file'])}' style='max-height:11mm;max-width:22mm'>"


def figure(v):
    """One view: picture with callout bubbles in side margins. A part used several times gets a leader
    and a dot to every point, so each insert or screw is traced to its bubble."""
    w, h, pad, r = v["w"], v["h"], 130, 26
    sides = {"L": [], "R": []}
    for pn, pts in v.get("callouts", {}).items():
        if pn not in by_pn or not pts:
            continue
        side = "L" if sum(p[0] for p in pts) / len(pts) < w / 2 else "R"
        tgt = min(pts, key=lambda p: p[0] if side == "L" else -p[0])
        sides[side].append([tgt[1], pn, pts, tgt])
    g = [f'<image href="{e(v["img"])}" x="0" y="0" width="{w}" height="{h}"/>']
    # assembly path: dashed line from each pulled-out part back to where it fits
    g += [f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{c:.0f}" y2="{d:.0f}" stroke="#888" stroke-width="1.5" stroke-dasharray="6 5"/>'
          for a, b, c, d in v.get("trails", []) if abs(a - c) + abs(b - d) > 8]
    for m in v.get("marks", []):
        pts = m["pts"]
        side = "L" if sum(p[0] for p in pts) / len(pts) < w / 2 else "R"
        tgt = min(pts, key=lambda p: p[0] if side == "L" else -p[0])
        sides[side].append([tgt[1], "#mark:" + m["label"], pts, tgt])
    for side, items in sides.items():
        items.sort(key=lambda it: it[0])
        gap = 2 * r + 12
        for i, it in enumerate(items):
            it[0] = max(it[0], r + 4, items[i - 1][0] + gap if i else 0)
        over = items[-1][0] - (h - r - 4) if items else 0
        if over > 0:
            for it in items:
                it[0] -= over
        bx = -pad / 2 if side == "L" else w + pad / 2
        for by, pn, pts, tgt in items:
            if pn.startswith("#mark:"):
                ref, col = pn[6:], "#c9a400"
            else:
                ref, col = by_pn[pn]["ref"], colour(pn)
            ex = bx + (r if side == "L" else -r)
            g += [f'<line x1="{ex:.0f}" y1="{by:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="2.5"/>' for x, y in pts]
            g += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{col}" stroke="#fff" stroke-width="2"/>' for x, y in pts]
            g.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{r}" fill="{col}"/>'
                     f'<text x="{bx:.0f}" y="{by + 8:.0f}" text-anchor="middle" font-size="24" font-weight="700" fill="#fff">{e(ref)}</text>')
    svg = (f'<svg viewBox="{-pad} 0 {w + 2 * pad} {h}" preserveAspectRatio="xMidYMid meet" '
           f'xmlns="http://www.w3.org/2000/svg">{"".join(g)}</svg>')
    return f"<figure class='v {e(v['size'])}'>{svg}<figcaption>{e(v.get('caption', ''))}</figcaption></figure>"


def figures(s):
    vs = s.get("views", [])
    return f"<div class='figs'>{''.join(figure(v) for v in vs)}</div>" if vs else ""


def wire_svg(rows):
    """Schematic of one built wire: one line per run, end parts named at each end. Not to scale."""
    hgt = 16 * len(rows) + 4
    g = []
    for i, x in enumerate(rows):
        y = 12 + 16 * i
        g.append(f'<line x1="82" y1="{y}" x2="148" y2="{y}" stroke="#333" stroke-width="1.2"/>'
                 f'<circle cx="82" cy="{y}" r="1.6" fill="#2a9d8f"/><circle cx="148" cy="{y}" r="1.6" fill="#2a9d8f"/>'
                 f'<text x="80" y="{y + 1.2}" text-anchor="end" font-size="3">{e(x["from"])}</text>'
                 f'<text x="150" y="{y + 1.2}" font-size="3">{e(x["to"])}</text>'
                 f'<text x="115" y="{y - 2}" text-anchor="middle" font-size="2.8" fill="#555">{e(x["cable"][:60])}</text>'
                 f'<text x="115" y="{y + 5}" text-anchor="middle" font-size="2.6" fill="#2a9d8f">{e(x["parts"][:70])}</text>')
    return f'<svg class="wire" viewBox="0 0 232 {hgt}" xmlns="http://www.w3.org/2000/svg">{"".join(g)}</svg>'


def wiring_diagram():
    """Block diagram of every connection in wiring.csv. Node positions come from steps.json
    "wiring_layout" (PN: [x, y] on a 1000-wide canvas); links that are not wires (a board on a header,
    a plug in its socket) from "wiring_links" ([pn, pn, label]). Not to scale."""
    lay = data.get("wiring_layout", {})
    if not lay:
        return ""
    pn = lambda t: t.split()[0]
    W, BH = 150, 46
    hgt = max(y for _, y in lay.values()) + 60
    g = []
    def box_edge(a, b):
        (x1, y1), (x2, y2) = lay[a], lay[b]
        return x1, y1, x2, y2
    seen = Counter()
    for x in wiring:
        a, c = pn(x["from"]), pn(x["to"])
        if a not in lay or c not in lay:
            continue
        if a == c:
            x1, y1 = lay[a]
            g.append(f'<text x="{x1}" y="{y1 + BH / 2 + 14}" text-anchor="middle" font-size="12" fill="#1f5fa8" font-weight="700">{e(x["wire"])}: {e(x["cable"][:40])}</text>')
            continue
        key = tuple(sorted((a, c))); seen[key] += 1
        off = (seen[key] - 1) * 8
        x1, y1, x2, y2 = box_edge(a, c)
        g.append(f'<line x1="{x1 + off}" y1="{y1 + off}" x2="{x2 + off}" y2="{y2 + off}" stroke="#1f5fa8" stroke-width="2"/>')
        mx, my = (x1 + x2) / 2 + off, (y1 + y2) / 2 + off
        g.append(f'<rect x="{mx - 16}" y="{my - 10}" width="32" height="18" rx="4" fill="#fff" stroke="#1f5fa8"/>'
                 f'<text x="{mx}" y="{my + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="#1f5fa8">{e(x["wire"])}</text>')
    for a, c, lab in data.get("wiring_links", []):
        (x1, y1), (x2, y2) = lay[a], lay[c]
        g.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#888" stroke-width="2" stroke-dasharray="6 5"/>'
                 f'<text x="{(x1 + x2) / 2 + 6}" y="{(y1 + y2) / 2 - 6}" font-size="11" fill="#666">{e(lab)}</text>')
    for p, (x, y) in lay.items():
        ref = by_pn[p]["ref"] if p in by_pn else ""
        name = SHORT.get(p, p)
        g.append(f'<rect x="{x - W / 2}" y="{y - BH / 2}" width="{W}" height="{BH}" rx="6" fill="#f6f6f6" stroke="#333" stroke-width="1.5"/>'
                 f'<text x="{x}" y="{y - 3}" text-anchor="middle" font-size="13" font-weight="700">{e(ref)} {e(name)}</text>'
                 f'<text x="{x}" y="{y + 14}" text-anchor="middle" font-size="11" fill="#555">{e(p)}</text>')
    return f'<svg class="wd" viewBox="-10 -10 1020 {hgt}" xmlns="http://www.w3.org/2000/svg">{"".join(g)}</svg>'

WCOL = {"red": "#d62828", "black": "#222", "brown": "#7b4a12", "white": "#fff", "blue": "#1d4ed8", "green": "#15803d",
        "grey": "#9aa0a6", "yellow": "#facc15", "jumper": "#6b7280"}


def wiring_detail(wd=None):
    """Detailed wiring diagram from steps.json "wiring_detail": parts as boxes with a small picture, grouped
    where they sit; every conductor its own line in its colour, with its end terminals and splices drawn on
    it. Pin rows are 18 apart from 62 below a node's top; a wire goes out 24 from its pin, along a vertical
    lane x (or through "via" points), and into the other pin. Not to scale."""
    wd = wd or data.get("wiring_detail")
    if not wd:
        return ""
    NW, cw, chh = 200, wd["size"][0], wd["size"][1]
    nodes = wd["nodes"]
    def nw(p): return nodes[p].get("w", NW)
    def pin(ref):
        p, name = ref.split(":", 1)
        n = nodes[p]; x, y = n["at"]
        for side, d in (("L", -1), ("R", 1)):
            if name in n.get(side, []):
                return (x if d < 0 else x + nw(p), y + 62 + 18 * n[side].index(name), d)
        raise KeyError(ref)
    def img(pn, cx, cy, sz):
        m = parts_pics.get(pn)
        if not m:
            return ""
        return (f'<rect x="{cx - sz / 2 - 1}" y="{cy - sz / 2 - 1}" width="{sz + 2}" height="{sz + 2}" rx="3" fill="#fff" stroke="#bbb" stroke-width="0.6"/>'
                f'<image href="{e(m["file"])}" x="{cx - sz / 2}" y="{cy - sz / 2}" width="{sz}" height="{sz}" preserveAspectRatio="xMidYMid meet"/>')
    def line(pts, col, dash=""):
        d = " ".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        if col == "qwiic":
            out = f'<polyline points="{d}" fill="none" stroke="#222" stroke-width="8" stroke-linejoin="round"/>'
            for i, c in enumerate(("#d62828", "#1d4ed8", "#facc15")):
                out += f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="6 18" stroke-dashoffset="{-6 * i}"/>'
            return out
        if col == "cable":
            return f'<polyline points="{d}" fill="none" stroke="#555" stroke-width="6" stroke-linejoin="round"/>'
        c = WCOL.get(col, col)
        edge = f'<polyline points="{d}" fill="none" stroke="#444" stroke-width="5" stroke-linejoin="round"{da}/>' if col in ("white", "yellow") else ""
        return edge + f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="3.2" stroke-linejoin="round"{da}/>'
    g, top = [], []
    for name, x, y, w, h in wd.get("groups", []):
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#f3f6fa" stroke="#9fb3c8" stroke-width="1.5" stroke-dasharray="7 4"/>'
                 f'<text x="{x + 10}" y="{y + 20}" font-size="15" font-weight="700" fill="#4a6582">{e(name)}</text>')
    def nh(p):
        n = nodes[p]
        return 62 + 18 * max(len(n.get("L", [])), len(n.get("R", [])), 0) + (4 if (n.get("L") or n.get("R")) else -6) + (16 if n.get("note") else 0)
    for a, c, lab in wd.get("links", []):
        if ":" not in a:
            x1 = x2 = nodes[a]["at"][0] + nw(a) / 2
            y1, y2 = nodes[a]["at"][1] + nh(a), nodes[c]["at"][1]
            g.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#888" stroke-width="2" stroke-dasharray="6 5"/>'
                     f'<text x="{x1 + 6}" y="{(y1 + y2) / 2 + 4}" font-size="12" fill="#666">{e(lab)}</text>')
            continue
        (x1, y1, _), (x2, y2, _) = pin(a), pin(c)
        g.append(f'<polyline points="{x1},{y1} {(x1 + x2) / 2},{y1} {(x1 + x2) / 2},{y2} {x2},{y2}" fill="none" stroke="#888" stroke-width="2" stroke-dasharray="6 5"/>'
                 f'<text x="{(x1 + x2) / 2 + 5}" y="{(y1 + y2) / 2 - 4}" font-size="11" fill="#666">{e(lab)}</text>')
    for w in wd["wires"]:
        ax, ay, ad = pin(w["a"])
        if "b" not in w:                     # a lead cut back at its end
            ex = ax + ad * 14
            g.append(line([(ax, ay), (ex, ay)], w["c"]))
            top.append(f'<line x1="{ex - 3}" y1="{ay - 5}" x2="{ex + 3}" y2="{ay + 5}" stroke="#222" stroke-width="2"/>')
            continue
        bx, by, bd = pin(w["b"])
        if "via" in w:
            pts = [(ax, ay)] + [tuple(v) for v in w["via"]] + [(bx, by)]
        else:
            sx, ex = ax + ad * 24, bx + bd * 24
            lx = w.get("x", (sx + ex) / 2)
            pts = [(ax, ay), (sx, ay), (lx, ay), (lx, by), (ex, by), (bx, by)]
        cols = w["c"] if isinstance(w["c"], list) else [w["c"]]
        mid = w.get("mid_at") or ((pts[2][0], (pts[2][1] + pts[3][1]) / 2) if len(pts) == 6 else pts[len(pts) // 2])
        if len(cols) == 2:                   # colour changes at the splice
            for i in range(len(pts) - 1):
                (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                if min(x1, x2) - 0.1 <= mid[0] <= max(x1, x2) + 0.1 and min(y1, y2) - 0.1 <= mid[1] <= max(y1, y2) + 0.1:
                    g.append(line(pts[:i + 1] + [tuple(mid)], cols[0]) + line([tuple(mid)] + pts[i + 1:], cols[1]))
                    break
        else:
            g.append(line(pts, cols[0], "7 4" if w.get("dash") else ""))
        if w.get("mid"):
            top.append(img(w["mid"], mid[0], mid[1], 24))
        for t, (x, y, d) in ((w.get("ta"), (ax, ay, ad)), (w.get("tb"), (bx, by, bd))):
            if t:
                top.append(img(t, x + d * 14, y, 20))
        bxw = pts[2] if len(pts) == 6 else pts[1]
        lab_x, lab_y = (bxw[0], (pts[2][1] + pts[3][1]) / 2 + (w.get("lab_dy", -16))) if len(pts) == 6 else (bxw[0], bxw[1] - 10)
        if w.get("label_at"):
            lab_x, lab_y = w["label_at"]
        top.append(f'<rect x="{lab_x - 15}" y="{lab_y - 9}" width="30" height="16" rx="4" fill="#fff" stroke="#1f5fa8"/>'
                   f'<text x="{lab_x}" y="{lab_y + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="#1f5fa8">{e(w["w"])}</text>')
    for p, n in nodes.items():
        x, y = n["at"]; L, R = n.get("L", []), n.get("R", []); w_ = nw(p)
        h = nh(p)
        q = p.split("#")[0]
        ref = by_pn[q]["ref"] if q in by_pn else ""
        g.append(f'<rect x="{x}" y="{y}" width="{w_}" height="{h}" rx="7" fill="#fff" stroke="#333" stroke-width="1.6"/>')
        g.append(img(q, x + 27, y + 27, 44))
        g.append(f'<text x="{x + 54}" y="{y + 22}" font-size="13" font-weight="700">{e(ref)} {e(n.get("label") or SHORT.get(q, q))}</text>'
                 f'<text x="{x + 54}" y="{y + 39}" font-size="11" fill="#666">{e(q)}</text>')
        for i, nm in enumerate(L):
            yy = y + 62 + 18 * i
            g.append(f'<circle cx="{x}" cy="{yy}" r="3.2" fill="#333"/><text x="{x + 8}" y="{yy + 4}" font-size="13">{e(nm)}</text>')
        for i, nm in enumerate(R):
            yy = y + 62 + 18 * i
            g.append(f'<circle cx="{x + w_}" cy="{yy}" r="3.2" fill="#333"/><text x="{x + w_ - 8}" y="{yy + 4}" font-size="13" text-anchor="end">{e(nm)}</text>')
        if n.get("note"):
            g.append(f'<text x="{x + 8}" y="{y + h - 7}" font-size="10.5" fill="#1f5fa8" font-weight="700">{e(n["note"])}</text>')
    if wd.get("no_legend"):
        return f'<svg class="wd" viewBox="0 0 {cw} {chh}" xmlns="http://www.w3.org/2000/svg">{"".join(g + top)}</svg>'
    # legend
    ly = chh - 40
    leg, lx = [], 20
    for t, lab in wd.get("legend", []):
        leg.append(img(t, lx + 9, ly, 18) + f'<text x="{lx + 22}" y="{ly + 4}" font-size="11.5">{e(lab)}</text>')
        lx += 30 + 6.3 * len(lab)
    ly2 = chh - 12; lx = 20
    for col, lab in (("qwiic", "Qwiic cable (keyed plug, 4 wires)"), ("cable", "ready-made cable"), ("jumper", "jumper wire, any colour"), ("jumperd", "second jumper (dashed)")):
        if col == "jumperd":
            leg.append(line([(lx, ly2), (lx + 34, ly2)], "jumper", "7 4"))
        else:
            leg.append(line([(lx, ly2), (lx + 34, ly2)], col))
        leg.append(f'<text x="{lx + 42}" y="{ly2 + 4}" font-size="11.5">{e(lab)}</text>')
        lx += 60 + 6.3 * len(lab)
    return f'<svg class="wd" viewBox="0 0 {cw} {chh}" xmlns="http://www.w3.org/2000/svg">{"".join(g + top + leg)}</svg>'


def page(title, body):
    return f"<!doctype html><html><head><meta charset='utf-8'><title>{e(title)}</title><style>{CSS}</style></head><body>{body}</body></html>"


def title_block(doc_no, name):
    return (f"<h1>{e(name)}</h1><table class='tb'><tr><td>Document</td><td><b>{e(doc_no)}</b></td></tr>"
            f"<tr><td>Assembly</td><td>{e(PN)} {e(TITLE)}</td></tr><tr><td>Revision</td><td>{e(REV)}</td></tr>"
            f"<tr><td>Status</td><td>{e(data['status'])}</td></tr><tr><td>Generated</td><td>{time.strftime('%Y-%m-%d')}</td></tr></table>")


def instructions():
    b = [title_block(f"{PN}", "Assembly instruction")]
    if data.get("cover"):
        b.append(f"<img class='cover' src='{e(data['cover'])}' alt='{e(TITLE)}'>")
    b.append(f"<p class='note'>{e(data['note'])}</p>")
    b.append("<h2>Appendices</h2><table><tr><th>Appendix</th><th>File</th></tr>" + "".join(
        f"<tr><td>{a}</td><td>{f}</td></tr>" for a, f in [
            ("A01 BOM, for ordering", fname("A01", "bom", "csv")),
            ("A02 make files", fname("A02", "make_files", "zip")),
            ("A03 inspection and test", fname("A03", "test", "pdf")),
            ("A04 build traveller, one per unit", fname("A04", "traveller", "pdf") + " and .csv")]) + "</table>")
    bf = data["before"]
    sec = iter("ABCDEFGH")
    H = lambda t: f"<h2>{next(sec)}. {e(t)}</h2>"
    b.append(H("Tools and consumables"))
    for k, t in (("tools", "Tools"), ("consumables", "Consumables")):
        b.append(f"<h3>{t}</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in bf[k]) + "</ul>")
    STEP_COL.clear()
    b.append(H("Parts (BOM)"))
    for c in "ABCH":
        rows = [r for r in bom if r["ref"][0] == c]
        if not rows:
            continue
        b.append(f"<h3>{CLASS[c]}</h3><table><tr><th>Ref</th><th>Picture</th><th>PN</th><th>Description</th><th>Qty</th></tr>" + "".join(
            f"<tr><td>{badge(r['internal_pn'], False)}</td><td class='th'>{thumb(r['internal_pn'])}</td><td>{e(r['internal_pn'])}</td>"
            f"<td>{e(r['description'])}</td><td>{e(r['qty'])}</td></tr>" for r in rows) + "</table>")
    b.append(H("Important notes"))
    b.append("<ul>" + "".join(f"<li><b>{e(x)}</b></li>" for x in bf.get("safety", []) + data.get("important", []))
             + f"<li>{e(data['note'])}</li><li>Sections have letters; build steps have numbers; wires have W numbers.</li></ul>")
    if wiring:
        b.append("<div style='page-break-before:always'></div>" + H("Wiring diagram"))
        b.append("<p class='note'>Reference: every connection in the base. Lines are not to scale or routed as built. "
                 "Wire numbers (W) match the wire assembly section and the build steps. Line colours are the wire colours. "
                 "Pictures on a line are the end terminals and splices (key at the bottom).</p>" + (wiring_detail() or wiring_diagram()))
        for ins in data.get("wiring_insets", []):
            b.append(f"<div style='page-break-inside:avoid'><h3>{e(ins['title'])}</h3><p class='note'>{e(ins['note'])}</p>" + wiring_detail(ins) + "</div>")
        b.append("<table><tr><th>Wire</th><th>From</th><th>To</th><th>Cable</th><th>Terminals</th><th>Note</th></tr>" + "".join(
            f"<tr><td><b>{e(x['wire'])}</b></td><td>{e(x['from'])}</td><td>{e(x['to'])}</td><td>{e(x['cable'])}</td><td>{e(x['parts'])}</td><td>{e(x['notes'])}</td></tr>"
            for x in wiring) + "</table>")
    if data["wires"]:
        b.append(H("Wire assembly"))
        b.append("<p>Build these before the step that names them. On a first build, crimp the end that must go on early and cut the other end to fit.</p>")
    for w in data["wires"]:
        set_step_colours(w)
        ends = [x for x in wiring if x["wire"] == w["id"]]
        b.append(f"<div class='step'><span class='n'>{e(w['id'])}</span><b>{e(w['title'])}</b>" + parts_table(w.get("parts", {})) + wire_svg(ends) +
                 "<table><tr><th>From</th><th>To</th><th>Cable</th><th>Terminals</th><th>Note</th></tr>" + "".join(
                     f"<tr><td>{e(x['from'])}</td><td>{e(x['to'])}</td><td>{e(x['cable'])}</td><td>{e(x['parts'])}</td><td>{e(x['notes'])}</td></tr>"
                     for x in ends) + "</table>" + "".join(f"<div class='do'>{e(n)}</div>" for n in w.get("notes", [])) + "</div>")
    STEP_COL.clear()
    ready = [x for x in wiring if x["wire"] not in {w["id"] for w in data["wires"]}]
    if ready and data["wires"]:
        b.append("<h3>Ready-made cables</h3><table><tr><th>Wire</th><th>From</th><th>To</th><th>Cable</th></tr>" + "".join(
        f"<tr><td>{e(x['wire'])}</td><td>{e(x['from'])}</td><td>{e(x['to'])}</td><td>{e(x['cable'])}</td></tr>" for x in ready) + "</table>")
    b.append(H("Build steps"))
    for i, s in enumerate(data["steps"], 1):
        times = s.get("times", 1)
        set_step_colours(s)
        shared = ", ".join(f"{badge(p)}" for p in s.get("shared", {}))
        b.append(f"<div class='step'><span class='n'>{i}</span><b>{e(s['title'])}</b>"
                 + (f" <b>&times;{times}</b> <span class='note'>(parts for one)</span>" if times > 1 else "")
                 + parts_table(s.get("parts", {}), (("Also", shared), ("Wires", e(", ".join(s.get("wires", [])))),
                                                     ("Tools", e(s.get("tools", ""))))) 
                 + "".join(f"<div class='do'>{e(n)}</div>" for n in s.get("notes", []))
                 + figures(s) + "</div>")
    return page(f"{PN} assembly instruction", "".join(b))


def a03():
    b = [title_block(f"{PN}-A03", "Inspection and test")]
    b.append("<p>No incoming inspection: every bought part is off the shelf from an approved supplier. "
             "P = in-process check, F = final check, T = test of a requirement. The hardware bring-up tool "
             "<code>software/scripts/bringup.py</code> runs the motion checks.</p>")
    b.append("<table><tr><th>ID</th><th>What</th><th>Method</th><th>Pass when</th><th>Sample</th><th>Note</th></tr>" + "".join(
        f"<tr><td>{e(c['check_id'])}</td><td>{e(c['characteristic'])}</td><td>{e(c['method'])}</td><td>{e(c['criterion'])}</td>"
        f"<td>{e(c['sample'])}</td><td>{e(c['notes'])}</td></tr>" for c in checks) + "</table>")
    return page(f"{PN}-A03", "".join(b))


def a04_rows():
    rows = [["Title", "Build traveller (one per unit)"], ["Document no.", f"{PN}-A04"], ["Rev", REV],
            ["Assembly no.", PN], ["Assembly name", TITLE], ["Serial number", ""], ["Build", ""],
            ["Git commit built from", ""], ["CAD version built from", ""], ["Builder", ""], ["Date started", ""], [],
            ["item", "description", "result (pass/fail/na)", "initials", "date", "comment", "NC"]]
    rows += [[f"W{w['id'][1:]}", f"Wire {w['id']}: {w['title']}", "", "", "", "", ""] for w in data["wires"]]
    rows += [[f"S{i}", f"Step {i}: {s['title']}", "", "", "", "", ""] for i, s in enumerate(data["steps"], 1)]
    rows += [[c["check_id"], f"{c['characteristic']}: {c['criterion']}", "", "", "", "", ""] for c in checks]
    rows += [[], ["Notes and photos", ""], ["Unit accepted for test (initials, date)", ""]]
    return rows


def a04_html(rows):
    head, body = rows[:11], rows[12:]
    t = "<table class='tb'>" + "".join(f"<tr><td>{e(r[0])}</td><td>{e(r[1]) or '&nbsp;' * 30}</td></tr>" for r in head[2:]) + "</table>"
    body_rows = [r for r in body if r]
    hdr, lines = body_rows[0], body_rows[1:-2]
    tab = "<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in hdr) + "</tr>" + "".join(
        "<tr>" + f"<td>{e(r[0])}</td><td>{e(r[1])}</td>" + "<td></td>" * 5 + "</tr>" for r in lines) + "</table>"
    return page(f"{PN}-A04", title_block(f"{PN}-A04", "Build traveller") + t + tab +
                "<h3>Notes and photos</h3><div style='height:60mm;border:1px solid #bbb'></div>")


def pdf(html_path, pdf_name):
    edge = Path(r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
    out = OUT / pdf_name
    if "--no-pdf" in sys.argv or not edge.exists():
        return None
    started = time.time()
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", html_path.resolve().as_uri()], capture_output=True, timeout=120)
    if not out.exists() or out.stat().st_mtime < started - 1:
        print(f"LOCKED or failed (close it and run again): {out.name}")
    return out.name


def flat_bom():
    """Purchasing BOM of the top assembly: every part of one unit, quantities multiplied through."""
    boms = {}
    for f in FOLDERS:
        rows = list(csv.DictReader(open(f / "bom.csv", encoding="utf-8")))
        boms[json.loads((f / "steps.json").read_text(encoding="utf-8"))["assembly"]] = rows
    total, used, line = Counter(), {}, {}
    def walk(asm, mult):
        for r in boms[asm]:
            q = int(r["qty"]) * mult
            if r["internal_pn"] in boms:
                walk(r["internal_pn"], q)
                continue
            total[r["internal_pn"]] += q
            used.setdefault(r["internal_pn"], []).append(f"{asm} x{q}")
            line.setdefault(r["internal_pn"], r)
    walk(TOP, 1)
    cols = ["internal_pn", "rev", "description", "category", "class", "qty", "unit", "used_in", "manufacturer", "manufacturer_pn",
            "supplier", "supplier_pn", "link", "unit_price", "pack_qty", "currency", "price_date", "notes"]
    out = [dict(line[p], qty=total[p], used_in="; ".join(used[p])) for p in sorted(total, key=lambda p: (not p.startswith("PST"), p))]
    name = f"{TOP}-A01_bom_flat_rev_{json.loads((ROOT / (TOP + '_plate_resort') / 'steps.json').read_text(encoding='utf-8'))['rev']}.csv"
    with open(PACKAGE / f"{TOP}_plate_resort" / name, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader(); w.writerows(out)
    print(name, f"({len(out)} lines, {sum(total.values())} items)")


def main():
    bad = [f"{f.name}: {x}" for f in FOLDERS if not load(f) for x in check()]
    if bad:
        sys.exit("Steps and BOM differ:\n  " + "\n  ".join(bad))
    for f in FOLDERS:
        load(f)
        print(f"== {f.name}")
        build_one()
    if "--no-pdf" not in sys.argv:
        flat_bom()


def build_one():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, app, doc in (("assembly_instructions", "", instructions()), ("test", "A03", a03())):
        h = HERE / fname(app, name, "html")
        h.write_text(doc, encoding="utf-8")
        print(pdf(h, fname(app, name, "pdf")) or h.name)
    rows = a04_rows()
    h = HERE / fname("A04", "traveller", "html")
    h.write_text(a04_html(rows), encoding="utf-8")
    print(pdf(h, fname("A04", "traveller", "pdf")) or h.name)
    if "--no-pdf" in sys.argv:
        return
    with open(OUT / fname("A04", "traveller", "csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    cols = ["ref", "internal_pn", "rev", "description", "category", "qty", "unit", "manufacturer", "manufacturer_pn",
            "supplier", "supplier_pn", "link", "unit_price", "pack_qty", "currency", "price_date", "notes"]
    with open(OUT / fname("A01", "bom", "csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader(); w.writerows(bom)
    mf = HERE / "make_files"
    files = sorted(p for p in mf.rglob("*") if p.is_file()) if mf.exists() else []
    with zipfile.ZipFile(OUT / fname("A02", "make_files", "zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(mf))
    print(fname("A01", "bom", "csv"), fname("A04", "traveller", "csv"), f"{fname('A02', 'make_files', 'zip')} ({len(files)} files)")


if __name__ == "__main__":
    main()
