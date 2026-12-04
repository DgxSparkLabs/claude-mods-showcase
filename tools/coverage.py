"""Checks that the capability map and the full list cover every interface in the Claude Code mod type file.

Usage: python3 tools/coverage.py [TYPE_FILE] [--write-md]

Reads the type file (default: the newest copy under the repo's mod folders), docs/capabilities.json
and docs/capability-map.svg. Prints what is missing or stale and exits 1 if anything is.
--write-md regenerates docs/ALL_INTERFACES.md.
"""
import argparse
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAPS = os.path.join(ROOT, "docs", "capabilities.json")
SVG = os.path.join(ROOT, "docs", "capability-map.svg")
MD = os.path.join(ROOT, "docs", "ALL_INTERFACES.md")
GROUPS = ["events", "classic", "nouns", "methods", "spots", "elements"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")


def block(lines, start_re, indent):
    """Lines of the block that opens at the first line matching start_re."""
    for i, line in enumerate(lines):
        if re.match(start_re, line):
            end = " " * indent + "}"
            for j in range(i + 1, len(lines)):
                if lines[j].startswith(end) and not lines[j].startswith(end + " "):
                    return lines[i + 1:j]
    raise SystemExit("block not found: " + start_re)


def version(lines):
    m = re.search(r"Written by Claude Code (\S+?)\.?$", lines[0])
    return m.group(1) if m else "unknown"


def events(lines):
    body = block(lines, r"\s*export type EngineEventOf = \{", 2)
    out = []
    for line in body:
        m = re.match(r"^ {6}'([a-z]+\.[a-z]+)':", line)
        if m:
            out.append(m.group(1))
    return out


def nouns(lines):
    body = block(lines, r"\s*export interface CoreEngineInterface \{", 2)
    res = {}
    cur = None
    for line in body:
        m = re.match(r"^ {6}([a-zA-Z]+): ", line)
        if m:
            cur = m.group(1)
            res[cur] = []
            continue
        m = re.match(r"^ {10}([a-zA-Z]+)\??(:|\()", line)
        if m and cur:
            res[cur].append(m.group(1))
    return res


def screen_spots(lines):
    for line in lines:
        m = re.match(r"\s*export type RenderComponent = (.*);$", line)
        if m:
            return re.findall(r"'([A-Za-z]+)'", m.group(1))
    raise SystemExit("RenderComponent not found")


def classic_events(lines):
    text = "\n".join(lines)
    m = re.search(r"^\s*type HookInput = (.*);$", text, re.M)
    if not m:
        raise SystemExit("HookInput not found")
    out = []
    for member in re.findall(r"\w+", m.group(1)):
        n = re.search(r"type " + member + r" = [^;]*?hook_event_name: '(\w+)'", text, re.S)
        if n:
            out.append(n.group(1))
    return out


def elements(lines):
    seen = []
    for line in lines:
        m = re.match(r"^ {10}([A-Z][A-Za-z]+): ElementConstructor<", line)
        if m and m.group(1) not in seen:
            seen.append(m.group(1))
    return seen


def vkey(v):
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.-]", v))


def find_type_file():
    best = None
    for p in glob.glob(os.path.join(ROOT, "*", "mod", ".claude-plugin", "types", "claude-code", "index.d.ts")):
        v = version(read(p))
        if best is None or vkey(v) > vkey(best[0]):
            best = (v, p)
    if not best:
        raise SystemExit("no type file found; pass its path as an argument")
    return best[1]


def extract(lines):
    n = nouns(lines)
    return {
        "events": events(lines),
        "classic": classic_events(lines),
        "nouns": list(n),
        "methods": [k + "." + m for k, ms in n.items() for m in ms],
        "spots": screen_spots(lines),
        "elements": elements(lines),
    }


def map_texts():
    with open(SVG, encoding="utf-8") as f:
        raw = f.read()
    out = []
    index = {}
    for m in re.finditer(r"<text([^>]*)>(.*?)</text>", raw, re.S):
        t = " ".join(html.unescape(m.group(2)).split())
        out.append(t)
        k = re.search(r'data-index="(\w+)"', m.group(1))
        if k:
            index.setdefault(k.group(1), []).append(t)
    return out, index


def on_map(label, texts):
    label = " ".join(label.split())
    return any(label in t for t in texts)


def check(found, caps, maptext):
    texts, index = maptext
    problems = []
    for g in GROUPS:
        have = caps.get(g, {})
        for name in found[g]:
            if name not in have:
                problems.append("missing from capabilities.json: %s %s" % (g, name))
        for name in have:
            if name not in found[g]:
                problems.append("stale (not in the type file): %s %s" % (g, name))
    for g in ("events", "nouns", "spots"):
        for name, e in caps.get(g, {}).items():
            if name in found[g] and not on_map(e.get("map", ""), texts):
                problems.append("missing from the map: %s %s (label %r)" % (g, name, e.get("map")))
    for name in found["methods"]:
        e = caps.get("methods", {}).get(name)
        if not e:
            continue
        label = e.get("map") or caps.get("nouns", {}).get(name.split(".")[0], {}).get("map", "")
        if not on_map(label, texts):
            problems.append("missing from the map: method %s (label %r)" % (name, label))
    for name in found["classic"]:
        if not on_map(caps.get("classic_map", ""), texts):
            problems.append("missing from the map: classic %s" % name)
    for g in ("elements", "spots"):
        for name in found[g]:
            if not any(re.search(r"\b" + name + r"\b", t) for t in index.get(g, [])):
                problems.append("missing from the map by name: %s %s" % (g, name))
    return problems


