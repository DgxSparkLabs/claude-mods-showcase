"""Extracts the Claude Code mod API from its type file into docs/api-snapshot.json.

Usage: python3 tools/extract_api.py [TYPE_FILE] [--out PATH] [--check] [--diff-md PATH]

Reads the type file (default: the newest copy under the repo's mod folders; the file the
engine writes beside a mod, or `types/claude-code/index.d.ts` from `claude plugin validate`).
The snapshot lists, as flat "path": "signature" maps: the nouns on `$` with every method,
parameter and result field; every `on(event)` event with its input and result fields; the
classic hook events; the render sites with their props; the building blocks with their props.

  --out PATH      write the snapshot there (default docs/api-snapshot.json)
  --check         do not write: compare with the committed snapshot, print what changed, exit 1 if it did
  --diff-md PATH  with --check: also write the change list as Markdown (the issue body)

This file also holds the small reader of the type file's declarations (`Decls`) that
tools/gen_reference.py uses. Names (events, nouns, spots, elements) come from tools/coverage.py.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import coverage as cov  # noqa: E402

ROOT = cov.ROOT
SNAPSHOT = os.path.join(ROOT, "docs", "api-snapshot.json")
MAX_DEPTH = 4

# ---------------------------------------------------------------- tokens

PUNCT3 = ("...",)
PUNCT2 = ("=>", "?.")


class Tok:
    __slots__ = ("t", "v", "s", "e", "doc")

    def __init__(self, t, v, s, e, doc):
        self.t, self.v, self.s, self.e, self.doc = t, v, s, e, doc


def tokenize(text):
    toks, i, n, doc = [], 0, len(text), None
    while i < n:
        c = text[i]
        if c.isspace():
            i += 1
        elif text.startswith("/**", i):
            j = text.index("*/", i + 3)
            doc = text[i + 3:j]
            i = j + 2
        elif text.startswith("/*", i):
            i = text.index("*/", i + 2) + 2
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif c in "'\"":
            j = i + 1
            while text[j] != c:
                j += 2 if text[j] == "\\" else 1
            toks.append(Tok("str", text[i + 1:j], i, j + 1, doc))
            doc, i = None, j + 1
        elif c == "`":
            j, depth = i + 1, 0
            while True:
                if text[j] == "\\":
                    j += 2
                    continue
                if text.startswith("${", j):
                    depth += 1
                elif text[j] == "}" and depth:
                    depth -= 1
                elif text[j] == "`" and not depth:
                    break
                j += 1
            toks.append(Tok("tpl", text[i:j + 1], i, j + 1, doc))
            doc, i = None, j + 1
        elif c.isdigit():
            m = re.compile(r"[0-9][0-9_.eE]*").match(text, i)
            toks.append(Tok("num", m.group(0), i, m.end(), doc))
            doc, i = None, m.end()
        elif c.isalpha() or c in "_$":
            m = re.compile(r"[A-Za-z0-9_$]+").match(text, i)
            toks.append(Tok("id", m.group(0), i, m.end(), doc))
            doc, i = None, m.end()
        else:
            v = c
            for p in PUNCT3 + PUNCT2:
                if text.startswith(p, i):
                    v = p
                    break
            toks.append(Tok("p", v, i, i + len(v), doc))
            doc, i = None, i + len(v)
    return toks


# ---------------------------------------------------------------- parser

PRIMS = {"string", "number", "boolean", "void", "unknown", "any", "never", "null", "undefined", "object",
         "symbol", "bigint", "true", "false", "this"}
WRAP = {"Promise", "PromiseLike", "Readonly", "ReadonlyArray", "Array", "Partial", "Required", "Awaited"}


class Parser:
    def __init__(self, text, toks):
        self.text, self.toks, self.i = text, toks, 0

    # helpers
    def peek(self, k=0):
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else Tok("eof", "", len(self.text), len(self.text), None)

    def is_(self, v, k=0):
        t = self.peek(k)
        return t.t in ("p", "id") and t.v == v

    def eat(self, v):
        if self.is_(v):
            self.i += 1
            return True
        return False

    def need(self, v):
        if not self.eat(v):
            t = self.peek()
            raise ValueError("expected %r at %d, got %r" % (v, t.s, t.v))

    def src(self, a):
        """Source text from token index a to the current position, one line."""
        if self.i <= a:
            return ""
        return " ".join(self.text[self.toks[a].s:self.toks[self.i - 1].e].split())

    def skip_balanced(self):
        """Skip one token, or a whole bracketed group when on an opener."""
        pairs = {"{": "}", "(": ")", "[": "]"}
        t = self.peek()
        self.i += 1
        if t.t == "p" and t.v in pairs:
            depth = 1
            while depth and self.i < len(self.toks):
                u = self.toks[self.i]
                self.i += 1
                if u.t == "p":
                    if u.v in pairs:
                        depth += 1
                    elif u.v in pairs.values():
                        depth -= 1

    def skip_angle(self):
        depth = 0
        while self.i < len(self.toks):
            u = self.toks[self.i]
            if u.t == "p" and u.v == "<":
                depth += 1
            elif u.t == "p" and u.v == ">":
                depth -= 1
            elif u.t == "p" and u.v == "=>":
                pass
            self.i += 1
            if depth == 0:
                return
            if u.t == "p" and u.v in "{([":
                self.i -= 1
                self.skip_balanced()

    # types
    def tparams(self):
        out = []
        if not self.eat("<"):
            return out
        while not self.is_(">"):
            a = self.i
            name = self.peek().v
            self.i += 1
            if self.eat("extends"):
                self.union()
            if self.eat("="):
                self.union()
            out.append({"name": name, "src": self.src(a)})
            if not self.eat(","):
                break
        self.need(">")
        return out

    def type(self):
        a = self.i
        t = self.union()
        if self.is_("extends"):
            self.i += 1
            self.union()
            self.need("?")
            self.type()
            self.need(":")
            self.type()
            return {"k": "raw", "src": self.src(a)}
        return t

    def union(self):
        a = self.i
        self.eat("|")
        items = [self.inter()]
        while self.eat("|"):
            items.append(self.inter())
        return items[0] if len(items) == 1 else {"k": "union", "items": items, "src": self.src(a)}

    def inter(self):
        a = self.i
        self.eat("&")
        items = [self.postfix()]
        while self.eat("&"):
            items.append(self.postfix())
        return items[0] if len(items) == 1 else {"k": "inter", "items": items, "src": self.src(a)}

    def postfix(self):
        a = self.i
        t = self.primary()
        while self.is_("["):
            if self.is_("]", 1):
                self.i += 2
                t = {"k": "arr", "el": t, "src": self.src(a)}
            else:
                self.i += 1
                self.type()
                self.need("]")
                t = {"k": "raw", "src": self.src(a)}
        return t

    def params(self):
        out = []
        self.need("(")
        while not self.is_(")"):
            a = self.i
            self.eat("...")
            if self.is_("{") or self.is_("["):
                self.skip_balanced()
                name = "_"
            else:
                name = self.peek().v
                self.i += 1
            opt = self.eat("?")
            ty = None
            if self.eat(":"):
                ty = self.type()
            out.append({"name": name, "opt": opt, "type": ty, "rest": self.toks[a].v == "...",
                        "src": self.src(a)})
            if not self.eat(","):
                break
        self.need(")")
        return out

    def ret(self):
        """After `=>` or `:` of a function: a type, or a predicate `x is T`."""
        if self.peek().t == "id" and self.is_("is", 1):
            self.i += 2
        elif self.is_("asserts"):
            self.i += 1
            if self.peek().t == "id" and self.is_("is", 1):
                self.i += 2
            elif self.peek().t == "id" and not self.is_("is"):
                self.i += 1
        return self.type()

    def fn(self, a):
        tp = self.tparams()
        ps = self.params()
        self.need("=>")
        r = self.ret()
        return {"k": "fn", "tparams": tp, "params": ps, "ret": r, "src": self.src(a)}

    def is_mapped(self):
        k = 1
        if self.is_("readonly", k) or self.is_("+", k) or self.is_("-", k):
            k += 1 if self.is_("readonly", k) else 2
        return self.is_("[", k) and self.peek(k + 1).t == "id" and self.is_("in", k + 2)

    def primary(self):
        a = self.i
        t = self.peek()
        if t.t == "p" and t.v == "{":
            if self.is_mapped():
                self.skip_balanced()
                return {"k": "raw", "src": self.src(a)}
            return self.obj()
        if t.t == "p" and t.v == "(":
            j = self.i
            self.skip_balanced()
            is_fn = self.is_("=>")
            self.i = j
            if is_fn:
                return self.fn(a)
            self.i += 1
            inner = self.type()
            self.need(")")
            return {"k": "paren", "inner": inner, "src": self.src(a)}
        if t.t == "p" and t.v == "<":
            return self.fn(a)
        if t.t == "id" and t.v == "new" and self.is_("(", 1):
            self.i += 1
            return self.fn(a)
        if t.t == "id" and t.v == "abstract" and self.is_("new", 1):
            self.i += 2
            return self.fn(a)
        if t.t == "p" and t.v == "[":
            self.i += 1
            els = []
            while not self.is_("]"):
                self.eat("...")
                if self.peek().t == "id" and (self.is_("?", 1) or self.is_(":", 1)):
                    self.i += 1
                    self.eat("?")
                    self.need(":")
                els.append(self.type())
                self.eat("?")
                if not self.eat(","):
                    break
            self.need("]")
            return {"k": "tuple", "items": els, "src": self.src(a)}
        if t.t in ("str", "num", "tpl"):
            self.i += 1
            return {"k": "lit", "src": self.src(a)}
        if t.t == "p" and t.v == "-" and self.peek(1).t == "num":
            self.i += 2
            return {"k": "lit", "src": self.src(a)}
        if t.t == "id" and t.v in ("keyof", "readonly", "unique", "infer") :
            self.i += 1
            if t.v == "infer":
                self.i += 1
                if self.is_("extends") and not self.cond_follows():
                    self.i += 1
                    self.union()
                return {"k": "raw", "src": self.src(a)}
            self.postfix()
            return {"k": "raw", "src": self.src(a)}
        if t.t == "id" and t.v == "typeof":
            self.i += 1
            self.name_path()
            if self.is_("<"):
                self.skip_angle()
            return {"k": "raw", "src": self.src(a)}
        if t.t == "id":
            name = self.name_path()
            args = []
            if self.is_("<"):
                self.i += 1
                while not self.is_(">"):
                    args.append(self.type())
                    if not self.eat(","):
                        break
                self.need(">")
            k = "prim" if name in PRIMS and not args else "ref"
            return {"k": k, "name": name, "args": args, "src": self.src(a)}
        raise ValueError("type expected at %d, got %r" % (t.s, t.v))

    def cond_follows(self):
        """True when the `extends` here belongs to an enclosing conditional (is followed by ... `?` soon)."""
        depth = 0
        for k in range(self.i + 1, min(self.i + 60, len(self.toks))):
            u = self.toks[k]
            if u.t == "p":
                if u.v in "({[<":
                    depth += 1
                elif u.v in ")}]>":
                    depth -= 1
                    if depth < 0:
                        return False
                elif u.v == "?" and depth == 0:
                    return True
                elif u.v in (";", ",") and depth == 0:
                    return False
        return False

    def name_path(self):
        name = self.peek().v
        self.i += 1
        while self.is_(".") and self.peek(1).t == "id":
            name += "." + self.peek(1).v
            self.i += 2
        return name

    # object bodies
    def obj(self):
        a = self.i
        self.need("{")
        members = self.members()
        self.need("}")
        return {"k": "obj", "members": members, "src": self.src(a)}

    def members(self):
        out = []
        while not self.is_("}") and self.peek().t != "eof":
            m = self.member()
            if m:
                out.append(m)
            while self.eat(";") or self.eat(","):
                pass
        return out

    def member(self):
        a = self.i
        doc = self.peek().doc
        ro = False
        if self.is_("readonly") and not (self.is_(":", 1) or self.is_("?", 1) or self.is_("(", 1)):
            self.i += 1
            ro = True
        if self.is_("[") and self.peek(1).t == "id" and self.is_(":", 2):
            self.i += 3
            self.type()
            self.need("]")
            self.eat("?")
            self.need(":")
            ty = self.type()
            return {"name": "[" + "key" + "]", "opt": False, "type": ty, "doc": doc, "index": True, "src": self.src(a)}
        if self.is_("[") or (self.is_("new") and self.is_("(", 1)):
            self.skip_balanced() if self.is_("[") else None
            if self.is_("new"):
                self.i += 1
            if self.is_("?"):
                self.i += 1
            if self.is_("(") or self.is_("<"):
                self.tparams()
                self.params()
                if self.eat(":"):
                    self.ret()
            elif self.eat(":"):
                self.type()
            return None
        if self.is_("(") or self.is_("<"):
            tp = self.tparams()
            ps = self.params()
            r = self.ret() if self.eat(":") else None
            return {"name": "()", "opt": False, "type": {"k": "fn", "tparams": tp, "params": ps, "ret": r,
                                                           "src": self.src(a)}, "doc": doc, "call": True,
                    "src": self.src(a)}
        t = self.peek()
        name = t.v
        self.i += 1
        opt = self.eat("?")
        if self.is_("(") or self.is_("<"):
            tp = self.tparams()
            ps = self.params()
            r = self.ret() if self.eat(":") else {"k": "prim", "name": "any", "args": [], "src": "any"}
            return {"name": name, "opt": opt, "type": {"k": "fn", "tparams": tp, "params": ps, "ret": r,
                                                         "src": self.src(a)}, "doc": doc, "src": self.src(a)}
        if self.eat(":"):
            ty = self.type()
            return {"name": name, "opt": opt, "type": ty, "doc": doc, "ro": ro, "src": self.src(a)}
        return {"name": name, "opt": opt, "type": {"k": "prim", "name": "any", "args": [], "src": "any"},
                "doc": doc, "src": self.src(a)}


class Decls:
    """Every top-level type, interface and const of `declare module 'claude-code'`, by name."""

    def __init__(self, text):
        self.text = text
        start = text.index("\ndeclare module 'claude-code' {") + 1
        end = text.index("\ndeclare module 'claude-code/testing'")
        body = text[start:end]
        self.p = Parser(body, tokenize(body))
        self.p.i = 4  # declare module 'claude-code' {
        self.items = {}
        self.parse_body()

    def parse_body(self):
        p = self.p
        while p.peek().t != "eof":
            doc = p.peek().doc
            a = p.i
            while p.peek().t == "id" and p.peek().v in ("export", "declare"):
                p.i += 1
            kw = p.peek().v
            if kw == "type":
                p.i += 1
                name = p.peek().v
                p.i += 1
                tp = p.tparams()
                p.need("=")
                try:
                    ty = p.type()
                except ValueError:
                    ty = {"k": "raw", "src": "?"}
                    while not (p.is_(";") or p.peek().t == "eof"):
                        p.skip_balanced()
                p.eat(";")
                self.items[name] = {"kind": "type", "name": name, "tparams": tp, "type": ty, "doc": doc}
            elif kw == "interface":
                p.i += 1
                name = p.peek().v
                p.i += 1
                tp = p.tparams()
                ext = []
                if p.eat("extends"):
                    while True:
                        ext.append(p.postfix())
                        if not p.eat(","):
                            break
                body = p.obj()
                self.items[name] = {"kind": "interface", "name": name, "tparams": tp, "type": body,
                                    "extends": ext, "doc": doc}
            else:
                # const, function, import, global, namespace, class ...: skip to the end of the statement
                if kw == "}":
                    p.i += 1
                    continue
                p.i += 1
                while p.peek().t != "eof" and not p.is_(";"):
                    if p.is_("{"):
                        p.skip_balanced()
                        if p.peek().t == "p" and p.peek().v != ";":
                            if not (p.is_("=") or p.is_("|") or p.is_("&")):
                                break
                    else:
                        p.skip_balanced()
                p.eat(";")
            if p.i == a:
                p.i += 1

    def get(self, name):
        return self.items.get(name)

    def keyed(self, name):
        """Members of an object-literal type alias, by name (EngineEventOf, RenderPropsOf ...)."""
        d = self.items[name]
        return {m["name"].strip("'\""): m for m in d["type"]["members"] if not m.get("call")}


# ---------------------------------------------------------------- doc comments


def clean_doc(raw):
    if raw is None:
        return {"text": "", "tags": []}
    lines = []
    for ln in raw.split("\n"):
        ln = re.sub(r"^\s*\*? ?", "", ln, count=1) if ln.strip().startswith("*") else ln.strip()
        lines.append(ln.rstrip())
    text, tags, cur = [], [], None
    for ln in lines:
        m = re.match(r"@(\w+)\s*(.*)$", ln)
        if m:
            cur = [m.group(1), [m.group(2)]]
            tags.append(cur)
        elif cur is not None:
            cur[1].append(ln)
        else:
            text.append(ln)
    return {"text": "\n".join(text).strip(), "tags": [(t, "\n".join(b).strip()) for t, b in tags]}


def sentences(text, n=2, limit=320):
    flat = " ".join(re.sub(r"\n\s*\n.*", "", text.strip(), flags=re.S).split())
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z`'\"(])", flat)
    out = " ".join(parts[:n]).strip()
    if len(out) > limit:
        out = out[:limit].rsplit(" ", 1)[0].rstrip(",;:") + " ..."
    return out


def param_docs(doc):
    out = {}
    for tag, body in doc["tags"]:
        if tag == "param":
            m = re.match(r"(\w+)\s*(.*)$", body, re.S)
            if m:
                out[m.group(1)] = " ".join(m.group(2).split())
    return out


def tag_text(doc, name):
    for t, b in doc["tags"]:
        if t == name:
            return b
    return ""


def examples(doc):
    return [b for t, b in doc["tags"] if t == "example"]


# ---------------------------------------------------------------- shapes


def show(node, limit=90):
    """A type as one short line."""
    if node is None:
        return "void"
    k = node["k"]
    if k == "obj":
        names = []
        for m in node["members"][:3]:
            names.append(m["name"] + ("?" if m["opt"] else ""))
        more = ", ..." if len(node["members"]) > 3 else ""
        s = "{ " + ", ".join(names) + more + " }" if names else "{}"
        return s if len(node["src"]) > limit else node["src"]
    src = node.get("src", "")
    if len(src) <= limit:
        return src
    if k == "union":
        s = " | ".join(show(i, 40) for i in node["items"])
        return s if len(s) <= limit * 2 else s[:limit * 2].rsplit(" | ", 1)[0] + " | ..."
    if k == "fn":
        return "(%s) => %s" % (", ".join(sig_param(p) for p in node["params"]), show(node["ret"], 40))
    return src[:limit].rsplit(" ", 1)[0] + " ..."


def sig_param(p):
    return "%s%s%s: %s" % ("..." if p["rest"] else "", p["name"], "?" if p["opt"] else "", show(p["type"], 60))


def unwrap(node):
    while node and node["k"] == "paren":
        node = node["inner"]
    return node


class Shape:
    """Turns a type into a tree of entries {name, opt, type, doc, children} reading declared names."""

    def __init__(self, decls):
        self.d = decls

    def members_of(self, node, seen, depth):
        """Fields of a type if it has fields: list of member dicts, else None."""
        node = unwrap(node)
        if node is None:
            return None
        k = node["k"]
        if k == "obj":
            return [m for m in node["members"] if not m.get("call")]
        if k == "arr":
            return self.members_of(node["el"], seen, depth)
        if k == "inter":
            out, any_ = [], False
            for it in node["items"]:
                ms = self.members_of(it, seen, depth)
                if ms:
                    any_ = True
                    names = {m["name"] for m in out}
                    out += [m for m in ms if m["name"] not in names]
            return out if any_ else None
        if k == "union":
            parts = [self.members_of(it, seen, depth) for it in node["items"]]
            parts = [p for p in parts if p]
            if len(parts) == 1:
                return parts[0]
            if len(parts) == len(node["items"]) and parts:
                common = set.intersection(*[{m["name"] for m in p} for p in parts])
                return [m for m in parts[0] if m["name"] in common] or None
            return None
        if k == "ref":
            name = node["name"]
            if name in WRAP and node["args"]:
                return self.members_of(node["args"][0], seen, depth)
            d = self.d.get(name)
            if not d or name in seen:
                return None
            seen = seen | {name}
            if d["kind"] == "interface":
                out = []
                for e in d.get("extends", []):
                    out += self.members_of(e, seen, depth) or []
                names = {m["name"] for m in d["type"]["members"]}
                return [m for m in out if m["name"] not in names] + [m for m in d["type"]["members"] if not m.get("call")]
            if d["type"]["k"] == "raw" and self.d.get(name + "Fallback"):
                return self.members_of({"k": "ref", "name": name + "Fallback", "args": []}, seen, depth)
            return self.members_of(d["type"], seen, depth)
        return None

    def variants(self, node, seen):
        """Branches of a union that have fields of their own: list of (label, node), else None."""
        node = unwrap(node)
        if node is None:
            return None
        if node["k"] == "ref":
            if node["name"] in WRAP and node["args"]:
                return self.variants(node["args"][0], seen)
            d = self.d.get(node["name"])
            if d and d["kind"] == "type" and node["name"] not in seen:
                return self.variants(d["type"], seen | {node["name"]})
            return None
        if node["k"] == "union":
            out = []
            for it in node["items"]:
                it = unwrap(it)
                if it["k"] in ("obj", "inter") or (it["k"] == "ref" and self.members_of(it, seen, 0)):
                    out.append(it)
            return out if len(out) > 1 else None
        return None

    def entries(self, members, seen, depth):
        out = []
        for m in members:
            t = unwrap(m["type"])
            if m["opt"] and t and t["k"] == "prim" and t["name"] == "undefined":
                continue  # a variant's way of saying "this field is absent here"
            out.append(self.entry(m, seen, depth))
        return out

    def callable_of(self, ty):
        """A named type that is only call signatures (overloads): its first call, and how many there are."""
        if ty and ty["k"] == "ref":
            d = self.d.get(ty["name"])
            if d and d["kind"] == "type" and d["type"]["k"] == "obj":
                ms = d["type"]["members"]
                calls = [m for m in ms if m.get("call")]
                if calls and len(calls) == len(ms):
                    return calls[0]["type"], len(calls)
        return None, 0

    def entry(self, m, seen, depth):
        ty = unwrap(m["type"])
        fn, n_calls = self.callable_of(ty)
        if fn:
            ty = fn
        e = {"name": m["name"], "opt": m["opt"], "doc": m.get("doc"), "type": ty, "children": [],
             "call": bool(m.get("call")), "index": bool(m.get("index")), "calls": n_calls}
        if depth >= MAX_DEPTH:
            return e
        if ty and ty["k"] == "fn":
            e["children"] = self.fn_children(ty, seen, depth + 1)
            return e
        e["children"] = self.type_children(ty, seen, depth + 1)
        return e

    def type_children(self, ty, seen, depth):
        vs = self.variants(ty, seen)
        if vs:
            return [{"name": "one of", "opt": False, "doc": None, "type": None, "variant": True,
                     "children": [{"name": "variant " + str(i + 1), "opt": False, "doc": None, "variant": True,
                                   "type": v, "children": self.entries(self.members_of(v, seen, depth) or [],
                                                                       seen, depth)}
                                  for i, v in enumerate(vs)]}] if depth < MAX_DEPTH else []
        ms = self.members_of(ty, seen, depth)
        if not ms:
            return []
        if ty and ty["k"] == "ref":
            seen = seen | {ty["name"]}
        return self.entries(ms, seen, depth)

    def fn_children(self, fn, seen, depth):
        out = []
        for p in fn["params"]:
            ch = self.type_children(p["type"], seen, depth) if p["type"] and p["type"]["k"] != "fn" else []
            if p["type"] and p["type"]["k"] == "fn":
                ch = self.fn_children(p["type"], seen, depth + 1) if depth < MAX_DEPTH else []
            out.append({"name": p["name"], "opt": p["opt"], "doc": None, "type": p["type"], "children": ch,
                        "param": True, "rest": p["rest"]})
        ret = fn["ret"]
        if ret is not None:
            ch = self.type_children(ret, seen, depth)
            if ch or unwrap(ret)["k"] not in ("prim",):
                out.append({"name": "returns", "opt": False, "doc": None, "type": ret, "children": ch,
                            "returns": True})
        return out


# ---------------------------------------------------------------- snapshot


def flatten(prefix, entries, out, sep="."):
    for e in entries:
        if e.get("variant"):
            flatten(prefix, e["children"], out, sep)
            continue
        if e.get("call"):
            path = prefix + "()"
        elif e.get("returns"):
            path = prefix + ".return"
        else:
            path = prefix + sep + e["name"]
        label = show(e["type"], 140) if e["type"] else ""
        if e.get("param"):
            path = prefix + "(" + e["name"] + ")"
        out[path + ("?" if e["opt"] else "")] = label
        flatten(path, e["children"], out, sep)


def member_sig(name, m):
    """The full signature line of a `$` member or any member."""
    ty = unwrap(m["type"])
    if ty and ty["k"] == "fn":
        tp = ""
        if ty["tparams"]:
            tp = "<" + ", ".join(t["src"] for t in ty["tparams"]) + ">"
        return "%s%s%s(%s): %s" % (name, "?" if m["opt"] else "", tp, ", ".join(sig_param(p) for p in ty["params"]),
                                   show(ty["ret"], 90))
    return "%s%s: %s" % (name, "?" if m["opt"] else "", show(ty, 110))


def noun_members(decls):
    """{noun: [member dicts]} of CoreEngineInterface, read by the shared declaration parser."""
    d = decls.get("CoreEngineInterface")
    return {m["name"]: unwrap(m["type"]) for m in d["type"]["members"]}


def classic_inputs(decls, names):
    out = {}
    for n in names:
        d = decls.get(n + "HookInput")
        out[n] = d["type"] if d else None
    return out


def build(path):
    lines = cov.read(path)
    text = "\n".join(lines)
    ver = cov.version(lines)
    found = cov.extract(lines)
    decls = Decls(text)
    sh = Shape(decls)
    snap = {"claude_code_version": ver, "counts": {}, "items": {}}
    items = snap["items"]

    # nouns
    nm = noun_members(decls)
    flat = {}
    for noun in found["nouns"]:
        node = nm[noun]
        flat["$." + noun] = ""
        for m in node["members"]:
            mname = m["name"]
            ent = sh.entry(m, frozenset(), 1)
            base = "$.%s.%s" % (noun, mname)
            flat[base] = member_sig(mname, {"opt": m["opt"], "type": ent["type"]})
            flatten(base, ent["children"], flat)
    items["nouns"] = flat

    # events
    ev_in = decls.keyed("EngineEventOf")
    ev_out = decls.keyed("EngineResultOf")
    flat = {}
    for name in found["events"]:
        m = ev_in[name]
        flat["on(%s)" % name] = show(m["type"])
        for tag, key, mem in (("e", "e", m), ("result", "result", ev_out.get(name))):
            if not mem:
                continue
            ty = unwrap(mem["type"])
            flat["on(%s).%s" % (name, key)] = show(ty, 140)
            flatten("on(%s).%s" % (name, key), sh.type_children(ty, frozenset(), 1), flat)
    items["events"] = flat

    # classic events
    flat = {}
    for name, ty in classic_inputs(decls, found["classic"]).items():
        flat["on(classic.%s)" % name] = show(ty) if ty else ""
        if ty:
            flatten("on(classic.%s).e" % name, sh.type_children(ty, frozenset(), 1), flat)
    items["classic"] = flat

    # render sites
    rp = decls.keyed("RenderPropsOf")
    flat = {}
    for spot in found["spots"]:
        m = rp.get(spot)
        flat["ui.render(%s)" % spot] = ""
        if m:
            flatten("ui.render(%s).props" % spot, sh.type_children(unwrap(m["type"]), frozenset(), 1), flat)
    items["render_sites"] = flat

    # elements
    flat = {}
    el = decls.get("Elements")
    surfaces = {m["name"]: unwrap(m["type"]) for m in el["type"]["members"]}
    for surf, node in surfaces.items():
        for m in node["members"]:
            flat["%s.%s" % (surf, m["name"])] = ""
    seen_el = set()
    for node in surfaces.values():
        for m in node["members"]:
            if m["name"] in seen_el:
                continue
            seen_el.add(m["name"])
            ty = unwrap(m["type"])
            if ty["k"] == "ref" and ty["args"]:
                flatten("<%s>" % m["name"], sh.type_children(ty["args"][0], frozenset(), 1), flat)
    items["elements"] = flat

    snap["counts"] = {g: len(v) for g, v in items.items()}
    snap["names"] = {g: found[g] for g in cov.GROUPS}
    return snap


# ---------------------------------------------------------------- diff


def diff(old, new):
    """{'added': [...], 'removed': [...], 'changed': [(key, old, new)]} over every group."""
    out = {"added": [], "removed": [], "changed": []}
    for g in sorted(set(old.get("items", {})) | set(new["items"])):
        a, b = old.get("items", {}).get(g, {}), new["items"].get(g, {})
        for k in b:
            if k not in a:
                out["added"].append((g, k, b[k]))
            elif a[k] != b[k]:
                out["changed"].append((g, k, a[k], b[k]))
        for k in a:
            if k not in b:
                out["removed"].append((g, k, a[k]))
    return out


def trunc(s, n=160):
    s = s.replace("`", "'").replace("|", "\\|")
    return s if len(s) <= n else s[:n - 3] + "..."


ROOT_RE = re.compile(r"^(on\([^)]*\)|\$\.\w+(?:\.\w+)?|ui\.render\([^)]*\)|<[^>]*>|\w+\.\w+)")


def root_of(key):
    m = ROOT_RE.match(key)
    return m.group(1) if m else key


def collapse(rows):
    """Rows (group, key, sig) -> lines: a whole new or gone top-level item is one line, its entry count."""
    by = {}
    for r in rows:
        by.setdefault((r[0], root_of(r[1])), []).append(r)
    out = []
    for (g, root), rs in by.items():
        if any(r[1] == root for r in rs) and len(rs) > 1:
            out.append((g, root, "%d entries" % len(rs)))
        else:
            out += [(r[0], r[1], r[2]) for r in rs]
    return out


def diff_md(old, new, d):
    L = ["Claude Code changed its mod API: **%s** -> **%s**." % (old.get("claude_code_version", "?"),
                                                              new["claude_code_version"]), ""]
    added, removed = collapse(d["added"]), collapse(d["removed"])
    L.append("%d added, %d removed, %d changed (entries of the snapshot; a whole new or removed event, noun member or "
             "render site counts once below). The committed snapshot is docs/api-snapshot.json; regenerate it with "
             "`python3 tools/extract_api.py` and `python3 tools/gen_reference.py`, then check the demos that use the "
             "changed items." % (len(added), len(removed), len(d["changed"])))
    cap = 60
    for title, rows, fmt in (
            ("Added", added, lambda r: "- `%s` (%s): `%s`" % (r[1], r[0], trunc(r[2]))),
            ("Removed", removed, lambda r: "- `%s` (%s): was `%s`" % (r[1], r[0], trunc(r[2]))),
            ("Changed", d["changed"], lambda r: "- `%s` (%s): `%s` -> `%s`" % (r[1], r[0], trunc(r[2], 100),
                                                                              trunc(r[3], 100)))):
        if not rows:
            continue
        L += ["", "### %s (%d)" % (title, len(rows)), ""]
        L += [fmt(r) for r in rows[:cap]]
        if len(rows) > cap:
            L.append("- ... and %d more (see the job log)" % (len(rows) - cap))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type_file", nargs="?")
    ap.add_argument("--out", default=SNAPSHOT)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--diff-md")
    a = ap.parse_args()
    path = a.type_file or cov.find_type_file()
    new = build(path)
    print("Claude Code %s: %s" % (new["claude_code_version"],
                                  ", ".join("%d %s" % (v, g) for g, v in new["counts"].items())))
    if a.check:
        if not os.path.exists(a.out):
            print("no committed snapshot at %s" % a.out)
            return 1
        with open(a.out, encoding="utf-8") as f:
            old = json.load(f)
        d = diff(old, new)
        n = sum(len(v) for v in d.values())
        if not n and old.get("claude_code_version") == new["claude_code_version"]:
            print("api: unchanged")
            return 0
        md = diff_md(old, new, d)
        print(md)
        if a.diff_md:
            with open(a.diff_md, "w", encoding="utf-8") as f:
                f.write(md)
        return 1 if n else 0
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(new, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print("wrote %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
