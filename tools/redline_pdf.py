"""Mark up the build documents as they stood before a build's corrections (SOP-004 section 10, redlines).

    python tools/redline_pdf.py <folder of the PDFs as the build started from them> [note]

Run from the repo root. Inputs: the PDFs as approved for build (taken from git, e.g. `git show <commit>:<path>`),
and 02_design/build_document/redlines.csv (SOP-004-A10). Output: one <name>_redlined.pdf per document in
02_design/build_document/redlines/.

Each correction is struck through in red where its old text is printed, with its number and date in the left margin
and the new text in red under the page's content. Where the old text is not printed as written, the words in the
`find` column are boxed instead. The last pages list every correction: where, old text, new text, reason, who.
`document` in redlines.csv names the documents a correction marks (part of the file name, several separated by ;
"-" for none); when it is empty, every document that prints the old text is marked.
The optional note is printed in the introduction (e.g. who made the marks and when).
Needs PyMuPDF (pip install pymupdf).
"""
import csv
import re
import sys
import textwrap
from pathlib import Path

import pymupdf

OLD = Path(sys.argv[1])
NOTE = sys.argv[2] if len(sys.argv) > 2 else ""
OUT = Path("02_design/build_document/redlines")
RED = (0.8, 0, 0)

reds = list(csv.DictReader(open("02_design/build_document/redlines.csv", encoding="utf-8")))
clean = lambda t: re.sub(r"[*`]", "", t or "").strip()
split = lambda t: [x.strip() for x in (t or "").split(";") if x.strip()]


def find(doc, text, extra):
    """(page index, rects, exact): the old text if it is printed, else its first words, else a keyword."""
    words = clean(text).split()
    tries = []
    if words:
        first = re.split(r"(?<=[.;:]) ", clean(text))[0]
        tries += [first, " ".join(words[:12]), " ".join(words[:6])]
    for probe in tries:
        if len(probe) < 8:
            continue
        for i, pg in enumerate(doc):
            r = pg.search_for(probe)
            if r:
                return i, r, True
    for probe in extra:
        for i, pg in enumerate(doc):
            r = pg.search_for(probe)
            if r:
                return i, r[:1], False
    return None, [], False


