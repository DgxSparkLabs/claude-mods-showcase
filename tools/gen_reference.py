"""Generates docs/DOLLAR_REFERENCE.md: the `$` engine object and `on(event)` as an indented reference.

Usage: python3 tools/gen_reference.py [TYPE_FILE] [--out PATH] [--stdout]

Reads the type file the same way tools/extract_api.py does (default: the newest copy under the
repo's mod folders) and docs/capabilities.json (for the demo links). Do not edit the output by hand.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import coverage as cov  # noqa: E402
import extract_api as api  # noqa: E402

OUT = os.path.join(cov.ROOT, "docs", "DOLLAR_REFERENCE.md")
P1, P2, P3, P4 = ("Part 1: the engine object, nouns", "Part 2: on(event), the events", "Part 3: render sites",
                  "Part 4: building blocks")


def slug(text):
    t = re.sub(r"[^\w\- ]", "", text.lower().replace("`", ""))
    return t.strip().replace(" ", "-")


class Ref:
    def __init__(self, path):
        self.lines = cov.read(path)
        self.text = "\n".join(self.lines)
        self.version = cov.version(self.lines)
        self.found = cov.extract(self.lines)
        self.d = api.Decls(self.text)
        self.sh = api.Shape(self.d)
        with open(cov.CAPS, encoding="utf-8") as f:
            self.caps = json.load(f)
        self.base_names = {m["name"] for m in self.d.get("BaseHookInput")["type"]["members"]}

    def demos(self, group, key):
        e = self.caps.get(group, {}).get(key)
        ds = e.get("demos", []) if e else []
        name = key if group in ("events", "classic", "spots", "elements") else "$." + key
        if group == "classic":
            name = "classic." + key
        ex = cov.examples(name, tuple(ds))
        return ("examples: " + ", ".join(ex)) if ex else "no example yet"


def code(s):
    return "`" + s.replace("`", "'") + "`"


def one_line(node, limit=100):
    return code(api.show(node, limit))


def example_block(doc, ind):
    d = api.clean_doc(doc)
    for ex in api.examples(d):
        body = ex.strip("\n")
        if body and len(body.split("\n")) <= 3 and len(body) <= 220 and "```" not in body:
            pad = " " * ind
            return [pad + "```ts"] + [pad + ln for ln in body.split("\n")] + [pad + "```"]
    return []


def render_entries(entries, ind, pdocs=None, rdoc=""):
    """Entries as an indented list. Parameters get their @param text, returns its @returns text."""
    out = []
    pad = " " * ind
    for e in entries:
        if e.get("variant") and e["name"] == "one of":
            out.append("%s- one of:" % pad)
            out += render_entries(e["children"], ind + 2)
            continue
        if e.get("variant"):
            out.append("%s- %s: %s" % (pad, e["name"], one_line(e["type"], 70)))
            out += render_entries(e["children"], ind + 2)
            continue
        ty = e["type"]
        if e.get("returns"):
            desc = (" - " + rdoc) if rdoc else ""
            out.append("%s- returns %s%s" % (pad, one_line(ty, 80), desc))
            out += render_entries(e["children"], ind + 2)
            continue
        name = e["name"]
        if e.get("param"):
            label = "%s%s%s: %s" % ("..." if e.get("rest") else "", name, "?" if e["opt"] else "", api.show(ty, 80))
            desc = (pdocs or {}).get(name, "")
        elif e.get("call"):
            label = "call: " + api.show(ty, 80)
            desc = ""
        else:
            if ty and ty["k"] == "fn":
                label = api.member_sig(name, {"opt": e["opt"], "type": ty})
            else:
                label = "%s%s: %s" % (name, "?" if e["opt"] else "", api.show(ty, 80))
            dd = api.clean_doc(e.get("doc"))
            desc = api.sentences(dd["text"], 1, 200)
        line = "%s- %s" % (pad, code(label))
        if desc:
            line += " - " + desc
        out.append(line)
        if e["children"]:
            if ty and ty["k"] == "fn":
                dd = api.clean_doc(e.get("doc"))
                out += render_entries(e["children"], ind + 2, api.param_docs(dd),
                                      " ".join(api.tag_text(dd, "returns").split()))
            else:
                out += render_entries(e["children"], ind + 2)
    return out


def anchor(name):
    """Link target for one item, plus a link back to its row on the interfaces page."""
    i = cov.ref_id(name)
    return '<a id="ref-%s"></a>[↩](ALL_INTERFACES.md#%s) ' % (i, i)


def details(summary, body):
    # Not collapsed: a link into a closed <details> lands in the wrong place on GitHub (his call 06:5x).
    return ["**%s**" % summary, ""] + body + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type_file", nargs="?")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args()
    R = Ref(a.type_file or cov.find_type_file())
    sh, d, f = R.sh, R.d, R.found

    core = d.get("CoreEngineInterface")["type"]["members"]
    noun_docs = {m["name"]: m for m in core}

    # ---------------- part 1: $
    nouns_md, noun_counts = [], {}
    for noun in f["nouns"]:
        nm = noun_docs[noun]
        node = api.unwrap(nm["type"])
        body = []
        for m in node["members"]:
            ent = sh.entry(m, frozenset(), 1)
            ty = ent["type"]
            full = "$.%s.%s" % (noun, m["name"])
            if ty and ty["k"] == "fn":
                sig = api.member_sig(full, {"opt": m["opt"], "type": ty})
            else:
                sig = "%s%s: %s" % (full, "?" if m["opt"] else "", api.show(ty, 100))
            dd = api.clean_doc(m.get("doc"))
            fallback = R.caps.get("methods", {}).get("%s.%s" % (noun, m["name"]), {}).get("line", "")
            desc = api.sentences(dd["text"]) or fallback
            demo = R.demos("methods", "%s.%s" % (noun, m["name"]))
            body.append("- %s%s  " % (anchor("$.%s.%s" % (noun, m["name"])), code(sig)))
            if ent["calls"] > 1:
                desc += " (%d call forms; the first is shown.)" % ent["calls"]
            body.append("  %sDemo: %s.  " % (desc + " " if desc else "", demo))
            pic = cov.picture("$.%s.%s" % (noun, m["name"]), ".", 300)
            if pic:
                body.append("  " + pic + "  ")
            if ty and ty["k"] == "fn":
                body += render_entries(ent["children"], 2, api.param_docs(dd),
                                       " ".join(api.tag_text(dd, "returns").split()))
            else:
                body += render_entries(ent["children"], 2)
            body += example_block(m.get("doc"), 2)
            body.append("")
        noun_counts[noun] = len(node["members"])
        intro = api.sentences(api.clean_doc(nm.get("doc"))["text"]) or R.caps["nouns"][noun]["line"]
        nouns_md += ["### Noun %s" % code("$." + noun), "", "%s Demo: %s." % (intro, R.demos("nouns", noun)), ""]
        nouns_md += details("%d members of %s" % (noun_counts[noun], code("$." + noun)), body)

    # ---------------- part 2: events
    ev_in = d.keyed("EngineEventOf")
    ev_out = d.keyed("EngineResultOf")
    groups = {}
    for name in f["events"]:
        groups.setdefault(name.split(".")[0], []).append(name)
    events_md = []
    for g, names in groups.items():
        body = []
        for name in names:
            m = ev_in[name]
            ty = api.unwrap(m["type"])
            dd = api.clean_doc(m.get("doc"))
            desc = api.sentences(dd["text"]) or R.caps["events"][name]["line"]
            body.append("- %s%s  " % (anchor(name), code('on("%s", matcher?, hook)' % name)))
            body.append("  %s Demo: %s.  " % (desc, R.demos("events", name)))
            body.append("  - input %s: %s" % (code("e"), one_line(ty, 70)))
            body += render_entries(sh.type_children(ty, frozenset(), 1), 4)
            om = ev_out.get(name)
            if om:
                od = api.sentences(api.clean_doc(om.get("doc"))["text"], 1, 200)
                oty = api.unwrap(om["type"])
                body.append("  - result, what the hook returns: %s%s" % (one_line(oty, 70), (" - " + od) if od else ""))
                body += render_entries(sh.type_children(oty, frozenset(), 1), 4)
            body += example_block(m.get("doc"), 2)
            body.append("")
        events_md += ["### Event group %s" % code(g), ""]
        events_md += details("%d events: %s" % (len(names), ", ".join(n.split(".", 1)[1] for n in names)), body)

    classic_md = ["### Classic hook events", "",
                  "The settings hooks are events too, under `classic.`: `on(\"classic.PreToolUse\", matcher?, hook)`. "
                  "Every classic input `e` also carries the base fields: %s. The result is the shared `ClassicResult` "
                  "(`PreToolUse` has its own)." % ", ".join(code(n) for n in sorted(R.base_names)), ""]
    body = []
    for name in f["classic"]:
        decl = d.get(name + "HookInput")
        ty = api.unwrap(decl["type"]) if decl else None
        body.append("- %s%s  " % (anchor("classic." + name), code('on("classic.%s", matcher?, hook)' % name)))
        body.append("  %s Demo: %s.  " % (R.caps["classic"].get(name, {}).get("line", ""), R.demos("classic", name)))
        ms = [m for m in (sh.members_of(ty, frozenset(), 1) or []) if m["name"] not in R.base_names]
        body += render_entries(sh.entries(ms, frozenset(), 1), 2)
        body.append("")
    classic_md += details("%d classic events" % len(f["classic"]), body)

    # ---------------- part 3: render sites
    rp = d.keyed("RenderPropsOf")
    sites_md = ["`on(\"ui.render\", { component: \"Name\" }, ($, e, next) => ...)` draws one of these. `e.props` holds "
                "the fields below; `e.surface` tells where it is drawn.", ""]
    for spot in f["spots"]:
        m = rp[spot]
        ty = api.unwrap(m["type"])
        desc = api.sentences(api.clean_doc(m.get("doc"))["text"], 2, 300) or R.caps["spots"][spot]["line"]
        body = render_entries(sh.type_children(ty, frozenset(), 1), 0)
        body += example_block(m.get("doc"), 0)
        pic = cov.picture(spot, ".", 400, both=True)
        sites_md += ["### Render site %s" % code(spot), "", anchor(spot).strip(), ""] + ([pic, ""] if pic else []) + [ "%s Demo: %s." % (desc, R.demos("spots", spot)), ""]
        sites_md += details("%d props of %s" % (len(sh.members_of(ty, frozenset(), 1) or []), code("e.props")), body or ["No props."])

    # ---------------- part 4: elements
    el = d.get("Elements")["type"]["members"]
    carried, first = {}, {}
    for sm in el:
        for m in api.unwrap(sm["type"])["members"]:
            carried.setdefault(m["name"], []).append(sm["name"])
            first.setdefault(m["name"], m)
    elements_md = ["The tags a render hook draws with: `const { Box, Text } = $.ui.resolve(e)`. Each surface "
                   "(%s) carries its own set." % ", ".join(code(s["name"]) for s in el), ""]
    for name in f["elements"]:
        ty = api.unwrap(first[name]["type"])
        props = ty["args"][0] if ty["k"] == "ref" and ty["args"] else None
        desc = api.sentences(api.clean_doc(first[name].get("doc"))["text"], 1, 240) or R.caps["elements"][name]["line"]
        body = render_entries(sh.type_children(props, frozenset(), 1), 0) if props else []
        pic = cov.picture(name, ".", 400, both=True)
        elements_md += ["### Element %s" % code("<%s>" % name), "", anchor(name).strip(), ""] + ([pic, ""] if pic else []) + [
                        "%s Carried by: %s. Demo: %s." % (desc, ", ".join(carried[name]), R.demos("elements", name)), ""]
        elements_md += details("%s props" % code(api.show(props, 40) if props else "-"), body or ["No props."])

    # ---------------- assemble
    n_cl = len(f["classic"])
    L = ["# The `$` reference", "",
         "Claude Code %s: %d nouns and %d members on `$`, %d `on(event)` events, %d classic hook events, "
         "%d render sites, %d building blocks." % (R.version, len(f["nouns"]), len(f["methods"]), len(f["events"]),
                                                   n_cl, len(f["spots"]), len(f["elements"])), "",
         "Generated by `python3 tools/gen_reference.py` from the type file that Claude Code writes beside a mod. "
         "Do not edit by hand. The CI job `api-watch` regenerates it and warns when a new Claude Code changes it.", "",
         "## How to read this", "",
         "- `$` is the engine object. Every hook gets it as its first argument: "
         "`on(\"tool.call\", async ($, e, next) => ...)`. It holds **nouns** (`$.session`, `$.ui`, ...), "
         "and each noun holds **methods** and **properties**.",
         "- Each entry is one line of the form `$.noun.name(parameter: type, optional?: type): return type`. "
         "A `?` after a name means it can be left out.",
         "- The indented lines under an entry open it up: first its parameters, then what it returns. "
         "An option object is opened one more level: `$.session.compact(opts)` then `opts.instructions: string`. "
         "Types are opened to four levels; deeper ones are named, and the type file has them.",
         "- `on(event)` is the other half: a hook for each event gets the input `e` and may return a result "
         "(or call `next(e)` to run the hooks beneath it).",
         "- \"Demo\" links to the folder in this repo that uses the item. \"no demo yet\" means none does.",
         "- Sentences come from the doc comments in the type file, cut to the first two. "
         "The type file is the source of truth.", "",
         "## Contents", "",
         "- [%s](#%s)" % (P1, slug(P1))]
    for noun in f["nouns"]:
        L.append("  - [`$.%s`](#%s) (%d)" % (noun, slug("Noun $." + noun), noun_counts[noun]))
    L.append("- [%s](#%s)" % (P2, slug(P2)))
    for g, names in groups.items():
        L.append("  - [`%s`](#%s) (%d)" % (g, slug("Event group " + g), len(names)))
    L.append("  - [classic hook events](#classic-hook-events) (%d)" % n_cl)
    L.append("- [%s](#%s)" % (P3, slug(P3)))
    for spot in f["spots"]:
        L.append("  - [`%s`](#%s)" % (spot, slug("Render site " + spot)))
    L.append("- [%s](#%s)" % (P4, slug(P4)))
    for name in f["elements"]:
        L.append("  - [`<%s>`](#%s)" % (name, slug("Element <%s>" % name)))
    L += ["", "## " + P1, "", "`$` at the top. One section for each noun on it.", ""]
    L += nouns_md
    L += ["## " + P2, "",
          "`on(event, matcher?, hook)` registers a hook. The matcher narrows which instances the hook hears "
          "(for example `{ tool: \"Bash\" }`). Each event lists the fields of its input `e` and of its result.", ""]
    L += events_md + classic_md
    L += ["## " + P3, ""] + sites_md
    L += ["## " + P4, ""] + elements_md
    text = "\n".join(L).rstrip() + "\n"
    if a.stdout:
        print(text)
    else:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %s (%d lines, %d KB)" % (a.out, text.count("\n"), len(text) // 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
