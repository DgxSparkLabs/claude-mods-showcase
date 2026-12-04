"""Cross-links names in the Markdown files to their entry in docs/DOLLAR_REFERENCE.md.

Usage: python3 tools/crosslink.py [TYPE_FILE] [--check]

Reads the type file like tools/coverage.py. Then, in README.md, PLAN.md, every NN-*/README.md,
docs/gallery/*/README.md, docs/gallery/*.md (flat pages not moved yet), docs/gallery/README.md and docs/*.md (not the two generated files):
- an inline code span that names a known item becomes a link to its reference entry;
- each demo README ends with a generated "## Interfaces used" list (reference link, code line link);
- each gallery page for a screen spot or building block gets a "Reference entry:" line.
Fenced code, headings, HTML tags and spans already inside a link are never touched.
A second run changes nothing. --check writes nothing, exits 1 if a file would change, and always
verifies that every link to DOLLAR_REFERENCE.md points at an anchor that exists.
"""
import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coverage as cov  # noqa: E402

ROOT = cov.ROOT
REF = os.path.join(ROOT, "docs", "DOLLAR_REFERENCE.md")
SKIP = {"ALL_INTERFACES.md", "DOLLAR_REFERENCE.md"}
SECTION = "## Interfaces used"
TOKEN = re.compile(r"(\[(?:[^\]`]|`[^`]*`)*\]\([^)]*\))|(`[^`\n]+`)|(</?[A-Za-z][^>]*>)")


def known(found):
    """Name as written in prose -> reference id."""
    k = {}
    for n in found["events"]:
        k[n] = "ref-" + cov.ref_id(n)
    for n in found["classic"]:
        k["classic." + n] = "ref-" + cov.ref_id("classic." + n)
    for n in found["nouns"]:
        k["$." + n] = "noun-" + n  # the heading "### Noun `$.n`"
    for n in found["methods"]:
        k["$." + n] = "ref-" + cov.ref_id("$." + n)
    for n in found["spots"] + found["elements"]:
        k[n] = "ref-" + cov.ref_id(n)
    return k


def core(span):
    """The item name a code span stands for, or None."""
    s = span.strip()
    m = re.match(r"^on\(\s*[\"']([\w.]+)[\"']\s*(?:,.*)?\)?$", s)
    if m:
        return m.group(1)
    m = re.match(r"^<([A-Z]\w*)(?:\s[^<>]*)?/?>?$", s)
    if m:
        return m.group(1)
    m = re.match(r"^\{\s*component:\s*[\"'](\w+)[\"']\s*\}$", s)
    if m:
        return m.group(1)
    m = re.match(r"^(\$(?:\.\w+)+)\s*(?:\(.*\))?$", s)
    if m:
        return m.group(1)
    if re.match(r"^[\w.]+$", s):
        return s
    return None


def kind_of(name):
    if name.startswith("$."):
        return "noun" if name.count(".") == 1 else "call"
    if name.startswith("classic."):
        return "classic"
    if "." in name:
        return "event"
    return "spot/element"


def relref(path, ref_id):
    rel = os.path.relpath(REF, os.path.dirname(path)).replace(os.sep, "/")
    return "%s#%s" % (rel, ref_id)


def link_line(line, path, kn, counts):
    def sub(m):
        if not m.group(2):
            return m.group(0)
        span = m.group(2)
        inner = span[1:-1]
        name = core(inner)
        if not name or name not in kn or any(c in inner for c in "|[]"):
            return span
        counts[kind_of(name)] = counts.get(kind_of(name), 0) + 1
        return "[%s](%s)" % (span, relref(path, kn[name]))
    return TOKEN.sub(sub, line)


def link_text(text, path, kn, counts):
    nouns = "|".join(n[2:] for n in kn if n.startswith("$.") and n.count(".") == 1)
    text = re.sub(r"(DOLLAR_REFERENCE\.md)#ref-dollar-(%s)\)" % nouns, r"\1#noun-\2)", text)  # old noun anchors
    out, fence = [], None
    for line in text.split("\n"):
        st = line.lstrip()
        if fence:
            if st.startswith(fence):
                fence = None
            out.append(line)
            continue
        if st.startswith("```") or st.startswith("~~~"):
            fence = st[:3]
            out.append(line)
            continue
        out.append(line if st.startswith("#") else link_line(line, path, kn, counts))
    return "\n".join(out)


TYPE_ONLY = re.compile(r"^\s*(?:(?:export\s+)?(?:type|interface)\s|import\s|export\s*\{|//|/\*|\*)|Parameters<")


def use_line(folder, name):
    """First line of the demo's mod source that really uses name. Type aliases, imports and comments do not count."""
    for key in cov.strict_keys(name):
        for src in sorted(glob.glob(os.path.join(ROOT, folder, "mod", "hooks", "*.ts*"))):
            for i, line in enumerate(open(src, encoding="utf-8"), 1):
                if key in line and not TYPE_ONLY.search(line):
                    return os.path.relpath(src, ROOT), i
    return None


def demo_names():
    """Folder -> title, from the demos table in README.md; only folders that exist."""
    top = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    rows = re.findall(r"\*\*\[(.+?)\]\((\d\d-[^/)]+)/\)\*\*<br>", top)
    return [(f, n) for n, f in rows if os.path.exists(os.path.join(ROOT, f, "README.md"))]


def nav_line(folder):
    """Previous, all demos, next. Missing numbers are skipped."""
    ds = demo_names()
    names = [f for f, _ in ds]
    i = names.index(folder)
    out = []
    if i > 0:
        out.append("[\u2190 %s %s](../%s/)" % (names[i - 1][:2], ds[i - 1][1], names[i - 1]))
    out.append("[All demos](../README.md#demos)")
    if i + 1 < len(ds):
        out.append("[%s %s \u2192](../%s/)" % (names[i + 1][:2], ds[i + 1][1], names[i + 1]))
    return " \u00b7 ".join(out)


