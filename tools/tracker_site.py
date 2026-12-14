"""Build the published tracker site: python tools/tracker_site.py [--out _site] [--days 30]

The tracker is most useful while work is in progress, so the site is not only main. It holds one tracker per
branch: main (the released state) and every branch that is not merged into main and changed in the last
--days days (gate work, change requests). The site's front page shows the branch that changed last, so the
link in the README always opens the work in progress; a bar on every page names the branch shown and links
to the others.

Each branch is built with its own tools/lifecycle.py, from its own records, in a temporary git worktree.
Run by .github/workflows/lifecycle.yml on every push to any branch; it needs the full history (fetch-depth 0).
Locally it builds from the origin/* branches as last fetched.
"""
import argparse
import datetime as dt
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The repository is the one the command is run in (the repo root, as the workflow runs it).
ROOT = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())


def git(*a, cwd=ROOT):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def slug(branch):
    return re.sub(r"[^A-Za-z0-9._-]+", "--", branch)


def branches(days):
    """[(branch, date, sha)] for main and each active branch, the most recently changed first after main."""
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    rows = git("for-each-ref", "refs/remotes/origin", "--format=%(refname:lstrip=3)\t%(committerdate:iso-strict)\t%(objectname)")
    merged = set(git("branch", "-r", "--merged", "origin/main", "--format=%(refname:lstrip=3)").splitlines())
    main, work = None, []
    for line in rows.splitlines():
        name, date, sha = line.split("\t")
        when = dt.datetime.fromisoformat(date).astimezone(dt.timezone.utc)
        if name == "main":
            main = (name, when, sha)
        elif name != "HEAD" and name not in merged and when >= cutoff:
            work.append((name, when, sha))
    work.sort(key=lambda r: r[1], reverse=True)
    return ([main] if main else []) + work


def bar(current, built, depth):
    """The branch bar put at the top of every page of one branch's tracker."""
    up = "../" * depth
    name, when, sha = current
    state = "released state" if name == "main" else "work in progress, not yet merged"
    others = " · ".join(
        f"<a href='{up}{slug(b)}/lifecycle.html' style='color:#fff'>{html.escape(b)}</a>"
        + (" (released)" if b == "main" else f" ({w:%Y-%m-%d})")
        for b, w, _ in built if b != name)
    return (f"<div style='background:#1f3b57;color:#fff;font:14px/1.5 system-ui,sans-serif;padding:8px 16px'>"
            f"<b>Branch {html.escape(name)}</b>: {state}; last change {when:%Y-%m-%d %H:%M} UTC, commit {sha[:7]}."
            + (f" Other branches: {others}" if others else "") + "</div>")


def build(branch, out):
    name, _, sha = branch
    dest = out / slug(name)
    tmp = Path(tempfile.mkdtemp(prefix="tracker-"))
    wt = tmp / "wt"
    git("worktree", "add", "--detach", str(wt), sha)
    try:
        if not (wt / "tools" / "lifecycle.py").exists():
            print(f"skip {name}: no tools/lifecycle.py")
            return False
        env = dict(os.environ, GITHUB_REF_NAME=name)
        r = subprocess.run([sys.executable, "tools/lifecycle.py"], cwd=wt, env=env, capture_output=True, text=True)
        if r.returncode:
            print(f"skip {name}: lifecycle.py failed\n{r.stdout}{r.stderr}")
            return False
        print(f"{name}: {r.stdout.strip()}")
        for f in git("ls-files", cwd=wt).splitlines():
            if f.startswith(".github/"):
                continue
            (dest / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(wt / f, dest / f)
        shutil.copy2(wt / "lifecycle.html", dest / "lifecycle.html")
        shutil.copytree(wt / "lifecycle", dest / "lifecycle", dirs_exist_ok=True)
        return True
    finally:
        git("worktree", "remove", "--force", str(wt))
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="_site")
    ap.add_argument("--days", type=int, default=30)
    args = ap.parse_args()
    out = Path(args.out).resolve()
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    built = [b for b in branches(args.days) if build(b, out)]
    if not built:
        sys.exit("no branch could be built")
    for b in built:
        dest = out / slug(b[0])
        for page in [dest / "lifecycle.html", *(dest / "lifecycle").glob("*.html")]:
            depth = len(page.relative_to(out).parts) - 1
            text = page.read_text(encoding="utf-8")
            text = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + bar(b, built, depth), text, count=1)
            page.write_text(text, encoding="utf-8", newline="\n")
    # The front page is the branch that changed last; main only when no other branch is active.
    front = max(built, key=lambda b: b[1])
    target = slug(front[0])
    redirect = ("<!doctype html><meta charset='utf-8'><title>Project lifecycle tracker</title>"
                "<script>location.replace('{to}' + location.hash)</script>"
                "<a href='{to}'>Project lifecycle tracker</a>")
    (out / "index.html").write_text(redirect.format(to=f"{target}/lifecycle.html"), encoding="utf-8")
    # Old links (.../lifecycle.html#planning, .../lifecycle/<page>.html) open the same place on the front branch.
    (out / "lifecycle.html").write_text(redirect.format(to=f"{target}/lifecycle.html"), encoding="utf-8")
    (out / "404.html").write_text(
        "<!doctype html><meta charset='utf-8'><title>Not found</title><script>"
        "var p=location.pathname,i=p.indexOf('/lifecycle/');"
        f"if(i>=0)location.replace(p.slice(0,i)+'/{target}'+p.slice(i)+location.hash);"
        "else location.replace('/'+p.split('/')[1]+'/')"
        "</script>", encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"front page: {front[0]}; branches: {', '.join(b[0] for b in built)}")


if __name__ == "__main__":
    main()
