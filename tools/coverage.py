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
        k = re.search(r'data-noun="(\w+)"', m.group(1))
        if k:
            index.setdefault("noun:" + k.group(1), []).append(t)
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
    # Every name must be written in the picture itself, in a text the map marks for its group.
    for g in ("elements", "spots", "events", "classic"):
        for name in found[g]:
            if not any(re.search(r"(?<![\w.])" + re.escape(name) + r"(?![\w.])", t) for t in index.get(g, [])):
                problems.append("missing from the map by name: %s %s" % (g, name))
    for name in found["nouns"]:
        if "$." + name not in index.get("nouns", []):
            problems.append("missing from the map by name: noun $.%s" % name)
    for name in found["methods"]:
        noun, m = name.split(".", 1)
        if m not in " ".join(index.get("noun:" + noun, [])).split():
            problems.append("missing from the map by name: method $.%s (in the $.%s box)" % (name, noun))
    return problems


def strict_keys(name):
    """Spellings that mean the mod code really uses this item."""
    plain = name.split("classic.", 1)[-1]
    if name.startswith("$."):
        return [name + "(", name + " ", name + ")", name + ".", name + ","]
    if plain[:1].isupper():
        return ["'%s'" % plain, '"%s"' % plain, "<" + plain + " ", "<" + plain + ">", " " + plain + ",", " " + plain + " }"]
    return ["'%s'" % plain, '"%s"' % plain]


def code_line(folder, name, loose=False):
    """First line in the demo's mod source that uses name: (relative file path, line number) or None."""
    keys = strict_keys(name)
    if loose:
        keys += ["." + name.split(".")[-1] + "(", name.split("classic.", 1)[-1]]
    srcs = sorted(glob.glob(os.path.join(ROOT, folder, "mod", "hooks", "*.ts*")))
    for key in keys:
        for src in srcs:
            for i, line in enumerate(open(src, encoding="utf-8"), 1):
                if key in line and not line.lstrip().startswith("//"):
                    return os.path.relpath(src, ROOT), i
    return None


def demo_folders():
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "[0-9][0-9]-*")) if not os.path.basename(p).startswith("00-"))


def examples(name, declared=()):
    """Every demo whose code uses name (each linked to that line), plus declared demos not built yet."""
    out, seen = [], set()
    for folder in demo_folders():
        at = code_line(folder, name, loose=folder[:2] in declared)
        if at:
            seen.add(folder[:2])
            out.append("[%s](../%s#L%d)" % (folder[:2], at[0], at[1]))
    for d in declared:
        if d not in seen:
            hits = [f for f in demo_folders() if f.startswith(d + "-")]
            out.append("[%s](../%s/README.md#how-it-works)" % (d, hits[0]) if hits else d + " (planned)")
    return out


def demo_link(d, name, prefix=""):
    """Kept for callers that link one declared demo."""
    hits = [f for f in demo_folders() if f.startswith(d + "-")]
    if not hits:
        return prefix + d + " (planned)"
    at = code_line(hits[0], name, loose=True) if name else None
    if at:
        return "[%s%s](../%s#L%d)" % (prefix, d, at[0], at[1])
    return "[%s%s](../%s/README.md#how-it-works)" % (prefix, d, hits[0])


def demo_links(demos, name=None):
    ex = examples(name, tuple(demos or ())) if name else []
    return ", ".join(ex) if ex else "no example yet"


def esc(s):
    return s.replace("|", "\\|")


def ref_id(name):
    """Anchor of an item in DOLLAR_REFERENCE.md and ALL_INTERFACES.md: 'tool.call' -> 'tool-call', '$.tool.call' -> 'dollar-tool-call'."""
    pre = "dollar-" if name.startswith("$.") else ""
    return pre + "".join(c if c.isalnum() else "-" for c in name.lower().lstrip("$.<").rstrip(">")).strip("-")


def gallery_key(name):
    """Folder name under docs/gallery for an item: 'Box', 'ToolUse', '$.ui.blit' -> 'ui.blit'."""
    return name[2:] if name.startswith("$.") else name


def picture(name, rel, width=200, both=False):
    """HTML for the item's gallery stills (after, or before + after), or '' when it has none."""
    k = gallery_key(name)
    d = os.path.join(ROOT, "docs", "gallery", k)
    if not os.path.isfile(os.path.join(d, "after.svg")):
        return ""
    href = "%s/gallery/%s/" % (rel, k)
    img = '<a href="%s"><img src="%s%s.svg" width="%d" alt="%s %s"></a>'
    if both and os.path.isfile(os.path.join(d, "before.svg")):
        return "| Before | After |\n|---|---|\n| %s | %s |" % (img % (href, href, "before", width, k, "before"),
                                                             img % (href, href, "after", width, k, "after"))
    return img % (href, href, "after", width, k, "after")


def table(rows):
    out = ["| Name (click: its full entry in the `$` reference) | What it does | Examples (click: the line of code that uses it) |", "|---|---|---|"]
    for name, line, demos in rows:
        pic = picture(name, ".")
        cell = '<a id="%s"></a>[`%s`](DOLLAR_REFERENCE.md#ref-%s)%s' % (ref_id(name), name, ref_id(name), ("<br>" + pic) if pic else "")
        out.append("| %s | %s | %s |" % (cell, esc(line), demo_links(demos, name)))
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
