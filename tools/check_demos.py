"""Check every demo folder before a push: README with the required sections, a recording, and a mod.

Run: python3 tools/check_demos.py  (exit 1 if any demo folder is incomplete)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ["## What you will see", "## What to look at", "## Plain Claude Code vs with this mod", "## How it works", "## Try it"]


def check(folder):
    """List what is missing in one demo folder."""
    p = os.path.join(ROOT, folder)
    miss = [f for f in ("README.md", "recording.svg", "mod/.claude-plugin/plugin.json") if not os.path.exists(os.path.join(p, f))]
    if "README.md" not in miss:
        text = open(os.path.join(p, "README.md"), encoding="utf-8").read()
        miss += ["README section '%s'" % h for h in NEED if h not in text]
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