OUT.mkdir(parents=True, exist_ok=True)
report = []
for src in sorted(OLD.glob("*.pdf")):
    name = src.name
    title = re.sub(r"_rev_.*", "", src.stem).replace("_", " ")
    doc = pymupdf.open(src)
    listed, notes, taken = [], {}, set()
    for r in reds:
        docs = split(r.get("document"))
        if docs == ["-"] or (docs and not any(d.lower() in name.lower() for d in docs)):
            continue
        i, rects, exact = find(doc, r["was"], split(r.get("find")))
        if not rects and not docs:
            continue          # no document named, and this one does not print the old text
        where = "not marked on a page"
        if rects:
            pg = doc[i]
            if exact:
                # strike every sentence of the old text that is printed on this page, not only the first
                for sent in re.split(r"(?<=[.;:]) ", clean(r["was"]))[1:]:
                    if len(sent) >= 8:
                        rects = rects + pg.search_for(sent)
                for q in rects:
                    a = pg.add_strikeout_annot(q)
                    a.set_colors(stroke=RED)
                    a.set_info(title=r["id"], content="Now: " + clean(r["now"]))
                    a.update()
            else:
                a = pg.add_rect_annot(rects[0] + (-2, -2, 2, 2))
                a.set_colors(stroke=RED)
                a.set_border(width=1.2)
                a.set_info(title=r["id"], content="Now: " + clean(r["now"]))
                a.update()
            x0 = 8      # in the left margin, level with the mark, so the label never covers text
            y0 = rects[0].y0
            while (i, round(y0 / 16)) in taken:      # two corrections at one place: the later label goes below
                y0 += 16
            taken.add((i, round(y0 / 16)))
            pg.insert_text((x0, y0 + 6), r["id"], fontsize=7, color=RED, fontname="hebo")
            pg.insert_text((x0, y0 + 13), r["raised"], fontsize=5.5, color=RED, fontname="helv")   # the date it was raised
            pg.draw_line((x0, y0 + 15), (x0 + 30, y0 + 15), color=RED, width=0.8)
            if not exact:      # a boxed mark also carries its number under the box, where nothing is printed there
                spot = pymupdf.Rect(rects[0].x0, rects[0].y1 + 2, rects[0].x0 + 22, rects[0].y1 + 8)
                if not any(pymupdf.Rect(w[:4]).intersects(spot) for w in pg.get_text("words")):
                    pg.insert_text((spot.x0, spot.y1 - 1), r["id"], fontsize=5, color=RED, fontname="hebo")
            notes.setdefault(i, []).append(f"{r['id']} ({r['raised']})  now:  " + clean(r["now"]))
            where = f"page {i + 1}, " + ("old text struck through" if exact else "line boxed")
        listed.append((r, where))
        report.append((r["id"], name, where))
    if not listed:
        continue
    # the new text, in red, in the free space under the page's content (where there is room)
    for i, items in notes.items():
        pg = doc[i]
        blocks = [b for b in pg.get_text("blocks") if b[4].strip()]
        footer = min([b[1] for b in blocks if b[1] > pg.rect.height - 60] or [pg.rect.height - 40])
        used = [b[3] for b in blocks if b[3] < footer]
        used += [im["bbox"][3] for im in pg.get_image_info() if im["bbox"][3] < footer + 30]
        used += [d["rect"].y1 for d in pg.get_drawings() if d["rect"].y1 < footer + 30 and d["rect"].height < pg.rect.height * 0.9]
        yy = max(used or [60]) + 16
        for it in items:
            lines = textwrap.wrap(it, 118)
            need = len(lines) * 10 + 6
            if yy + need > footer - 6:
                break
            for ln in lines:
                pg.insert_text((50, yy), ln, fontsize=7.5, color=RED, fontname="helv")
                yy += 10
            yy += 6
    # the list pages
    W, H = doc[0].rect.width, doc[0].rect.height
    pg = doc.new_page(width=W, height=H)
    y = 50

    def put(text, size=9, color=(0, 0, 0), font="helv", indent=0, gap=3):
        global pg, y
        width = int((W - 100 - indent) / (size * 0.5))
        for para in str(text).split("\n"):
            for ln in textwrap.wrap(para, width) or [""]:
                if y > H - 50:
                    pg = doc.new_page(width=W, height=H)
                    y = 50
                pg.insert_text((50 + indent, y), ln, fontsize=size, color=color, fontname=font)
                y += size + 3
        y += gap

    put(f"Redlines: {title}", 14, RED, "hebo", gap=6)
    dates = sorted(r["raised"] for r, _ in listed)
    builds = ", ".join(dict.fromkeys(r["build"] for r, _ in listed if r.get("build")))
    put(f"{len(listed)} corrections, raised {dates[0]} to {dates[-1]}. Each mark on the pages carries its number and the date it was raised.", 9, RED, gap=6)
    put("This is the document as the build started from it" + (f" (build {builds})" if builds else "") + ". The red marks are the corrections found "
        "while building and testing. They were added to this copy afterwards from 02_design/build_document/redlines.csv; they are not hand "
        "markup by the builder. Each number is listed below with the old text, the new text and the reason. The released document in "
        "03_build_package/ includes every correction whose status is incorporated; changes to pictures are not marked here."
        + (" " + NOTE if NOTE else ""), 9, gap=10)
    for r, where in listed:
        put(f"{r['id']}   {r['raised']}   {r['where']}   ({where})", 9.5, RED, "hebo")
        if clean(r["was"]):
            put("Was:  " + clean(r["was"]), 8.5, (0.35, 0.35, 0.35), indent=12)
        put("Now:  " + clean(r["now"]), 8.5, indent=12)
        put("Why:  " + clean(r["reason"]) + "   Raised by: " + clean(r["raised_by"]) + "   Status: " + clean(r.get("status")), 8.5, (0.35, 0.35, 0.35), indent=12, gap=9)
    out = OUT / name.replace(".pdf", "_redlined.pdf")
    doc.save(out, garbage=3, deflate=True)
    print(out.as_posix(), doc.page_count, "pages,", len(listed), "corrections")
for row in report:
    print(row)
