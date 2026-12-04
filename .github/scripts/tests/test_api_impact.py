#!/usr/bin/env python3
"""Offline test of .github/scripts/api_impact.py: two catalogs and two tiny demo folders. Run: python3 <this file>"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "api_impact.py")

OLD = {"items": {
    "nouns": {"$.fs": "", "$.fs.read": "read(path: string): string", "$.fs.read(path)": "string",
              "$.fs.list": "list(): string[]", "$.gone": "", "$.gone.x": "x(): void"},
    "events": {"on(tool.call)": "A", "on(tool.call).e": "A", "on(tool.call).e.tool": "string"},
    "classic": {"on(classic.Stop)": "S"},
    "render_sites": {"ui.render(Pane)": "", "ui.render(Pane).props.title": "string"},
    "elements": {"terminal.Box": "", "<Box>.width": "number"}}}
NEW = json.loads(json.dumps(OLD))
NEW["items"]["nouns"]["$.fs.read"] = "read(path: string, enc: string): string"   # signature changed
del NEW["items"]["nouns"]["$.gone"], NEW["items"]["nouns"]["$.gone.x"]            # removed
del NEW["items"]["events"]["on(tool.call).e.tool"]                                # sub-entry removed
del NEW["items"]["classic"]["on(classic.Stop)"]                                   # removed

README = "# demo\n\n## Interfaces used\n\n%s\n\n[All demos](../README.md#demos)\n"


def demo(root, name, lines, code=""):
    os.makedirs(os.path.join(root, name, "mod", "hooks"))
    with open(os.path.join(root, name, "README.md"), "w") as f:
        f.write(README % "\n".join("- [`%s`](../docs/R.md#x) · [`f` line 1](f#L1)" % n for n in lines))
    with open(os.path.join(root, name, "mod", "hooks", "register.tsx"), "w") as f:
        f.write(code)


def run(root, old, new):
    paths = []
    for tag, d in (("old", old), ("new", new)):
        p = os.path.join(root, tag + ".json")
        with open(p, "w") as f:
            json.dump(d, f)
        paths.append(p)
    return subprocess.run([sys.executable, "-I", SCRIPT, "--old", paths[0], "--new", paths[1], "--demos", root,
                           "--base-url", "https://x/tree/HEAD"], capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory() as root:
        demo(root, "01-one", ["tool.call", "$.fs.read", "$.gone.x", "Pane"])
        demo(root, "02-two", ["$.fs.list", "classic.Stop", "Box"], code='const a = $.fs.read("p"); on("tool.call", h)')
        r = run(root, OLD, NEW)
        out = r.stdout
        print(out)
        assert r.returncode == 1, "a missing interface must fail the run"
        assert "`$.gone.x` -> gone from the newest catalog -> [01-one]" in out
        assert "`classic.Stop` -> gone from the newest catalog -> [02-two]" in out
        line = [l for l in out.splitlines() if l.startswith("- `$.fs.read`")][0]
        assert "signatures changed" in line and "[01-one]" in line and "[02-two]" in line, line
        line = [l for l in out.splitlines() if l.startswith("- `tool.call`")][0]
        assert "1 entries removed" in line and "on(tool.call).e.tool" in line and "01-one" in line and "02-two" in line
        for quiet in ("`Pane`", "`Box`", "`$.fs.list`"):
            assert "- " + quiet not in out, quiet
        r = run(root, OLD, OLD)
        assert r.returncode == 0 and "No demo uses" in r.stdout, r.stdout
        new2 = json.loads(json.dumps(OLD))
        new2["items"]["render_sites"]["ui.render(Other)"] = ""
        assert run(root, OLD, new2).returncode == 0
    print("PASS")


if __name__ == "__main__":
    main()
