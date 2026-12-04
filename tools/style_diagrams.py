"""Give every 'Behind the scenes' sequence diagram the same colours and icons.

Each participant gets an icon and sits in a coloured lane (a Mermaid box), the same colour in every demo:
you pink, Claude Code blue, the mod orange, the model purple, tools green, storage grey, screens teal.
Run: python3 tools/style_diagrams.py [folder ...]   (idempotent: a styled diagram is left as is)
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INIT = "%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'actorBorder': '#555', 'signalColor': '#444', 'noteBkgColor': '#fff7cc', 'activationBkgColor': '#ffe0b2'}}}%%"
KINDS = [  # (test on id + label, icon, lane colour)
    (r"^you$", "👤", "rgba(255, 105, 180, 0.18)"),
    (r"^cc$|claude code|engine|composer", "🖥️", "rgba(66, 135, 245, 0.18)"),
    (r"^mod$|the mod", "🔌", "rgba(255, 152, 0, 0.22)"),
    (r"model|haiku|summarizer|fork", "🧠", "rgba(156, 39, 176, 0.16)"),
    (r"agent", "🤖", "rgba(156, 39, 176, 0.16)"),
    (r"tool|bash|read|sqlite|python", "🛠️", "rgba(76, 175, 80, 0.18)"),
    (r"disk|transcript|store|makefile|state|counter", "💾", "rgba(120, 120, 120, 0.16)"),
    (r"screen|desktop|os$", "🖼️", "rgba(0, 150, 136, 0.18)"),
    (r"session", "💬", "rgba(3, 169, 244, 0.16)"),
    (r"wasm|git|make|process|repo|host", "⚙️", "rgba(76, 175, 80, 0.18)"),
]
DECL = re.compile(r"^(\s*)(actor|participant)\s+(\S+)(?:\s+as\s+(.+))?\s*$")


def kind(pid, label):
    text = (pid + " " + label).lower()
    for pat, icon, colour in KINDS:
        if re.search(pat, pid.lower()) or re.search(pat, label.lower()):
            return icon, colour
    return "📦", "rgba(158, 158, 158, 0.14)"


def style_block(lines):
    """Rewrite one mermaid block's lines; return None if already styled or not a sequence diagram."""
    if any("%%{init" in l for l in lines) or not any(l.strip() == "sequenceDiagram" for l in lines):
        return None
    out = [INIT]
    for l in lines:
        m = DECL.match(l)
        if not m:
            out.append(l)
            continue
        ind, typ, pid, label = m.group(1), m.group(2), m.group(3), (m.group(4) or m.group(3)).strip()
        label = label.replace("(", "").replace(")", "")
        icon, colour = kind(pid, label)
        out += ["%sbox %s" % (ind, colour), "%s  %s %s as %s %s" % (ind, typ, pid, icon, label), "%send" % ind]
    return out


def style_file(path):
    text = open(path, encoding="utf-8").read().split("\n")
    out, i, changed = [], 0, False
    while i < len(text):
        out.append(text[i])
        if text[i].strip() == "```mermaid":
            j = i + 1
            while j < len(text) and text[j].strip() != "```":
                j += 1
            new = style_block(text[i + 1:j])
            out += new if new is not None else text[i + 1:j]
            changed = changed or new is not None
            i = j
            continue
        i += 1
    if changed:
        open(path, "w", encoding="utf-8").write("\n".join(out))
    return changed


def main(args):
    folders = args or sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "[0-9][0-9]-*")))
    n = sum(style_file(os.path.join(ROOT, f, "README.md")) for f in folders if os.path.exists(os.path.join(ROOT, f, "README.md")))
    print("style_diagrams: %d README files styled" % n)


if __name__ == "__main__":
    main(sys.argv[1:])