def demo_links(demos):
    if not demos:
        return "not in a demo"
    out = []
    for d in demos:
        hits = sorted(glob.glob(os.path.join(ROOT, d + "-*")))
        if hits:
            out.append("[%s](../%s/)" % (d, os.path.basename(hits[0])))
        else:
            out.append(d + " (planned)")
    return ", ".join(out)


def esc(s):
    return s.replace("|", "\\|")


def table(rows):
    out = ["| Name | What it does | Demo |", "|---|---|---|"]
    for name, line, demos in rows:
        out.append("| `%s` | %s | %s |" % (name, esc(line), demo_links(demos)))
    return out


def slug(t):
    """GitHub heading anchor for a plain word (lowercase, letters, digits and hyphens)."""
    return "".join(c for c in t.lower() if c.isalnum() or c in "-_")


def write_md(found, caps, ver):
    n_methods = len(found["methods"])
    head = ("Claude Code %s: %d events, %d classic hook events, %d nouns on `$`, %d methods, %d screen spots, "
            "%d building blocks: all listed.") % (ver, len(found["events"]), len(found["classic"]), len(found["nouns"]),
                                                  n_methods, len(found["spots"]), len(found["elements"]))
    L = ["# All interfaces", "", head, "",
         "Generated by `python3 tools/coverage.py --write-md` from the type file that ships with Claude Code, and "
         "checked by the same script against [capabilities.json](capabilities.json) and the [map](capability-map.svg). "
         "Do not edit by hand.", ""]
    groups = {}
    for k in found["events"]:
        groups.setdefault(k.split(".")[0], []).append(k)
    toc = ["## Contents", "", "- [Events](#events)"]
    toc += ["  - [`%s` events](#%s-events)" % (g, slug(g)) for g in groups]
    toc += ["  - [Classic hook events](#classic-hook-events)", "- [The `$` engine interface](#the--engine-interface)"]
    toc += ["  - [`$.%s`](#%s)" % (n, slug(n)) for n in found["nouns"]]
    toc += ["- [Screen spots](#screen-spots)", "  - [Building blocks](#building-blocks)", ""]
    L += toc
    L += ["## Events", "",
          "Hook a mod with `on(event, matcher?, hook)`. Each hook can watch, change or replace.", ""]
    for g, ks in groups.items():
        L += ["### `%s` events" % g, ""]
        L += table([(k, caps["events"][k]["line"], caps["events"][k]["demos"]) for k in ks])
        L.append("")
    L += ["### Classic hook events", "",
          "The settings hooks are events too, under `classic.`: for example `classic.PreToolUse`.", ""]
    L += table([("classic." + k, caps["classic"][k]["line"], caps["classic"][k]["demos"]) for k in found["classic"]])
    L += ["", "## The `$` engine interface", "", "Each noun, then its methods.", ""]
    for noun in found["nouns"]:
        e = caps["nouns"][noun]
        L += ["### `$.%s`" % noun, "", e["line"], ""]
        ms = [m for m in found["methods"] if m.startswith(noun + ".")]
        L += table([("$." + m, caps["methods"][m]["line"], caps["methods"][m]["demos"]) for m in ms])
        L.append("")
    L += ["## Screen spots", "",
          "Draw one with a hook on `ui.render` that names the component.", ""]
    L += table([(k, caps["spots"][k]["line"], caps["spots"][k]["demos"]) for k in found["spots"]])
    L += ["", "### Building blocks", "", "The elements a drawing is made of.", ""]
    L += table([(k, caps["elements"][k]["line"], caps["elements"][k]["demos"]) for k in found["elements"]])
    with open(MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type_file", nargs="?")
    ap.add_argument("--write-md", action="store_true")
    a = ap.parse_args()
    path = a.type_file or find_type_file()
    lines = read(path)
    ver = version(lines)
    found = extract(lines)
    with open(CAPS, encoding="utf-8") as f:
        caps = json.load(f)
    if caps.get("claude_code_version") != ver:
        print("note: capabilities.json was written for %s, the type file is %s" % (caps.get("claude_code_version"), ver))
    problems = check(found, caps, map_texts())
    print("Claude Code %s: %s" % (ver, ", ".join("%d %s" % (len(found[g]), g) for g in GROUPS)))
    if a.write_md and not problems:
        write_md(found, caps, ver)
        print("wrote docs/ALL_INTERFACES.md")
    for p in problems:
        print(p)
    print("coverage: %s" % ("all listed" if not problems else "%d problem(s)" % len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
