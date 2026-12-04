"""Check every demo folder before a push: README with the required sections, a recording, and a mod.

Run: python3 tools/check_demos.py  (exit 1 if any demo folder is incomplete)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ["## What you will see", "## What to look at", "## Plain Claude Code vs with this mod", "## Behind the scenes", "## How it works", "## Try it", "## Recorded on", "## Interfaces used"]
ORDER = ["## What you will see", "## What to look at", "## Plain Claude Code vs with this mod", "## Behind the scenes", "## How it works", "## Try it", "## Limits", "## Detection", "## Defence", "## Recorded on", "## Interfaces used"]  # Limits, Detection and Defence are optional


def table_row(folder):
    """(title, subtitle) of this demo in the top README table, or None."""
    top = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    m = re.search(r"\*\*\[(.+?)\]\(%s/\)\*\*<br>(.+?) \|" % re.escape(folder), top)
    return m.groups() if m else None


def title_and_nav(folder, text):
    """Title must read '# NN Title: "Subtitle"' with the table's words; nav line under the title and at the end."""
    miss, row = [], table_row(folder)
    first = text.split("\n", 1)[0]
    if row and first != '# %s %s: "%s"' % (folder[:2], row[0], row[1]):
        miss.append("title line does not match the demos table")
    lines = [l for l in text.split("\n") if l.strip()]
    navs = [i for i, l in enumerate(lines) if l.startswith("[All demos](") or l.startswith("[\u2190 ")]
    if len(navs) != 2 or navs[0] != 1 or navs[1] != len(lines) - 1 or lines[1] != lines[-1]:
        miss.append("nav line must sit under the title and at the very end")
    return miss


def check(folder):
    """List what is missing in one demo folder."""
    p = os.path.join(ROOT, folder)
    miss = [f for f in ("README.md", "recording.svg", "mod/.claude-plugin/plugin.json") if not os.path.exists(os.path.join(p, f))]
    if "README.md" not in miss:
        text = open(os.path.join(p, "README.md"), encoding="utf-8").read()
        miss += ["README section '%s'" % h for h in NEED if h not in text]
        heads = [l for l in text.split("\n") if l.startswith("## ")]
        known = [h for h in heads if h in ORDER]
        if known != sorted(known, key=ORDER.index):
            miss.append("README sections out of order (want: %s)" % ", ".join(h[3:] for h in ORDER))
        if len(set(heads)) != len(heads) or len(known) != len(heads):
            miss.append("README has a repeated or unknown section")
        miss += title_and_nav(folder, text)
        if "<summary>Step by step</summary>" not in text:
            miss.append("README step list is not inside <details>")
        if "recording.svg" not in text:
            miss.append("README does not show recording.svg")
    return miss


def main():
    folders = sorted(d for d in os.listdir(ROOT) if re.match(r"^\d\d-", d) and d != "00-recording-check")
    bad = 0
    for d in folders:
        miss = check(d)
        if miss:
            bad += 1
            print("%s: missing %s" % (d, "; ".join(miss)))
    print("check_demos: %d folders, %d incomplete" % (len(folders), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
