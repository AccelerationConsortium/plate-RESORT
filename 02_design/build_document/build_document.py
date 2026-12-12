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
COLOUR = {"A": "#e07b00", "B": "#1f77b4", "C": "#2a9d8f", "H": "#8e44ad"}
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


def badge(pn):
    ref = by_pn[pn]["ref"]
    return f'<span class="bdg" style="background:{COLOUR[ref[0]]}">{ref}</span>'


def fname(app, name, ext):
    return f"{PN}-{app}_{name}_rev_{REV}.{ext}" if app else f"{PN}_{name}_rev_{REV}.{ext}"


CSS = """body{font-family:Segoe UI,Arial,sans-serif;font-size:10.5pt;margin:18mm 16mm;color:#222}
h1{font-size:20pt;margin:0 0 4px}h2{font-size:14pt;margin:18px 0 6px;border-bottom:2px solid #333}
h3{font-size:12pt;margin:12px 0 4px}table{border-collapse:collapse;width:100%;margin:4px 0 8px}
td,th{border:1px solid #bbb;padding:3px 5px;vertical-align:top;text-align:left}th{background:#eee}
.bdg{color:#fff;border-radius:3px;padding:1px 5px;font-weight:600;font-size:9.5pt}
.step{page-break-inside:avoid;border:1px solid #999;border-radius:4px;padding:6px 10px;margin:8px 0}
.n{font-size:18pt;font-weight:700;margin-right:8px}.note{color:#444;font-size:9.5pt}
.tb td{border:none;padding:1px 8px 1px 0}.gap{color:#a00}
.th{width:30mm;text-align:center}.th img{max-width:28mm;max-height:20mm;object-fit:contain}\ntr{page-break-inside:avoid}.fig{display:block;width:100%;max-height:105mm;margin:6px 0}.cover{display:block;max-width:100%;max-height:150mm;width:auto;height:auto;object-fit:contain;margin:10px auto}"""


def thumb(pn):
    p = HERE / "pictures" / "parts" / f"{pn}.png"
    return f"<img src='pictures/parts/{e(pn)}.png' alt='{e(pn)}'>" if p.exists() else "<span class='note'>no model</span>"


def figure(s):
    """Step picture with callout bubbles in side margins, leaders to each point of the part."""
    if not s.get("img"):
        return ""
    w, h, pad, r = s["w"], s["h"], 130, 26
    sides = {"L": [], "R": []}
    for pn, pts in s.get("callouts", {}).items():
        if pn not in by_pn or not pts:
            continue
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        sides["L" if mx < w / 2 else "R"].append([my, pn, pts])
    g = [f'<image href="{e(s["img"])}" x="0" y="0" width="{w}" height="{h}"/>']
    for side, items in sides.items():
        items.sort()
        gap = 2 * r + 12
        for i, it in enumerate(items):
            it[0] = max(it[0], r + 4, items[i - 1][0] + gap if i else 0)
        over = items[-1][0] - (h - r - 4) if items else 0
        if over > 0:
            for it in items:
                it[0] -= over
        bx = -pad / 2 if side == "L" else w + pad / 2
        for by, pn, pts in items:
            ref = by_pn[pn]["ref"]
            col = COLOUR[ref[0]]
            for x, y in pts:
                ex = bx + (r if side == "L" else -r)
                g.append(f'<line x1="{ex:.0f}" y1="{by:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="3"/>'
                         f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="{col}"/>')
            g.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{r}" fill="{col}"/>'
                     f'<text x="{bx:.0f}" y="{by + 8:.0f}" text-anchor="middle" font-size="24" font-weight="700" fill="#fff">{e(ref)}</text>')
    return (f'<svg class="fig" viewBox="{-pad} 0 {w + 2 * pad} {h}" preserveAspectRatio="xMidYMid meet" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(g)}</svg>')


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
    b.append("<h2>Before you start</h2>")
    for k, t in (("tools", "Tools"), ("consumables", "Consumables"), ("safety", "Safety")):
        b.append(f"<h3>{t}</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in bf[k]) + "</ul>")
    b.append("<h2>Parts</h2>")
    for c in "ABCH":
        rows = [r for r in bom if r["ref"][0] == c]
        if not rows:
            continue
        b.append(f"<h3>{CLASS[c]}</h3><table><tr><th>Ref</th><th>Picture</th><th>PN</th><th>Description</th><th>Qty</th></tr>" + "".join(
            f"<tr><td>{badge(r['internal_pn'])}</td><td class='th'>{thumb(r['internal_pn'])}</td><td>{e(r['internal_pn'])}</td>"
            f"<td>{e(r['description'])}</td><td>{e(r['qty'])}</td></tr>" for r in rows) + "</table>")
    if data["wires"] or wiring:
        b.append("<h2>Wires</h2><p>Build these first. Each W is then fitted in the step that names it.</p>")
    for w in data["wires"]:
        ends = [x for x in wiring if x["wire"] == w["id"]]
        parts = " + ".join(f"{badge(p)} &times;{q}" for p, q in w.get("parts", {}).items())
        b.append(f"<div class='step'><span class='n'>{e(w['id'])}</span><b>{e(w['title'])}</b><br>Parts: {parts or 'none'}"
                 "<table><tr><th>From</th><th>To</th><th>Cable</th><th>Terminals</th><th>Note</th></tr>" + "".join(
                     f"<tr><td>{e(x['from'])}</td><td>{e(x['to'])}</td><td>{e(x['cable'])}</td><td>{e(x['parts'])}</td><td>{e(x['notes'])}</td></tr>"
                     for x in ends) + "</table>" + "".join(f"<div class='note'>{e(n)}</div>" for n in w.get("notes", [])) + "</div>")
    ready = [x for x in wiring if x["wire"] not in {w["id"] for w in data["wires"]}]
    if ready:
        b.append("<h3>Ready-made cables</h3><table><tr><th>Wire</th><th>From</th><th>To</th><th>Cable</th></tr>" + "".join(
        f"<tr><td>{e(x['wire'])}</td><td>{e(x['from'])}</td><td>{e(x['to'])}</td><td>{e(x['cable'])}</td></tr>" for x in ready) + "</table>")
    b.append("<h2>Steps</h2>")
    for i, s in enumerate(data["steps"], 1):
        times = s.get("times", 1)
        parts = " + ".join(f"{badge(p)} &times;{q}" for p, q in s.get("parts", {}).items())
        shared = " + ".join(f"{badge(p)}" for p in s.get("shared", {}))
        b.append(f"<div class='step'><span class='n'>{i}</span><b>{e(s['title'])}</b>"
                 + (f" <b>&times;{times}</b>" if times > 1 else "")
                 + f"<br>Parts{' (for one)' if times > 1 else ''}: {parts or 'none'}"
                 + (f"<br>Also: {shared}" if shared else "")
                 + (f"<br>Wires: {', '.join(s['wires'])}" if s.get("wires") else "")
                 + (f"<br>Tools: {e(s['tools'])}" if s.get("tools") else "")
                 + figure(s)
                 + "".join(f"<div class='note'>{e(n)}</div>" for n in s.get("notes", [])) + "</div>")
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
