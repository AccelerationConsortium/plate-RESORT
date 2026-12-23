"""Project lifecycle tracker: python tools/lifecycle.py

Writes lifecycle.html in the repo root (the dashboard) and one readable page per record in lifecycle/, for a
project manager or an auditor who does not use git. Nothing is entered here: every number, table and link
is read from the project's own records (plan.yaml, reviews, findings, ECRs, nonconformances, builds,
purchases, the build package), so the pages are a view of the records, never a second copy. Regenerate
after any change to them.

- CSV records become tables with a filter box and coloured statuses.
- YAML records become labelled fields and tables, with the original text (and its comments) below.
- Markdown records are rendered, with their header block as a summary box.
Every page links to the original file in the repository at the commit the page was generated from: that
file, not the page, is the record.

It works on any minimalQMS product repo (the folder layout of INTERFACES.md); a record that does not exist
yet is left out. Needs only Python and PyYAML. Open lifecycle.html from disk, or serve the repo root with
GitHub Pages.
"""
import csv
import datetime as dt
import html
import io
import re
import sys
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = "lifecycle"
E = html.escape
# Gate names as in SOP-004 (gate checklists), each with what it means in plain words.
GATES = {"G0": ("Scope approved", "What is being made, and why"),
         "G1": ("Requirements reviewed", "What it must do, and what could go wrong"),
         "G2": ("Design freeze", "The design is approved for building"),
         "G3": ("Verified", "Built units pass their tests"),
         "G4": ("Released", "Released for use; lessons recorded")}
SKIP = ("qms/forms/", ".github/", OUT + "/", "tools/")
PREFIX = ""          # "" while writing the dashboard, "../" while writing a page in lifecycle/


def gate(g, title=True):
    """'G2' -> 'Gate 2: Design freeze'."""
    n = f"Gate {g[1:]}" if re.fullmatch(r"G\d+", str(g)) else str(g)
    return f"{n}: {GATES[g][0]}" if title and g in GATES else n