def set_nav(text, folder):
    """One nav line under the title and one at the very end."""
    nav = nav_line(folder)
    lines = [x for x in text.split("\n") if not (x.startswith("[\u2190 ") or x.startswith("[All demos](") )]
    at = next(i for i, x in enumerate(lines) if x.startswith("# "))
    lines[at + 1:at + 1] = ["", nav]
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).rstrip("\n")
    return body + "\n\n" + nav + "\n"


def interfaces_section(folder, path, found, kn):
    """Generated list of the items this demo's hooks use, each with its code line."""
    rows = []
    for g, pre in [("events", ""), ("classic", "classic."), ("methods", "$."), ("spots", ""), ("elements", "")]:
        for n in found[g]:
            at = use_line(folder, pre + n)
            if not at:
                continue
            src = os.path.relpath(os.path.join(ROOT, at[0]), os.path.join(ROOT, folder)).replace(os.sep, "/")
            rows.append("- [`%s`](%s) · [`%s` line %d](%s#L%d)" % (pre + n, relref(path, kn[pre + n]), src, at[1], src, at[1]))
    if not rows:
        return None
    head = [SECTION, "", "Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.", ""]
    return "\n".join(head + rows)


def set_section(text, section):
    i = text.find("\n" + SECTION + "\n")
    rest = ""
    if i >= 0:
        after = text[i + 1 + len(SECTION):]
        m = re.search(r"\n## ", after)
        rest = after[m.start() + 1:] if m else ""
        text = text[:i]
    body = text.rstrip("\n") + "\n"
    if section:
        body += "\n" + section + "\n"
    if rest:
        body += "\n" + rest.rstrip("\n") + "\n"
    return body


def set_gallery(text, path, name, kn):
    lines = [x for x in text.split("\n") if not x.startswith("Reference entry: ")]
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    lines = t.split("\n")
    at = next((i for i, x in enumerate(lines) if x.startswith("# ")), 0)
    lines[at + 1:at + 1] = ["", "Reference entry: [`%s`](%s)" % (name, relref(path, kn[name]))]
    return "\n".join(lines)


def files():
    out = [os.path.join(ROOT, "README.md"), os.path.join(ROOT, "PLAN.md")]
    out += sorted(glob.glob(os.path.join(ROOT, "[0-9][0-9]-*", "README.md")))
    out += sorted(glob.glob(os.path.join(ROOT, "docs", "gallery", "*", "README.md")))
    out += sorted(glob.glob(os.path.join(ROOT, "docs", "gallery", "*.md")))  # flat pages not moved into a folder yet
    out += sorted(p for p in glob.glob(os.path.join(ROOT, "docs", "*.md")) if os.path.basename(p) not in SKIP)
    skip = os.path.join(ROOT, "docs", "gallery", "README.md")  # generated by tools/gallery_index.py
    return [p for p in out if os.path.exists(p) and p != skip]


def anchors(path):
    text = open(path, encoding="utf-8").read()
    ids = set(re.findall(r'<a id="([^"]+)"', text))
    for h in re.findall(r"^#+\s+(.*)$", text, re.M):
        ids.add("".join(c if c.isalnum() or c in "-_" else ("-" if c == " " else "") for c in h.lower()))
    return ids


def verify(texts):
    """Every link to DOLLAR_REFERENCE.md must hit an anchor in it. Returns (count, broken)."""
    have = anchors(REF)
    bad, n = [], 0
    for path, text in texts.items():
        for m in re.finditer(r"\]\(([^)#\s]*DOLLAR_REFERENCE\.md)#([^)]+)\)", text):
            n += 1
            target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
            if target != REF or m.group(2) not in have:
                bad.append("%s: %s#%s" % (os.path.relpath(path, ROOT), m.group(1), m.group(2)))
    return n, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type_file", nargs="?")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    found = cov.extract(cov.read(a.type_file or cov.find_type_file()))
    kn = known(found)
    spots = set(found["spots"]) | set(found["elements"])
    counts, new, changed = {}, {}, []
    for path in files():
        old = open(path, encoding="utf-8").read()
        text = link_text(old, path, kn, counts)
        folder = os.path.basename(os.path.dirname(path))
        if os.path.basename(path) == "README.md" and re.match(r"^\d\d-", folder) and not folder.startswith("00-"):
            text = set_section(text, interfaces_section(folder, path, found, kn))
            text = set_nav(text, folder)
        gdir = os.path.dirname(path)
        gal = os.path.join(ROOT, "docs", "gallery")
        if gdir == gal and os.path.basename(path)[:-3] in spots:  # flat page docs/gallery/<Name>.md
            text = set_gallery(text, path, os.path.basename(path)[:-3], kn)
        elif os.path.dirname(gdir) == gal and os.path.basename(path) == "README.md" and os.path.basename(gdir) in spots:
            text = set_gallery(text, path, os.path.basename(gdir), kn)  # docs/gallery/<Name>/README.md
        new[path] = text
        if text != old:
            changed.append(path)
    n, bad = verify(new)
    for b in bad:
        print("broken link:", b)
    for p in changed:
        print("would change:" if a.check else "changed:", os.path.relpath(p, ROOT))
        if not a.check and not bad:
            with open(p, "w", encoding="utf-8") as f:
                f.write(new[p])
    print("links added in prose: %s" % (", ".join("%d %s" % (v, k) for k, v in sorted(counts.items())) or "none"))
    print("crosslink: %d files, %d changed, %d reference links verified, %d broken" % (len(new), len(changed), n, len(bad)))
    return 1 if bad or (a.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
