#!/usr/bin/env python3
"""Which demos does a Claude Code mod API change hit? No network, no secrets.

Usage: api_impact.py --old OLD.json --new NEW.json [--demos DIR] [--base-url URL] [--out FILE]

OLD and NEW are api-snapshot.json files (tools/extract_api.py). Each demo folder (DIR/NN-name) lists the
interfaces it uses in the "Interfaces used" section of its README.md; the code under mod/hooks is scanned too
for the names that changed. Writes a Markdown section (interface -> change -> affected demos) to FILE.

Exit code: 0 all fine, 1 an interface named in a demo is missing from NEW, 2 bad input.
Whether the API changed at all is decided by tools/extract_api.py --check, not here.
"""
import argparse
import glob
import json
import os
import re
import sys

SECTION = "## Interfaces used"
ITEM = re.compile(r"^- \[`([^`]+)`\]")


def matches(name, key):
    """Does snapshot key belong to the interface name as a demo writes it?"""
    if name.startswith("classic."):
        base = "on(%s)" % name
        return key == base or key.startswith(base + ".")
    if name.startswith("$."):
        return key == name or key.startswith(name + ".") or key.startswith(name + "(")
    if "." in name:  # an event such as tool.call
        base = "on(%s)" % name
        return key == base or key.startswith(base + ".")
    # a screen spot or a building block
    return (key == "ui.render(%s)" % name or key.startswith("ui.render(%s)." % name)
            or key == "<%s>" % name or key.startswith("<%s>." % name)
            or key.endswith("." + name) and key.count(".") == 1 and not key.startswith(("$", "on(")))


def interface_of(key):
    """Interface names a snapshot key can stand for (for the code scan)."""
    m = re.match(r"^on\((?:classic\.)?([\w.]+)\)", key)
    if m:
        return [("classic." if key.startswith("on(classic.") else "") + m.group(1)]
    m = re.match(r"^\$\.(\w+)(?:\.(\w+))?", key)
    if m:
        return ["$." + m.group(1)] + (["$.%s.%s" % m.groups()] if m.group(2) else [])
    m = re.match(r"^(?:ui\.render\(([\w]+)\)|<(\w+)>)", key)
    if m:
        return [m.group(1) or m.group(2)]
    return []


def flat(snap):
    out = {}
    for g, items in snap.get("items", {}).items():
        for k, v in items.items():
            out[k] = v
    return out


def readme_uses(folder):
    try:
        text = open(os.path.join(folder, "README.md"), encoding="utf-8").read()
    except OSError:
        return []
    i = text.find("\n" + SECTION + "\n")
    if i < 0:
        return []
    names, seen = [], False
    for line in text[i + len(SECTION) + 2:].split("\n"):
        m = ITEM.match(line)
        if m:
            names.append(m.group(1))
            seen = True
        elif seen and line.strip():
            break
        elif line.startswith("#"):
            break
    return names


def literals(name):
    if name.startswith("$."):
        return [name] if name.count(".") > 1 else []  # a noun alone ($.fs) is a prefix of its methods: not scanned
    bare = name[len("classic."):] if name.startswith("classic.") else name
    return ['"%s"' % bare, "'%s'" % bare, "<%s" % bare] if "." not in bare else ['"%s"' % bare, "'%s'" % bare]


def code_uses(folder, candidates):
    srcs = glob.glob(os.path.join(folder, "mod", "hooks", "*.ts*"))
    text = "\n".join(open(s, encoding="utf-8", errors="replace").read() for s in srcs)
    return {c for c in candidates if any(l in text for l in literals(c))}


def demos(root):
    return sorted(d for d in glob.glob(os.path.join(root, "[0-9][0-9]-*")) if os.path.isdir(d))


def analyse(old, new, root):
    """Returns (missing, impact). missing: {interface: [demo]}; impact: [(interface, change, [demo])]."""
    o, n = flat(old), flat(new)
    removed = [k for k in o if k not in n]
    changed = [k for k in o if k in n and o[k] != n[k]]
    cands = set()
    for k in removed + changed:
        cands.update(interface_of(k))
    use = {}
    for d in demos(root):
        folder = os.path.basename(d)
        names = set(readme_uses(d))
        use[folder] = (names, names | code_uses(d, cands))
    missing = {}
    for folder, (listed, _) in use.items():
        for name in sorted(listed):
            if not any(matches(name, k) for k in n):
                missing.setdefault(name, []).append(folder)
    impact = {}
    for folder, (_, allnames) in use.items():
        for name in allnames:
            rm = [k for k in removed if matches(name, k)]
            ch = [k for k in changed if matches(name, k)]
            if not rm and not ch:
                continue
            gone = name in missing
            if gone:
                continue  # reported as missing
            impact.setdefault(name, {"rm": rm, "ch": ch, "demos": []})["demos"].append(folder)
    rows = []
    for name, v in sorted(impact.items()):
        bits = []
        if v["rm"]:
            bits.append("%d entries removed (e.g. `%s`)" % (len(v["rm"]), v["rm"][0]))
        if v["ch"]:
            k = v["ch"][0]
            bits.append("%d signatures changed (e.g. `%s`: `%s` -> `%s`)" % (len(v["ch"]), k, trunc(o[k]), trunc(n[k])))
        rows.append((name, "; ".join(bits), sorted(v["demos"])))
    return missing, rows


def trunc(s, k=80):
    s = s.replace("`", "'").replace("|", "\\|")
    return s if len(s) <= k else s[:k - 3] + "..."


def link(folder, base):
    return "[%s](%s/%s#interfaces-used)" % (folder, base.rstrip("/"), folder) if base else "%s" % folder


def render(missing, rows, base):
    L = []
    if missing:
        L += ["### Interfaces named in a demo that no longer exist (%d)" % len(missing), ""]
        L += ["- `%s` -> gone from the newest catalog -> %s" % (n, ", ".join(link(d, base) for d in ds))
              for n, ds in sorted(missing.items())]
        L.append("")
    if rows:
        L += ["### Demos affected by changed interfaces (%d interfaces)" % len(rows), ""]
        L += ["- `%s` -> %s -> %s" % (n, c, ", ".join(link(d, base) for d in ds)) for n, c, ds in rows]
        L.append("")
    if not missing and not rows:
        L += ["No demo uses an interface that was removed or changed.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--demos", default=".")
    ap.add_argument("--base-url", default="")
    ap.add_argument("--out")
    a = ap.parse_args()
    try:
        old, new = (json.load(open(p, encoding="utf-8")) for p in (a.old, a.new))
    except (OSError, ValueError) as e:
        print("bad input: %s" % e)
        return 2
    missing, rows = analyse(old, new, a.demos)
    md = render(missing, rows, a.base_url)
    print(md)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(md)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