def sh(*a):
    try:
        return subprocess.run(a, cwd=ROOT, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        return ""


SHA = sh("git", "rev-parse", "HEAD")
REMOTE = re.sub(r"\.git$", "", sh("git", "remote", "get-url", "origin"))
ONLINE = bool(SHA and REMOTE.startswith("https://"))
TRACKED = [f for f in sh("git", "ls-files").splitlines() if f] or [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and ".git/" not in p.as_posix()]
FILES = [f for f in TRACKED if not f.startswith(SKIP) and f not in ("lifecycle.html", "AGENTS.md", "CLAUDE.md")]
PAGED = {f for f in FILES if f.lower().endswith((".csv", ".md", ".yaml", ".yml"))}
DIRS = sorted({str(Path(f).parent).replace("\\", "/") for f in FILES} - {"."})
DIRS = sorted(set(DIRS) | {"/".join(d.split("/")[:n]) for d in DIRS for n in range(1, d.count("/") + 1)})


def page_name(path):
    return path.strip("/").replace("/", "__") + ".html"


def href(path):
    path = str(path).replace("\\", "/").strip("/")
    if path in PAGED or path in DIRS:
        return f"{PREFIX}{OUT}/{page_name(path)}"
    return PREFIX + path


def a(path, text=None):
    """Link to a record's readable page (or to the file itself) if it exists, plain text if not."""
    if not path or not (ROOT / str(path)).exists():
        return E(text or str(path or ""))
    return f"<a href='{E(href(path))}'>{E(text or Path(str(path)).name)}</a>"


# Numbers that are named in a record's text and can be followed: where each kind is kept.
ID_LISTS = {"REQ": "01_requirements/requirements.yaml", "RISK": "01_requirements/risks.csv", "ECR": "00_planning/ecrs.csv",
            "FI": "02_design/future_improvements.csv", "RL": "02_design/build_document/redlines.csv"}
ID_FILES = {"NC": "nonconformance/{id}.md", "DEV": "deviations/{id}.md", "DR": "02_design/reviews/{id}"}
ID_RE = re.compile(r"(?<![\w/.-])(REQ|RISK|ECR|FI|RL|NC|DEV|DR|TP|AN)-(\d{3})(?![\w-])|(?<![\w/.-])(B\d{3})(?![\w-])")
COMMIT_RE = re.compile(r"\b(commits?:? )([0-9a-f]{7,40})\b")
PR_RE = re.compile(r"(?<!rulebook )(?<!playbook )(?<!library )(?<!private )\b(PR #|pull request #?)(\d+)\b", re.I)
NO_LINK = ("a", "pre", "code", "script", "style", "title", "h1", "h2", "summary", "button", "textarea")
_known = {}


def _commit(m):
    h = m.group(2)
    if h not in _known:
        _known[h] = bool(sh("git", "cat-file", "-t", h))        # only a commit of this repository is linked
    return f"{m.group(1)}<a href='{E(REMOTE)}/commit/{h}'>{h}</a>" if _known[h] else m.group(0)


def _id(m, here):
    if m.group(3):                                               # a build, B001
        path = f"builds/{m.group(3)}"
    else:
        kind, rid = m.group(1), f"{m.group(1)}-{m.group(2)}"
        if kind in ID_LISTS:
            path = ID_LISTS[kind]
        elif kind in ID_FILES:
            path = ID_FILES[kind].format(id=rid)
        else:                                                    # a test procedure or an analysis: the file named after it
            hit = sorted(f for f in FILES if f.startswith("02_design/test_procedures/") and rid in Path(f).name)
            path = hit[0] if hit else ""
    if not path or path == here or here.startswith(path + "/") or not (ROOT / path).exists():
        return m.group(0)
    return f"<a href='{E(href(path))}'>{m.group(0)}</a>"


def autolink(html, here=""):
    """Link what a reader would want to follow, in the text only (never inside a tag, a link, code or a heading):
    a commit of this repository, a pull request of this repository, and a record number to where that record is kept."""
    parts, skip = re.split(r"(<[^>]+>)", html), 0
    for n, part in enumerate(parts):
        if n % 2:
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", part)
            if m and m.group(2).lower() in NO_LINK and not part.endswith("/>"):
                skip = max(0, skip + (-1 if m.group(1) else 1))
        elif not skip and part.strip():
            if ONLINE:
                part = COMMIT_RE.sub(_commit, part)
                part = PR_RE.sub(lambda m: f"<a href='{E(REMOTE)}/pull/{m.group(2)}'>{m.group(0)}</a>", part)
            pieces = re.split(r"(<a .*?</a>)", part)             # leave the links just made alone
            parts[n] = "".join(x if i % 2 else ID_RE.sub(lambda m: _id(m, here), x) for i, x in enumerate(pieces))
    return "".join(parts)


def rows(path):
    p = ROOT / path
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def yml(path):
    p = ROOT / path
    return yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None


def front(p):
    """Front matter, first heading and body of a Markdown record."""
    t = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    meta = {}
    if m:
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            meta = {}
    h = re.search(r"^# (.+)$", t, re.M)
    meta["_title"] = h.group(1).strip() if h else p.stem
    meta["_body"] = t[m.end():] if m else t
    return meta


def is_open(status):
    s = (status or "").strip().lower()
    return not s.startswith(("closed", "incorporated", "fixed", "approved", "superseded", "rejected", "done", "accepted", "transferred"))


def pill(text, kind=None):
    """Status badge. Every status maps to one of five colours, whatever its exact wording:
    done (green), open (amber), needs a decision (red), later or waiting (blue), dropped (grey)."""
    full = str(text or "").strip()
    s = full.lower()
    if s in ("p", "pass") or s.startswith(("closed", "approved", "incorporated", "fixed", "done", "accepted", "complete", "decided", "passed", "released")):
        cls = "done"
    elif s in ("n/a", "na") or s.startswith(("superseded", "rejected", "dropped", "cancelled", "out of scope", "transferred")):
        cls = "dropped"
    elif s in ("f", "fail") or s.startswith(("needs", "not decided", "not verified", "none", "failed")) or not s:
        cls, full = "decide", full or "not decided"
    elif "next iteration" in s or s.startswith(("waiting", "after", "later", "not now", "deferred")):
        cls = "later"
    else:
        cls = "open"
    short = {"p": "pass", "f": "fail"}.get(s) or re.split(r":| \(| by | \d{4}-\d\d-\d\d", full, maxsplit=1)[0]
    return f"<span class='pill {cls}' title='{E(full)}'>{E(short)}</span>"


def table(head, body, cls=""):
    if not body:
        return "<p class='none'>None recorded.</p>"
    return (f"<div class='tw'><table class='{cls}'><thead><tr>" + "".join(f"<th>{E(str(h))}</th>" for h in head) +
            "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) +
            "</tbody></table></div>")


TOC = []      # (id, title) of every section of the dashboard, in order: the contents list is made from it


def section(sid, title, inner, note="", open_=False):
    """A section of the dashboard: its heading is the handle that folds it. Summary sections start open, the rest folded."""
    TOC.append((sid, title))
    return (f"<section id='{sid}'><details{' open' if open_ else ''}><summary><h2>{E(title)}</h2></summary>"
            f"{f'<p class=note>{note}</p>' if note else ''}{inner}</details></section>")


# ---------------------------------------------------------------- readable pages

def inline(t):
    """Inline Markdown: code, bold, italic, links; a quoted repo path becomes a link to its page."""
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`", t):
        out.append(_emph(t[pos:m.start()]))
        code = m.group(1)
        target = code.strip("/")
        out.append(f"<a href='{E(href(target))}'><code>{E(code)}</code></a>" if (target in PAGED or target in DIRS or target in FILES)
                   else f"<code>{E(code)}</code>")
        pos = m.end()
    out.append(_emph(t[pos:]))
    return "".join(out)


def _emph(t):
    t = E(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f"<a href='{_mdlink(m.group(2))}'>{m.group(1)}</a>", t)
    t = re.sub(r"(?<![\w\"'=/])(https?://[^\s<)]+)", r"<a href='\1'>\1</a>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?!\w)", r"<i>\1</i>", t)


def _mdlink(u):
    if re.match(r"[a-z]+:|#", u):
        return u
    u = u.split("#")[0].lstrip("./")
    return E(href(u)) if (ROOT / u).exists() else E(u)


def markdown(text):
    lines, out, i = text.split("\n"), [], 0
    para = []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def cells(s):
        return [c.strip() for c in s.strip().strip("|").split("|")]

    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + E("\n".join(lines[i + 1:j])) + "</pre>")
            i = j + 1
            continue
        h = re.match(r"(#{1,4}) (.+)", ln)
        if h:
            flush()
            n = len(h.group(1))
            out.append(f"<h{n}>{inline(h.group(2))}</h{n}>")
        elif ln.startswith("|") and i + 1 < len(lines) and re.match(r"\|[\s:|-]+\|?\s*$", lines[i + 1]):
            flush()
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            out.append(table(cells(ln), [[inline(c) for c in cells(r)] for r in lines[i + 2:j]]))
            i = j
            continue
        elif re.match(r"\s*([-*]|\d+\.) ", ln):
            flush()
            tag = "ol" if re.match(r"\s*\d+\. ", ln) else "ul"
            items = []
            while i < len(lines) and (re.match(r"\s*([-*]|\d+\.) ", lines[i]) or (lines[i].startswith(("  ", "\t")) and lines[i].strip())):
                m = re.match(r"(\s*)([-*]|\d+\.) (.*)", lines[i])
                if m:
                    items.append([len(m.group(1)), m.group(3)])
                elif items:
                    items[-1][1] += " " + lines[i].strip()
                i += 1
            base = min(d for d, _ in items)
            out.append(f"<{tag}>" + "".join(f"<li class='{'sub' if d > base else ''}'>{inline(t)}</li>" for d, t in items) + f"</{tag}>")
            continue
        elif ln.startswith(">"):
            flush()
            out.append("<blockquote>" + inline(ln.lstrip("> ")) + "</blockquote>")
        elif not ln.strip():
            flush()
        else:
            para.append(ln.strip())
        i += 1
    flush()
    return "".join(out)


def value(v):
    """A YAML value as HTML: mappings as labelled fields, lists of mappings as tables."""
    if isinstance(v, dict):
        return "<table class='kv'>" + "".join(f"<tr><th>{E(str(k))}</th><td>{cell(k, x)}</td></tr>" for k, x in v.items()) + "</table>"
    if isinstance(v, list):
        if v and all(isinstance(x, dict) for x in v):
            keys = list(dict.fromkeys(k for x in v for k in x))
            return table(keys, [[cell(k, x.get(k)) for k in keys] for x in v])
        return "<ul>" + "".join(f"<li>{value(x)}</li>" for x in v) + "</ul>" if v else "<span class='none'>none</span>"
    if v is None or v == "":
        return "<span class='none'>–</span>"
    return inline(str(v))


def cell(col, v):
    c = str(col).lower()
    if isinstance(v, (dict, list)):
        return value(v)
    if c in ("status", "pass_fail", "state") and str(v or "").strip():
        return pill(v)
    if c == "gate" and str(v) in GATES:
        return E(gate(str(v)))
    return value(v)


def csv_page(text, folder=""):
    """A CSV as tables. Blank rows split it into blocks: a block of 1 or 2 columns is shown as fields.
    Photos the record names that are kept in its own folder are linked where they are named and shown below it."""
    blocks, cur = [], []
    for r in csv.reader(io.StringIO(text)):
        if any(c.strip() for c in r):
            cur.append(r)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    out = []
    for b in blocks:
        if all(len([c for c in r if c.strip()]) <= 2 for r in b) and max(len(r) for r in b) <= 3 or max(len(r) for r in b) <= 2:
            out.append("<table class='kv'>" + "".join(f"<tr><th>{E(r[0])}</th><td>{inline(r[1] if len(r) > 1 else '')}</td></tr>" for r in b) + "</table>")
        else:
            head = b[0]
            out.append(f"<p class='note'>{len(b) - 1} rows</p>" +
                       table(head, [[cell(head[n] if n < len(head) else "", c) for n, c in enumerate(r)] for r in b[1:]], "data"))
    html = "".join(out)
    named = [f for f in FILES if f.startswith(folder + "/") and "/" not in f[len(folder) + 1:]
             and f.lower().endswith((".jpg", ".jpeg", ".png")) and Path(f).name in text] if folder else []
    if named:
        parts = re.split(r"(<[^>]+>)", html)        # link the names in the text only, never inside a tag
        for n in range(0, len(parts), 2):
            for f in named:
                parts[n] = parts[n].replace(E(Path(f).name), f"<a href='../{E(f)}'>{E(Path(f).name)}</a>")
        html = "".join(parts) + (f"<h3>Photos named in this record</h3><p class='note'>{len(named)} photo{'s' if len(named) != 1 else ''}, kept in <code>{E(folder)}/</code>.</p>"
                                 "<div class='thumbs'>" + "".join(f"<a href='../{E(f)}'><img loading='lazy' src='../{E(f)}' alt='{E(Path(f).name)}'><span>{E(Path(f).name)}</span></a>" for f in named) + "</div>")
    return "<input class='filter' placeholder='Filter rows…' oninput='flt(this.value)'>" + html


def write_page(path, title, inner, kind):
    crumbs, parts = ["<a href='../lifecycle.html'>Lifecycle tracker</a>"], path.split("/")
    for n in range(1, len(parts)):
        crumbs.append(f"<a href='{page_name('/'.join(parts[:n]))}'>{E(parts[n - 1])}</a>")
    orig = (f"<a href='{E(REMOTE)}/{'tree' if kind == 'Folder' else 'blob'}/{SHA}/{E(path)}'>original in the repository (commit {SHA[:7]})</a>"
            if ONLINE else f"<a href='../{E(path)}'>original file</a>")
    (ROOT / OUT / page_name(path)).write_text(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{E(title)}</title><style>{CSS}</style></head><body><main><div class='crumb'>{' / '.join(crumbs)}</div>"
        f"<h1 class='rec'>{E(title)}</h1><p class='meta'>{E(kind)} · <code>{E(path)}</code> · {orig}. The original file is the record; this page is a view of it.</p>"
        f"<section class='doc'>{autolink(inner, path)}</section></main><script>{JS}{NEWTAB_JS}</script></body></html>", encoding="utf-8")


def write_pages():
    global PREFIX
    PREFIX = "../"
    out = ROOT / OUT
    out.mkdir(exist_ok=True)
    for old in out.glob("*.html"):
        old.unlink()
    for f in sorted(PAGED):
        text = (ROOT / f).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        raw = f"<details class='raw'><summary>Original text, with its comments</summary><pre>{E(text)}</pre></details>"
        try:
            if f.lower().endswith(".csv"):
                write_page(f, Path(f).name, csv_page(text, str(Path(f).parent).replace("\\", "/")), "Table (CSV)")
            elif f.lower().endswith(".md"):
                meta = front(ROOT / f)
                body, title = meta.pop("_body"), meta.pop("_title")
                write_page(f, title, (f"<div class='summary'>{value(meta)}</div>" if meta else "") + markdown(body), "Document")
            else:
                write_page(f, Path(f).name, value(yaml.safe_load(text)) + raw, "Structured record (YAML)")
        except Exception as err:      # a record this script cannot lay out is still shown, as text
            write_page(f, Path(f).name, f"<p class='note'>Shown as text ({E(type(err).__name__)}).</p><pre>{E(text)}</pre>", "Record")
    for d in DIRS:
        subs = [x for x in DIRS if x.startswith(d + "/") and "/" not in x[len(d) + 1:]]
        files = [f for f in FILES if f.startswith(d + "/") and "/" not in f[len(d) + 1:]]
        imgs = [f for f in files if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        inner = table(["Name", "Kind"], [(a(x, Path(x).name + "/"), "folder") for x in subs] +
                      [(a(f), E(Path(f).suffix.lstrip(".").upper() or "file")) for f in files])
        inner += "<div class='thumbs'>" + "".join(f"<a href='../{E(f)}'><img loading='lazy' src='../{E(f)}' alt='{E(Path(f).name)}'><span>{E(Path(f).name)}</span></a>" for f in imgs) + "</div>"
        write_page(d, d + "/", inner, "Folder")
    PREFIX = ""
    return len(PAGED) + len(DIRS)


# ---------------------------------------------------------------- dashboard

def write_readme_table(ver_rows, ver_note):
    """Keep the README's verification table the same as the tracker's: rewrite what is between the markers."""
    p = ROOT / "README.md"
    if not p.exists():
        return
    t = p.read_text(encoding="utf-8")
    a0, a1 = "<!-- verification:start (written by tools/lifecycle.py from requirements.yaml; do not edit by hand) -->", "<!-- verification:end -->"
    if a0 not in t or a1 not in t:
        return
    md = lambda x: str(x).replace("|", "/").replace("\n", " ")
    body = []
    for title, rows_ in ver_rows:
        if not rows_:
            continue
        body += ["**" + title + "**", "", "| ID | Requirement | Verified by | Result |", "|---|---|---|---|"]
        for i, st, me, by, res, note, ev in rows_:
            r = ("**" + res + "**" if not res.lower().startswith("pass") else res) + (": " + note if note else "")
            body.append(f"| {md(i)} | {md(st)} | {md(me)}: {md(by)} | {md(r)} |")
        body.append("")
    body = body[:-1]
    new = t[:t.index(a0) + len(a0)] + "\n" + "\n".join(body) + "\n" + t[t.index(a1):]
    if new != t:
        p.write_text(new, encoding="utf-8", newline="\n")


# Every kind of number used in a project, in plain words. The formats are defined in minimalQMS docs/INTERFACES.md ("IDs",
# "Part numbers"); this is the reader's copy. (prefix or pattern, what it is, where its list is kept). {C} is the project code.
KEY = [
    ("Product and parts", [
        ("{C}", "Project code: three letters, one per project. Every number of this product starts with it", ""),
        ("{C}-A-0001", "Assembly part number: the product, or a sub-assembly (the A means assembly)", "02_design/build_document/bom.csv"),
        ("{C}-0001", "Custom part number: a part made for this product (printed, machined, a PCB)", "02_design/build_document/bom.csv"),
        ("ECM-0004, HWB-0036", "Bought part number: three letters for the kind of part (ECM electronics module, HWB bolt or screw, ...), from the shared parts library", "02_design/build_document/bom.csv"),
        ("rev A", "Revision of a part or document: a letter, raised when a released design changes", ""),
        ("{C}-A-0001-YYMMDDA", "Serial number of one built unit: assembly number, the date its build started (YYMMDD) and a letter", "builds/"),
        ("{C}-A-0001-revA", "Release tag: the released revision of the whole product", ""),
        ("A1, B4, H2, W1", "Line on the bill of materials: A custom part, B bought part, H hardware, W wire. Used in the assembly pictures", "02_design/build_document/bom.csv"),
    ]),
    ("Plan and requirements", [
        ("G0 to G4", "Gates: scope approved, requirements reviewed, design freeze, verified, released", "00_planning/plan.yaml"),
        ("REQ-001", "Requirement: one thing the product must do or be", "01_requirements/requirements.yaml"),
        ("RISK-001", "Risk: one thing that could go wrong, with its control", "01_requirements/risks.csv"),
        ("ECR-001", "Engineering change request: a change to something already approved", "00_planning/ecrs.csv"),
    ]),
    ("Design, reviews and tests", [
        ("DR-001", "Design review: a formal review with a recorded decision; one per gate or gate group", "02_design/reviews/"),
        ("G1-F1, G2R-3, B001-C1", "Review finding: something a review or check raised. The first part says where it came from (G1 review, G2 review, build B001's check)", "02_design/reviews/findings.csv"),
        ("TP-001", "Test procedure", "02_design/test_procedures/"),
        ("AN-001", "Analysis: a requirement shown by calculation or from datasheets, not by a test", "02_design/test_procedures/"),
        ("RL-001", "Redline: a correction to a build document found while building", "02_design/build_document/redlines.csv"),
        ("FI-001", "Future improvement: an idea or lesson for a later revision", "02_design/future_improvements.csv"),
        ("A01 to A06", "Appendix of the build document: A01 bill of materials, A02 make files, A03 test procedure, A04 build traveller, A05 incoming inspection, A06 software", "03_build_package/"),
    ]),
    ("Building and buying", [
        ("B001", "Build: one batch of units built together", "builds/"),
        ("P-0001", "Purchase line: one part on one order", "purchasing/purchases.csv"),
        ("NC-001", "Nonconformance: something that did not follow the design or the procedures", "nonconformance/"),
        ("DEV-001", "Deviation: a planned, approved departure from a procedure or the design, for a stated scope", "deviations/"),
        ("EQ-001", "Equipment: a test or measuring tool, listed in the lab's own repository", ""),
        ("QUAL-001", "Process qualification, e.g. a printer and material shown to make good parts; in the lab's own repository", ""),
    ]),
    ("About the procedures themselves", [
        ("SOP-001 to SOP-008", "Procedures of minimalQMS; SOP-004-A06 is appendix 6 of SOP-004 (a form or template)", "qms/forms/"),
        ("Q1, Q2, ...", "Finding about minimalQMS itself, raised by this project", "qms/qms-findings.csv"),
    ]),
]


def key_section(code):
    out = "<p>Every kind of number used on this page and in the repository. A number is never reused.</p>"
    for title, items in KEY:
        out += f"<h3>{E(title)}</h3>" + table(["Looks like", "What it is", "Where its list is kept"],
                                              [(f"<code>{E(k.replace('{C}', code))}</code>", E(d), a(w) if w and (ROOT / w).exists() else "–") for k, d, w in items])
    return out


def traveller(p):
    """(serial, passed, total, open checks) of one traveller CSV."""
    lines = list(csv.reader(open(p, encoding="utf-8", newline="")))
    serial = next((r[1] for r in lines if r and r[0] == "serial_number" and len(r) > 1), "")
    i = next((n for n, r in enumerate(lines) if r and r[0] == "stage"), None)
    checks = [r for r in lines[i + 1:] if len(r) >= 3 and r[0] and r[0] not in ("notes", "photos")] if i is not None else []
    done = [r for r in checks if r[2].strip()]
    return serial, len(done), len(checks), [f"{r[0]}: {r[1]}" for r in checks if not r[2].strip()]


LEGEND = ("<p class='legend'>" + " ".join(pill(t) for t in ("done", "open", "needs a decision", "later", "dropped")) + "</p>")
APPROVAL = r"(\S+\.md)\s*\((.*?)\)(.*)$"


def main():
    today = dt.date.today()
    npages = write_pages()
    plan = yml("00_planning/plan.yaml") or {}
    copier = yml(".copier-answers.yml") or {}
    name = copier.get("project_name") or (front(ROOT / "README.md")["_title"] if (ROOT / "README.md").exists() else ROOT.name)
    pn = plan.get("product", "")

    gates = plan.get("gates") or []
    current = next((g["gate"] for g in gates if not g.get("actual")), None)
    gate_of = {}                                   # review folder -> gate it approved
    steps = []
    for g in gates:
        ap = g.get("approval") or ""
        m = re.match(APPROVAL, ap)
        if m:
            gate_of[str(Path(m.group(1)).parent).replace("\\", "/")] = g["gate"]
        def day(d):
            """2026-12-04 -> '4 Dec 2026'."""
            try:
                x = dt.date.fromisoformat(str(d))
                return f"{x.day} {x.strftime('%b %Y')}"
            except ValueError:
                return str(d or "-")

        sub_ = ""
        if g.get("actual"):
            state, label, mark = "done", day(g["actual"]), "✓"
            try:
                late = (dt.date.fromisoformat(str(g["actual"])) - dt.date.fromisoformat(str(g["target"]))).days
                sub_ = "on the target date" if late == 0 else f"{abs(late)} day{'s' if abs(late) != 1 else ''} {'after' if late > 0 else 'before'} the target ({day(g['target'])})"
            except (ValueError, KeyError, TypeError):
                pass
        elif g["gate"] == current:
            late = g.get("target") and str(g["target"]) < str(today)
            state, label, mark = "now", "In progress", "●"
            sub_ = f"target {day(g.get('target'))}" + (", now past" if late else "")
        else:
            state, label, mark, sub_ = "todo", "Not started", "", f"target {day(g.get('target'))}"
        who = (m.group(2).split(",")[0].strip() if m else "")
        what = (m.group(3).lstrip(": ").strip() if m else "")
        ev = ((f"Approved by {E(who)}: " if who else "") + a(m.group(1), "record") + (f"<div class='who'>{E(what[:1].upper() + what[1:])}</div>" if what else "")) if m else E(ap)
        title, plain = GATES.get(g["gate"], ("", ""))
        target = {"G0": "planning", "G1": "requirements", "G2": "design", "G3": "builds", "G4": "package"}.get(g["gate"], "gates")
        steps.append(f"<li class='{state}'><div class='gnode'>{mark}</div><div class='gnum'>{E(gate(g['gate'], False))}</div>"
                     f"<div class='gname'><a href='#{target}'>{E(title)}</a></div><div class='gplain'>{E(plain)}</div>"
                     f"<div class='gstat'>{E(label)}</div><div class='gsub'>{E(sub_)}</div><div class='gev'>{ev}</div></li>")

    # A review is minutes.md with package.md, or one review.md holding both (SOP-004 section 3a, "balanced").
    reviews = []
    for d in sorted(p for p in (ROOT / "02_design/reviews").glob("*") if p.is_dir()):
        rec = next((d / n for n in ("minutes.md", "review.md") if (d / n).exists()), None)
        if rec is None:
            continue
        r = front(rec) | {"_dir": d.relative_to(ROOT).as_posix(), "_rec": rec.name}
        m = re.search(r"https://claude\.ai/artifact/\w+", rec.read_text(encoding="utf-8"))
        r["_copy"] = m.group(0) if m else ""
        reviews.append(r)
    findings = rows("02_design/reviews/findings.csv")
    ecrs = rows("00_planning/ecrs.csv")
    ncs = [front(p) | {"_path": p.relative_to(ROOT).as_posix()} for p in sorted(ROOT.glob("nonconformance/NC-*.md"))]
    devs = [front(p) | {"_path": p.relative_to(ROOT).as_posix()} for p in sorted(ROOT.glob("deviations/*.md"))]
    redlines = rows("02_design/build_document/redlines.csv")
    risks = rows("01_requirements/risks.csv")
    reqs = yml("01_requirements/requirements.yaml") or []
    reqs = reqs if isinstance(reqs, list) else reqs.get("requirements", [])
    purchases = rows("purchasing/purchases.csv")
    open_f = [f for f in findings if is_open(f.get("status"))]
    open_nc = [n for n in ncs if is_open(str(n.get("status")))]
    open_rl = [r for r in redlines if is_open(r.get("status"))]
    open_ecr = [e for e in ecrs if is_open(e.get("status"))]
    open_risk = [r for r in risks if is_open(r.get("status"))]
    not_rcvd = [p for p in purchases if not ((p.get("received_date") or "").strip() or (p.get("received_qty") or "").strip())]

    def reopened(e):
        """What a change request reopened and has not closed again: requirements whose result, and risks whose
        status, name it, e.g. `not verified (ECR-005)` or `open (ECR-005)` (SOP-001 section 6)."""
        tag = f"({e.get('id', '')})"
        out = [str(r.get("id", "")) for r in reqs if tag in str(r.get("result") or "") and not str(r.get("result") or "").lower().startswith("pass")]
        return out + [str(r.get("id", "")) for r in risks if tag in str(r.get("status") or "") and is_open(r.get("status"))]

    builds = []
    for b in sorted(ROOT.glob("builds/*/build.yaml")):
        d = yaml.safe_load(b.read_text(encoding="utf-8")) or {}
        folder = b.parent.relative_to(ROOT).as_posix()
        units = []
        for t in sorted(b.parent.glob("traveller*.csv")):
            serial, done, total, missing = traveller(t)
            units.append((serial or "(no serial yet)", done, total, missing, t.relative_to(ROOT).as_posix()))
        builds.append((d, folder, units, sorted(p.relative_to(ROOT).as_posix() for p in b.parent.glob("*.jpg"))))
    checks_done = sum(u[1] for b in builds for u in b[2])
    checks_all = sum(u[2] for b in builds for u in b[2])
    asm = (builds[-1][0].get("assembly") or {}) if builds else {}
    state = asm.get("state") or ("released" if any(g["gate"] == "G4" and g.get("actual") for g in gates) else "in design")
    rev = asm.get("rev", "–")
    # The released revision is the latest one with released files in 03_build_package (<PN>..._rev_<X>_<YYMMDD>,
    # SOP-002 section 5). A revision that changed documents only has no build of its own, so the build record lags.
    rel = sorted((len(m[1]), m[1], m[2]) for p in ROOT.glob(f"03_build_package/{pn}[_-]*")
                 if (m := re.search(r"_rev_([A-Z]+)_(\d{6})(?=\.)", p.name)))
    rel_date = None
    if rel and (rev == "–" or rel[-1][:2] >= (len(str(rev)), str(rev))):
        rev, state, d = rel[-1][1], "released", rel[-1][2]
        rel_date = f"20{d[:2]}-{d[2:4]}-{d[4:]}"

    todo = []
    # A review that waits for a decision usually carries other open items with it (nonconformances to
    # disposition, findings to close). Those are not separate jobs: they are settled by that one decision,
    # so they are shown as waiting on the review, with what the review proposes.
    pending = [r for r in reviews if str(r.get("decision", "")).strip().lower().startswith("pending")]
    pend_text = {str(r.get("id") or Path(r["_dir"]).name): (ROOT / r["_dir"] / r["_rec"]).read_text(encoding="utf-8") for r in pending}

    def carried(item_id):
        """The pending review that names this item, or None."""
        return next((rid for rid, t in pend_text.items() if re.search(r"(?<![A-Za-z0-9-])" + re.escape(str(item_id)) + r"(?![A-Za-z0-9])", t)), None)

    for r in pending:
        where = f"<a href='{E(r['_copy'])}'>review copy (comment here)</a>" if r["_copy"] else a(r["_dir"] + "/" + r["_rec"], "record")
        todo.append(("Review", E(str(r.get("id") or Path(r["_dir"]).name)) + " waiting for a decision: " + where, "needs a decision"))
    for n in open_nc:
        rid = carried(n.get("id", ""))
        prop = re.search(r"^disposition:[^#\n]*#\s*proposed:\s*(.+)$", (ROOT / n["_path"]).read_text(encoding="utf-8"), re.M)
        todo.append(("Nonconformance", a(n["_path"], n.get("id", "")) + " " + E(n["_title"].split(":", 1)[-1].strip()) +
                     (E(f" (proposed: {prop.group(1).strip()})") if prop else ""),
                     f"waiting on {rid}" if rid else (str(n.get("status")) if str(n.get("status", "")).lower().startswith("later")
                                                      else "later: decided, closes at the next build" if str(n.get("status", "")).startswith("dispositioned")
                                                      else "needs a disposition")))
    for e in open_ecr:
        ro = reopened(e)
        todo.append(("Change request", a("00_planning/ecrs.csv", e["id"]) + " " + E(e["title"]) +
                     (E(f" ({e['involvement']})") if e.get("involvement") else "") +
                     E(" · reopened, not yet verified: " + ", ".join(ro) if ro else " · nothing is waiting to be verified again"), e.get("status", "")))
    for f in open_f:
        rid = carried(f["id"])
        todo.append(("Review finding", a("02_design/reviews/findings.csv", f["id"]) + " " + E(f["finding"][:140] + ("…" if len(f["finding"]) > 140 else "")),
                     f"waiting on {rid}" if rid else (f.get("status") or "open")))
    for b in builds:
        for serial, done, total, missing, path in b[2]:
            if missing:
                todo.append(("Build check", a(path, serial) + f" {total - done} of {total} checks open: " + E("; ".join(m.split(":")[0] for m in missing)), "open"))
    for r in open_risk:
        todo.append(("Risk", a("01_requirements/risks.csv", r["id"]) + " " + E(r["hazard_or_failure"]) +
                     (E(" (" + r["status"].split(":", 1)[1].strip() + ")") if ":" in r["status"] else ""), "needs a decision"))
    for d in devs:                                 # a deviation blocks until a named person approves or rejects it
        if is_open(str(d.get("status") or "open")):
            todo.append(("Deviation", a(d["_path"], str(d.get("id") or Path(d["_path"]).stem)) + " " + E(str(d.get("_title", "")).split(":", 1)[-1].strip()),
                         "needs a decision"))
    if open_rl:
        todo.append(("Document fixes", a("02_design/build_document/redlines.csv", f"{len(open_rl)} open redlines") +
                     " to fold into the build documents: " + E(", ".join(r["id"] for r in open_rl)), "after the build"))
    if not_rcvd:
        todo.append(("Purchasing", a("purchasing/purchases.csv", f"{len(not_rcvd)} purchase lines") + " not yet received", "waiting"))

    n_wait = sum(1 for _, _, st in todo if str(st).startswith("waiting on "))
    n_yours = sum(1 for _, _, st in todo if str(st).startswith("needs"))
    if pending:
        ids = ", ".join(pend_text)
        attention_note = (f"<p><strong>{n_yours} item{'s' if n_yours != 1 else ''} need{'' if n_yours != 1 else 's'} a decision from a person: {E(ids)}.</strong> "
                          f"{n_wait} of the items below are settled by that decision, as the review proposes (blue, \"waiting on\"). "
                          "They stay open in the records until the decision is recorded, because only a person can decide them.</p>")
    elif not todo:
        attention_note = "<p><strong>Nothing is open.</strong></p>"
    elif n_yours:
        attention_note = f"<p><strong>{n_yours} item{'s' if n_yours != 1 else ''} below need{'' if n_yours != 1 else 's'} a decision from a person (red).</strong></p>"
    elif open_ecr:
        attention_note = ("<p><strong>A change is in progress: " + E(", ".join(e["id"] for e in open_ecr)) + ".</strong> What it reopened is listed with it "
                          "and is verified again before the change is released. Nothing else was reopened.</p>")
    else:
        attention_note = ("<p><strong>Nothing here needs a decision and nothing blocks the release.</strong> These items were decided at the release review; "
                          "each stays in the records until the next build or revision closes it.</p>")
    # Design verification: one row per requirement, with how it was verified and what came of it.
    def short(t):
        """First sentence of a requirement, for a table."""
        t = str(t or "").strip()
        m = re.match(r"(.+?[.])(?= [A-Z(]|$)", t)
        return m.group(1) if m else t

    # Requirements carry `item: hardware` or `item: software`. Hardware is in scope of this product's release;
    # a software item is released by itself, so its requirements are listed apart and not counted.
    passed = lambda r: str(r.get("result", "")).lower().startswith("pass")
    accepted = lambda r: str(r.get("result", "")).lower().startswith("accepted")   # a failure a named person accepted: `accepted: NC-nnn`
    row = lambda r: (r.get("id", ""), short(r.get("statement")), str(r.get("verification", "")), str(r.get("verified_by", "")),
                     str(r.get("result") or "not verified"), str(r.get("result_note") or ""), str(r.get("evidence") or ""))
    item_of = lambda r: str(r.get("item") or "hardware")
    all_items = list(dict.fromkeys([str(x) for x in (plan.get("items") or [])] + [item_of(r) for r in reqs]))
    rel_items = [str(x) for x in (plan.get("releases") or [])] or [x for x in all_items if x != "software"] or all_items
    hw_reqs = [r for r in reqs if item_of(r) in rel_items]          # in scope of this release
    sw_reqs = [r for r in reqs if item_of(r) not in rel_items]      # belongs to an item released by itself
    n_ver, n_sw = sum(1 for r in hw_reqs if passed(r)), sum(1 for r in sw_reqs if passed(r))
    names = lambda rs: ", ".join(dict.fromkeys(item_of(r) for r in rs)).capitalize()
    hw_title = f"{names(hw_reqs) or 'Requirements'}: in scope of this release. {n_ver} of {len(hw_reqs)} verified."
    sw_title = f"{names(sw_reqs)}: not in scope of this release (a separate item). {n_sw} of {len(sw_reqs)} verified."
    ver_rows = [(hw_title, [row(r) for r in hw_reqs]), (sw_title, [row(r) for r in sw_reqs])]
    ver_note = hw_title + (" " + sw_title if sw_reqs else "")
    write_readme_table(ver_rows, ver_note)
    # Release conditions (SOP-007 section 6): what may not be open when a product is released. An item whose status
    # starts with "later:" was decided and is carried forward; everything else that is listed blocks the release.
    plain = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(h))).strip()
    blockers = [(k, plain(i), str(st)) for k, i, st in todo if k != "Purchasing" and not str(st).lower().startswith("later")
                and not (k == "Change request" and str(st).lower().startswith("in work"))]
    blockers += [("Requirement", f"{r.get('id', '')} {short(r.get('statement'))}", str(r.get("result") or "not verified")) for r in hw_reqs if not passed(r) and not accepted(r)]
    if not hw_reqs:
        blockers.append(("Requirement", "no requirement of a released item is recorded", "open"))
    if not any(b[2] for b in builds):
        blockers.append(("Build", "no unit has been built and checked", "open"))
    # One plain statement of where the project stands and what comes next.
    released = current is None and bool(gates)
    last = gates[-1] if gates else {}
    nxt = [str(x) for x in (plan.get("next") or [])]
    scope_txt = (names(hw_reqs).lower() + (f"; {names(sw_reqs).lower()} ({len(sw_reqs)} requirements) is a separate item and is not released" if sw_reqs else "")) if reqs else ""
    need = f"{n_yours} item{'s' if n_yours != 1 else ''} need{'' if n_yours != 1 else 's'} a decision from a person"
    changing = released and bool(open_ecr)       # a released design with a change request raised or in work
    if changing:
        kind, big = "work", f"Released: {pn} revision {rev}, on {rel_date or last.get('actual')}. Change in progress: {', '.join(e['id'] for e in open_ecr)}."
    elif released:
        kind, big = "", f"Released: {pn} revision {rev}, on {rel_date or last.get('actual')}."
    elif n_yours:
        kind, big = "decide", need + "."
    else:
        kind, big = "work", f"In progress: {gate(current)}."
    lines = []
    if not released:
        lines.append(f"{len(blockers)} item{'s' if len(blockers) != 1 else ''} must be closed before the release"
                     + (": " + "; ".join(dict.fromkeys(k.lower() for k, _, _ in blockers)) + "." if blockers else ". Nothing blocks it."))
    for e in (open_ecr if changing else []):
        ro = reopened(e)
        lines.append(f"{e['id']} {e['title']}: {e.get('status') or 'open'}" + (f", {e['involvement']}" if e.get("involvement") else "") + ". " +
                     (f"Reopened and not yet verified: {', '.join(ro)}." if ro else "Nothing is waiting to be verified again.") +
                     (f" Affects: {e['affects']}." if e.get("affects") else ""))
    if changing:
        lines.append(f"Revision {rev} stays released as it is. {len(blockers)} item{'s' if len(blockers) != 1 else ''} must be closed before the change is released"
                     + (": " + "; ".join(dict.fromkeys(k.lower() for k, _, _ in blockers)) + "." if blockers else ". Nothing blocks it."))
    n_carried = len(todo) - n_yours - (len(open_ecr) if changing else 0)     # a change in progress is not "carried forward"
    if released:
        lines.append(f"All five gates are passed. {n_ver} of {len(hw_reqs)} requirements in scope are verified"
                     + (f" (scope: {scope_txt})" if scope_txt else "") + f". {sum(len(b[2]) for b in builds)} unit(s) built, {checks_done} of {checks_all} build checks passed.")
        lines.append((need + " (red, below); it does not undo the release. " if n_yours else "Nothing needs a decision. ") +
                     (f"{n_carried} item{'s are' if n_carried != 1 else ' is'} carried forward (listed below): decided, and closed at the next build or revision."
                      if n_carried > 0 else "Nothing is carried forward."))
    banner = (f"<section class='status {kind}'><p class='big'>{E(big)}</p>" + "".join(f"<p>{E(x)}</p>" for x in lines) +
              ("<p><strong>Next:</strong></p><ul>" + "".join(f"<li>{E(x)}</li>" for x in nxt) + "</ul>" if nxt else
               "<p><strong>Next:</strong> nothing is planned (plan.yaml has no next step).</p>") + "</section>")
    tiles = [("Status", "Change in progress" if changing else "Released" if released else (gate(current, False) if current else "–"),
              (f"revision {rev} released · " + ", ".join(e["id"] for e in open_ecr)) if changing else f"revision {rev}" if released else " · ".join(GATES.get(current, ("",)))),
             ("Product", str(pn or "–"), "top assembly part number"),
             ("Revision", str(rev), str(state).replace("-", " ")),
             ("Build checks", f"{checks_done} / {checks_all}" if checks_all else "–", f"{len(builds)} build(s), {sum(len(b[2]) for b in builds)} unit(s)"),
             ("Needs a decision", str(n_yours), "from a person"),
             ("Carried forward" if released and not changing else "Open items", str(len(open_nc) + len(open_f) + len(open_ecr)),
              f"{len(open_nc)} nonconformances · {len(open_f)} findings · {len(open_ecr)} change requests"),
             ("Document fixes", str(len(open_rl)), "open redlines"),
             ("Risks open", f"{len(open_risk)} / {len(risks)}", "open / identified")]
    if any(r.get("result") for r in reqs):
        tiles.insert(4, ("Requirements verified", f"{n_ver} / {len(hw_reqs)}",
                         "in scope of this release" + (f" · {len(sw_reqs)} of another item are out of scope" if sw_reqs else "")))

    appr = []     # the auditor's view: what, decision, who and when, evidence
    for g in gates:
        if g.get("actual"):
            m = re.match(APPROVAL, g.get("approval") or "")
            appr.append((str(g["actual"]), E(gate(g["gate"])), "approved",
                         E(m.group(2)) if m else "", a(m.group(1), "minutes") if m else E(g.get("approval") or "")))
    for e in ecrs:
        if e.get("approval"):
            ev = f"<a href='{E(REMOTE)}/pull/{E(e['eco_pr'])}'>pull request {E(e['eco_pr'])}</a>" if e.get("eco_pr") and ONLINE else a("00_planning/ecrs.csv")
            appr.append((e.get("raised", ""), E(f"Change request {e['id']}: {e['title']}"), e.get("status", ""), E(e["approval"]), ev))
    for n in ncs:
        if n.get("decided_by"):
            appr.append((str(n.get("raised", "")), E(f"Nonconformance {n.get('id')}: disposition {n.get('disposition')}"), "decided", E(str(n["decided_by"])), a(n["_path"])))
    appr.sort(key=lambda r: r[0])

    # One row per document of the build package. The same document in two formats (a PDF to read, a CSV for an agent
    # to fill) is one row with both files. The assembly instructions come first, then the appendices A01, A02, ...
    by_doc = {}
    for p in sorted(ROOT.glob("03_build_package/**/*")):
        if p.is_file():
            by_doc.setdefault(p.stem, []).append(p)
    def doc_order(stem):
        m = re.search(r"[-_]A(\d\d)_", stem)
        return (1, int(m.group(1)), stem) if m else (0, 0, stem)
    docs = []
    for stem in sorted(by_doc, key=doc_order):
        kind = ("Purchasing BOM (whole unit)" if "A01_bom_flat" in stem else "Bill of materials" if "A01" in stem else "Make files (print and CAD)" if "A02" in stem else "Test procedure" if "A03" in stem
                else "Build traveller" if "A04" in stem else "Incoming inspection" if "A05" in stem else "Software" if "A06" in stem
                else "Assembly instructions" if "assembly_instructions" in stem else "Build document")
        r = re.search(r"_rev_([A-Z]+)", stem)
        files = sorted(by_doc[stem], key=lambda f: (f.suffix.lower() != ".pdf", f.suffix.lower()))     # the PDF first
        docs.append((E(kind), E(r.group(1) if r else "–"), E(stem),
                     " · ".join(a(f.relative_to(ROOT).as_posix(), f.suffix.lstrip(".").upper()) for f in files)))
    src = [(E(t), a(p)) for t, p in [("Requirements", "01_requirements/requirements.yaml"), ("Risk register", "01_requirements/risks.csv"),
           ("BOM sources (from the CAD)", "02_design/build_document"), ("Make files", "02_design/build_document/make_files"),
           ("Design notes and build-document sources", "02_design/build_document"), ("Test procedures and analyses", "02_design/test_procedures"),
           ("Software", "02_design/software"), ("Design as found (adopted design)", "02_design/as_found")] if (ROOT / p).exists()]
    recs = [(E(t), a(p)) for t, p in [("Development plan", "00_planning/plan.yaml"), ("Gate requirements", "00_planning/gates.yaml"),
            ("Roles: who may approve what", "roles.yaml"), ("Work log (session by session)", "worklog.md"), ("Change requests", "00_planning/ecrs.csv"),
            ("Review findings", "02_design/reviews/findings.csv"), ("Purchases", "purchasing/purchases.csv"), ("Nonconformances", "nonconformance"),
            ("Deviations", "deviations"), ("Time and cost scorecard", "00_planning/scorecard.csv"), ("Findings about the QMS itself", "qms/qms-findings.csv"),
            ("Project overview", "README.md")] if (ROOT / p).exists()]

    commit = f"<a href='{E(REMOTE)}/commit/{SHA}'>{SHA[:7]}</a>" if ONLINE else E(SHA[:7])
    fut = rows("02_design/future_improvements.csv") if (ROOT / "02_design/future_improvements.csv").exists() else []
    marked = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("02_design/build_document/redlines/*_redlined.pdf"))
    released = {re.sub(r"_rev_.*", "", Path(x).name): x for x in (p.relative_to(ROOT).as_posix() for p in ROOT.glob("03_build_package/**/*.pdf"))}
    user_docs = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.glob("04_user_documents/*") if p.is_file())
    nav = [("planning", "00 Planning"), ("requirements", "01 Requirements"), ("design", "02 Design"), ("package", "03 Build package"),
           ("user", "04 User documents"), ("builds", "Builds"), ("problems", "Nonconformances and deviations"), ("records", "All records")]
    body = [
        f"<header><div class='crumb'>Project lifecycle tracker</div><h1>{E(str(name))}</h1>"
        f"<p class='goal'>{E(str(plan.get('goal', '')))}</p>"
        f"<p class='meta'>Involvement: {E(str(plan.get('involvement', '-')))} · "
        f"minimalQMS revision {E(str(plan.get('qms_rev', '-')))} · generated {today} from commit {commit}</p>"
        "</header>",
        banner,
        "<div class='tiles'>" + "".join(f"<div class='tile'><div class='tl'>{E(t)}</div><div class='tv'>{E(v)}</div><div class='ts'>{E(s)}</div></div>"
                                        for t, v, s in tiles) + "</div>",
        section("gates", "Timeline: the five gates", f"<ol class='gates'>{''.join(steps)}</ol>",
                "Left to right in time. A project passes five gates in order; each is passed by a recorded approval from a named person. "
                "Each gate's name links to the section that holds its work.", open_=True),
        section("attention", "What needs attention" if (n_yours or not released or changing) else "Carried forward", attention_note + LEGEND + table(["Kind", "Item", "Status"], [(E(k), i, pill(s)) for k, i, s in todo]), open_=True),
        section("planning", "00 Planning: plan, approvals and changes",
                f"<p>{a('00_planning/plan.yaml', 'Development plan')} · {a('00_planning/gates.yaml', 'gate requirements')} · {a('roles.yaml', 'roles')}"
                + (f" · {a('00_planning/scorecard.csv', 'time scorecard')}" if (ROOT / "00_planning/scorecard.csv").exists() else "") + "</p>" +
                "<h3>Approvals</h3><p class='note'>Every approval is a person's own words, quoted in the linked record.</p>" +
                table(["Date", "What was approved", "Decision", "By whom, when (as recorded)", "Evidence"],
                      [(E(d), w, pill(s), who, ev) for d, w, s, who, ev in appr]) +
                "<h3>Change requests</h3>" + table(["ID", "Change", "Source", "Affects", "Level", "Raised", "Status"],
                                                   [(E(e["id"]), E(e["title"]), E(e.get("source") or ""), E(e.get("affects") or ""), E(e.get("involvement") or ""),
                                                     E(e["raised"]), pill(e["status"])) for e in ecrs]),
                "Folder 00_planning/."),
        section("requirements", "01 Requirements and design verification",
                "<p>Each requirement is verified by a test, an inspection, an analysis or a review. Each names its item; "
                "the plan says which items this project releases, and an item outside that is released by itself.</p>" +
                "".join(f"<h3>{E(title)}</h3>" + table(["ID", "Requirement", "Method", "Verified by", "Result", "Note", "Evidence"],
                      [(E(i), E(st), E(me), E(by), pill(res if res.lower().startswith("pass") or n == 0 else "out of scope"), E(note), a(ev, "record") if ev else "–")
                       for i, st, me, by, res, note, ev in rows_]) for n, (title, rows_) in enumerate(ver_rows) if rows_) +
                f"<h3>Risks: {len(risks)} identified, {len(open_risk)} open</h3>" + table(["ID", "What could go wrong", "Control", "Status", "How it ended"],
                    [(E(r["id"]), E(r["hazard_or_failure"]), E(r["controls"]), pill(r["status"]), E(r["status"].split(":", 1)[1].strip() if ":" in r["status"] else ""))
                     for r in risks]),
                "Folder 01_requirements/. The verification table is read from requirements.yaml; the same table is in the README."),
        section("design", "02 Design: reviews, sources, redlines",
                "<h3>Design reviews</h3>" +
                table(["Review", "For", "Date", "Decision", "Minutes", "Review package", "Review copy (comment here)"],
                [(E(str(r.get("id") or Path(r["_dir"]).name)), E(gate(gate_of[r["_dir"]]) if r["_dir"] in gate_of else str(r.get("gate") or "–")), E(str(r.get("date") or "")),
                  pill(r.get("decision", "")), a(r["_dir"] + "/" + r["_rec"], "minutes"),
                  a(r["_dir"] + "/" + ("package.md" if r["_rec"] == "minutes.md" else r["_rec"]), "package"),
                  f"<a href='{E(r['_copy'])}'>open</a>" if r["_copy"] else "–") for r in reviews]) +
                "<h3>Design sources</h3>" + table(["What", "Where"], src) +
                (f"<p class='note'>CAD the current build was made from: {E(str((builds[-1][0].get('built_from') or {}).get('cad', '-')))}</p>" if builds else "") +
                "<h3 id='redlines'>Redlines</h3>" +
                (f"<p>{len(redlines)} corrections were found while building, {len(redlines) - len(open_rl)} are in the released documents. "
                 "Each marked-up document is the version the build started from, with the corrections in red; beside it is the released version.</p>" +
                 table(["Marked-up document (before)", "Released document (after)"],
                       [(a(m, Path(m).name), a(released[k], Path(released[k]).name) if (k := re.sub(r"_rev_.*", "", Path(m).name)) in released else "–") for m in marked]) +
                 f"<p class='note'>Source list of the corrections: {a('02_design/build_document/redlines.csv', 'redlines.csv')}.</p>"
                 if marked else f"<p>{len(redlines)} corrections: {a('02_design/build_document/redlines.csv', 'redlines.csv')}. No marked-up documents yet.</p>") +
                ("<h3>Lessons learned and future improvements</h3>" +
                 table(["ID", "Observation", "Suggested change", "Status"], [(E(f["id"]), E(f["observation"]), E(f["suggestion"]), pill(f.get("status") or "open")) for f in fut])
                 if fut else ""),
                "Folder 02_design/."),
        section("package", "03 Build package (what a builder follows)", table(["Document", "Revision", "File", "Open as"], docs), "Folder 03_build_package/."),
    ]
    if user_docs:
        body.append(section("user", "04 User documents", table(["Document"], [(a(u, Path(u).name),) for u in user_docs]), "Folder 04_user_documents/."))
    first = True
    for d, folder, units, photos in builds:
        inner = table(["Unit (serial number)", "Revision", "Checks passed", "Still open", "Traveller"],
                      [(E(s), E(str((d.get("assembly") or {}).get("rev", "–"))), f"<div class='bar'><i style='width:{100 * dn // max(tt, 1)}%'></i></div>{dn} of {tt}",
                        E("; ".join(m.split(":")[0] for m in ms)) or pill("complete"), a(p, "traveller")) for s, dn, tt, ms, p in units])
        inner += (f"<p class='note'>Builder: {E(str(d.get('builder', '-')))} · started {E(str(d.get('started', '-')))} · "
                  f"{a(folder + '/build.yaml', 'build record')} · "
                  + (f"{a(folder + '/test_results.csv', 'test results')} · " if (ROOT / folder / "test_results.csv").exists() else "")
                  + (f"{a(folder + '/release.yaml', 'release record')} · " if (ROOT / folder / "release.yaml").exists() else "")
                  + f"{a(folder, 'all build files')}</p>")
        inner += "<div class='thumbs'>" + "".join(f"<a href='{E(p)}'><img loading='lazy' src='{E(p)}' alt='{E(Path(p).name)}'></a>" for p in photos) + "</div>"
        body.append(section("builds" if first else "build-" + str(d.get("build", "")), f"Build {d.get('build', '')}", inner, "Folder builds/."))
        first = False
    body += [
        section("problems", "Nonconformances and deviations",
                "<h3>Nonconformances (something did not follow the rules or the design)</h3>" + table(["ID", "What", "Raised", "Status", "Disposition"],
                                                   [(a(n["_path"], str(n.get("id"))), E(n["_title"].split(":", 1)[-1].strip()), E(str(n.get("raised", ""))),
                                                     pill(n.get("status")), pill(n.get("disposition") or "not decided")) for n in ncs]) +
                ("<h3>Deviations</h3>" + table(["Record", "What", "Status"], [(a(x["_path"]), E(x["_title"]), pill(str(x.get("status") or ""))) for x in devs]) if devs else ""),
                "Folders nonconformance/ and deviations/."),
        section("key", "Key to the numbers", key_section(str(copier.get("project_code") or str(pn)[:3] or "PRX")), "The formats are defined once, in minimalQMS docs/INTERFACES.md."),
        section("records", "All records", table(["Record", "File"], recs) +
                "<p class='note'>Browse everything: " + " · ".join(a(d, d + "/") for d in DIRS if "/" not in d) + "</p>",
                "Everything on this page is read from these files. Their full history, with who changed what and when, is in the repository."),
    ]
    (ROOT / "lifecycle.html").write_text(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{E(str(name))}: lifecycle</title><style>{CSS}</style></head><body><div class='page'>"
        "<nav class='toc' aria-label='Contents'><div class='toct'>Contents</div><a href='#top'>Status</a>"
        + "".join(f"<a href='#{i}'>{E(t.split(':')[0])}</a>" for i, t in TOC) +
        "<div class='tocb'><button type='button' onclick='fold(true)'>Open all</button><button type='button' onclick='fold(false)'>Close all</button></div></nav>"
        f"<main id='top'>{autolink(''.join(body))}"
        f"<footer>Generated by tools/lifecycle.py from the project records. Not a record itself.</footer></main></div><script>{FOLD_JS}{NEWTAB_JS}</script></body></html>",
        encoding="utf-8")
    print(f"wrote lifecycle.html and {npages} pages in {OUT}/: stage {current}, {len(todo)} items needing attention, {checks_done}/{checks_all} build checks")
    if "--release-check" in sys.argv:
        # The check before the G3 and G4 approvals: exit 1 and list what is still open (SOP-007 section 6).
        for k, i, st in blockers:
            print(f"BLOCKS RELEASE  {k}: {i[:120]}  [{st}]".encode("ascii", "replace").decode())
        print(f"release check: {len(blockers)} item(s) block the release" if blockers else "release check: nothing blocks the release")
        sys.exit(1 if blockers else 0)


NEWTAB_JS = """
for(const a of document.querySelectorAll('a[href]')){const h=a.getAttribute('href');
 if(!h.startsWith('#')&&!a.closest('.crumb')&&!a.closest('.toc')){a.target='_blank';a.rel='noopener'}}
"""

FOLD_JS = """
function fold(o){for(const d of document.querySelectorAll('section>details'))d.open=o}
function show(){const t=document.getElementById(location.hash.slice(1));if(!t)return;
 for(let e=t;e;e=e.parentElement)if(e.tagName==='DETAILS')e.open=true;
 const d=t.querySelector(':scope>details');if(d)d.open=true;t.scrollIntoView()}
addEventListener('hashchange',show);addEventListener('DOMContentLoaded',show);
for(const a of document.querySelectorAll('a[href^="#"]'))a.addEventListener('click',()=>setTimeout(show,0));
addEventListener('beforeprint',()=>fold(true));
"""

JS = """
function flt(q){q=q.toLowerCase();for(const r of document.querySelectorAll('table.data tbody tr'))r.style.display=r.textContent.toLowerCase().includes(q)?'':'none'}
"""

CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#16202b;--mut:#5b6876;--line:#dfe4ea;--acc:#1f6feb;--ok:#1a7f4b;--okbg:#e3f4ea;--warn:#9a5b00;--warnbg:#fdf0d5;--todo:#aab3bd;--red:#b3261e;--redbg:#fbe4e2;--bluebg:#e1ecfd}
@media (prefers-color-scheme:dark){:root{--bg:#0f141a;--card:#182029;--ink:#e6ebf0;--mut:#9aa7b4;--line:#2a343f;--acc:#6ea8ff;--ok:#5fd39a;--okbg:#143524;--warn:#f0b95a;--warnbg:#3a2c10;--todo:#56616d;--red:#ff8a80;--redbg:#40191a;--bluebg:#16294a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1100px;margin:0 auto;padding:24px 16px 48px;min-width:0}a{color:var(--acc)}
.page{display:grid;grid-template-columns:200px minmax(0,1100px);justify-content:center;gap:8px}.page>main{margin:0;width:100%}
.toc{position:sticky;top:0;align-self:start;max-height:100vh;overflow:auto;padding:28px 0 16px 16px;font-size:13px}
.toct{font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px}
.toc a{display:block;padding:4px 8px;border-left:2px solid var(--line);color:var(--ink);text-decoration:none}.toc a:hover{border-left-color:var(--acc);color:var(--acc)}
.tocb{margin-top:10px;display:flex;gap:6px}.tocb button{font:inherit;font-size:12px;padding:3px 8px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);cursor:pointer}
@media(max-width:1000px){.page{display:block}.toc{position:static;max-height:none;padding:12px 16px 0;display:flex;flex-wrap:wrap;gap:4px 6px;align-items:center}
 .toct{width:100%;margin:0}.toc a{border:1px solid var(--line);border-radius:999px;padding:2px 10px}.tocb{margin:0}.page>main{margin:0 auto}}
section>details{margin:0}section>details>summary{list-style:none;display:flex;align-items:center;gap:8px}section>details>summary::-webkit-details-marker{display:none}
section>details>summary::before{content:'▸';color:var(--mut);font-size:14px;width:14px}section>details[open]>summary::before{content:'▾'}
section>details>summary h2{margin:0}section>details[open]>summary{margin-bottom:8px}
.crumb{color:var(--mut);font-size:12px;text-transform:uppercase;letter-spacing:.08em}h1{margin:2px 0 6px;font-size:28px}h1.rec{font-size:22px}
.goal{margin:0 0 6px;max-width:75ch}.meta,.note,.who,footer{color:var(--mut);font-size:13px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin:18px 0}
.tile,section{background:var(--card);border:1px solid var(--line);border-radius:10px}.tile{padding:12px 14px}
.tl{font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}.tv{font-size:21px;font-weight:650;margin:2px 0}.ts{font-size:12px;color:var(--mut)}
section{padding:16px 18px;margin:14px 0}h2{font-size:18px;margin:0 0 8px}h3{font-size:14px;margin:16px 0 6px;color:var(--mut)}
.gates{list-style:none;display:grid;grid-auto-flow:column;grid-auto-columns:1fr;padding:0;margin:14px 0 0}
.gates li{position:relative;padding:40px 8px 0;text-align:center}
.gates li::before{content:'';position:absolute;top:13px;left:-50%;width:100%;height:4px;background:var(--todo)}
.gates li:first-child::before{display:none}.gates li.done::before,.gates li.now::before{background:var(--ok)}
.gnode{position:absolute;top:0;left:50%;transform:translateX(-50%);width:30px;height:30px;border-radius:50%;background:var(--card);border:3px solid var(--todo);
  display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px;color:#fff;z-index:1}
.gates li.done .gnode{background:var(--ok);border-color:var(--ok)}.gates li.now .gnode{border-color:var(--acc);color:var(--acc)}
.gsub{font-size:12px;color:var(--mut);margin-bottom:6px}
.status{border-left:6px solid var(--ok);padding:14px 18px}.status.work{border-left-color:var(--acc)}.status.decide{border-left-color:var(--red)}
.status .big{font-size:20px;font-weight:650;margin:0 0 4px}.status ul{margin:4px 0 0;padding-left:20px}.status p{margin:4px 0}
@media(max-width:720px){.gates{grid-auto-flow:row}.gates li{text-align:left;padding:0 0 16px 44px}.gates li::before{top:-50%;left:13px;width:4px;height:100%}.gnode{left:0;transform:none}}
.gnum{display:block;width:auto;float:none;position:static;font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}.gname{font-weight:650;font-size:16px}.gplain{font-size:13px;color:var(--mut)}
.gstat{font-size:14px;margin:6px 0 0;font-weight:650}.gev{font-size:13px}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th{text-align:left;font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}
th,td{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child>td,tr:last-child>th{border-bottom:0}
.pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;white-space:nowrap}
.pill.done{background:var(--okbg);color:var(--ok)}.pill.open{background:var(--warnbg);color:var(--warn)}
.pill.decide{background:var(--redbg);color:var(--red)}.pill.later{background:var(--bluebg);color:var(--acc)}.pill.dropped{background:var(--line);color:var(--mut)}
.legend{margin:0 0 8px;font-size:12px}
.bar{height:6px;background:var(--line);border-radius:3px;margin-bottom:3px;min-width:90px}.bar i{display:block;height:6px;background:var(--ok);border-radius:3px}
details{margin:8px 0}summary{cursor:pointer;font-weight:600}.none{color:var(--mut);margin:4px 0}footer{margin-top:20px}
.thumbs{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.thumbs a{display:block;font-size:11px;color:var(--mut);text-decoration:none;max-width:150px}
.thumbs img{display:block;width:150px;height:110px;object-fit:cover;border-radius:6px;border:1px solid var(--line)}
.doc h1{font-size:20px}.doc h2{margin-top:20px}.doc p,.doc li{max-width:85ch}.doc li.sub{margin-left:22px}
.doc code,.meta code{background:color-mix(in srgb,var(--line) 60%,transparent);padding:0 4px;border-radius:4px;font-size:13px}
pre{background:color-mix(in srgb,var(--line) 45%,transparent);padding:10px 12px;border-radius:8px;overflow-x:auto;font-size:12.5px;line-height:1.45;white-space:pre-wrap}
blockquote{margin:8px 0;padding:4px 12px;border-left:3px solid var(--line);color:var(--mut)}
table.kv{width:auto;min-width:50%}table.kv>tbody>tr>th{white-space:nowrap;text-transform:none;font-size:13px;letter-spacing:0;padding-right:18px}
table.kv table.kv{min-width:0}.summary{border:1px solid var(--line);border-radius:8px;padding:6px 10px;margin-bottom:14px;background:color-mix(in srgb,var(--line) 25%,transparent)}
table.data td{min-width:90px;max-width:520px;overflow-wrap:anywhere}
.filter{width:100%;max-width:360px;padding:7px 10px;margin-bottom:10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);font:inherit}
@media print{body{background:#fff}section,.tile{break-inside:avoid}details{display:block}.filter,.toc{display:none}.page{display:block}}
"""

if __name__ == "__main__":
    main()
