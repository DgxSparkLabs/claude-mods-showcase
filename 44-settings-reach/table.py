#!/usr/bin/env python3
"""One table, three places: the live screen (verify.py --live), README.md and RESULTS.md all read results.json through this file.

Columns: setting | what the mod wrote | what the mod read back | what Claude Code used (plain) | (with the mod) | same value in settings.json | verdict.
Run `python3 table.py` to rewrite the table in README.md from results.json (make_results.py does it too).
"""
import ast, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = ["setting", "mod wrote", "mod read back", "used: plain", "used: with mod", "in settings.json", "verdict"]
W = [30, 15, 15, 15, 15, 16]
GREEN, RED, GREY, BOLD, DIM, OFF = "\033[32m", "\033[31m", "\033[90m", "\033[1m", "\033[2m", "\033[0m"
VERDICT = {"WORKS": ("✅ WORKS", "✅ works", GREEN), "NO EFFECT": ("❌ IGNORED", "❌ ignored", RED), "CANNOT OBSERVE": ("➖ CAN'T SEE", "➖ can't see", GREY)}
COMPACT = ("autoCompact", "env.CLAUDE_CODE_AUTO", "env.CLAUDE_AUTOCOMPACT", "env.DISABLE_AUTO_COMPACT", "fires:")


def kind(c):
    return "WORKS" if c["verdict"] == "WORKS" else "NO EFFECT" if c["verdict"] == "NO EFFECT" else "CANNOT OBSERVE"


def cut(s, n):
    s = str(s).replace("claude-", "")
    return s if len(s) <= n else s[:n - 1] + "…"


def val(v):
    """A patch or read-back value, shortened: one-key dicts and one-item lists show their inside."""
    while True:
        if isinstance(v, dict) and len(v) == 1:
            v = next(iter(v.values()))
        elif isinstance(v, list) and len(v) == 1:
            v = v[0]
        else:
            break
    if v is None:
        return "(not read)"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return f"{v:,}"
    if isinstance(v, (dict, list)):
        return "{…}"
    s = str(v)
    return "a path" if s.startswith(("/", "<w>")) else s


def used(key, ev):
    """The plain value a session showed, from the evidence line of one arm."""
    m = re.search(r"session\.compact events = (\d+)", ev)
    if m:
        return "compacted" if m.group(1) != "0" else "no compaction"
    if ev.startswith("session failed"):
        return "session failed"
    m = re.match(r"file (\S+) (exists|absent)", ev)
    if m:
        return ("file made" if key == "permissions.allow" else "hook ran") if m.group(2) == "exists" else ("no file" if key == "permissions.allow" else "no hook run")
    m = re.match(r"session started: (\w+)", ev)
    if m:
        return "started" if m.group(1) == "True" else "refused"
    if ev.startswith("rc "):
        return "ran, said ok" if "'ok'" in ev else "ran"
    if "memory_paths" in ev:
        return "none" if "null" in ev else "a path" if '"auto"' in ev else "?"
    m = re.search(r"mentions Explore: (\w+)", ev)
    if m:
        return "agent seen" if m.group(1) == "True" else "no agent seen"
    m = re.search(r"has Workflow: (\w+)", ev)
    if m:
        return "has Workflow" if m.group(1) == "True" else "no Workflow"
    m = re.search(r"prompt tokens used = (\d+)", ev)
    if m:
        return f"{int(m.group(1)):,} tokens"
    m = re.search(r"thinkingTokens = \[(\d+)", ev)
    if m:
        return f"{m.group(1)} think tok"
    m = re.search(r"= (\d+) skills", ev) or re.search(r'"(\d+) skills', ev)
    if m:
        return f"{m.group(1)} skills"
    m = re.search(r"mcp_servers(?: names)? = (\[.*\])$", ev)
    if m:
        names = ast.literal_eval(m.group(1))
        return ("probe present" if "probe" in names else "probe absent") if "names" in ev else f"{len(names)} connectors"
    m = re.search(r"init\.plugins = (\[.*\])$", ev)
    if m:
        return f"{len(ast.literal_eval(m.group(1)))} plugins"
    m = re.search(r"Bash tool_result (\(error\) )?= (.*)$", ev)
    if m:
        t = ast.literal_eval(m.group(2)) if m.group(2)[:1] in "'\"" else m.group(2)
        if m.group(1):
            return "denied"
        if "Signed-by" in t:
            return "signed commit"
        if t.startswith("[master") or t.startswith("Add"):
            return "plain commit"
        return t or "(empty)"
    m = re.search(r"reply = ('.*')$", ev)
    if m:
        t = ast.literal_eval(m.group(1))
        return t or "(empty)"
    m = re.search(r"(?:breakdown \w+|init\.\w+) = (.*?)(?: \(source|$)", ev)
    if m:
        v = m.group(1)
        if v in ("True", "False"):
            return "on" if v == "True" else "off"
        v = v.strip('"')
        if re.fullmatch(r"\d+", v):
            return f"{int(v):,}"
        if v.startswith("["):
            return "none" if v == "[]" else cut(", ".join(ast.literal_eval(v)), 15)
        return v
    return cut(ev, 15)


def name(k):
    return k if len(k) <= W[0] else k[:17] + "…" + k[-12:]


def cells(c):
    a = c["arms"]
    return [c["key"]] + [cut(x, 15) for x in (val(c["patch"]), val(c.get("mod_read_back")), used(c["key"], a["BASE"]["evidence"]), used(c["key"], a["MOD"]["evidence"]), used(c["key"], a["FILE"]["evidence"]))]


def live_header(version, when, n):
    h = f"{BOLD}Can a mod change what Claude Code does? Every testable setting, live ({n} settings){OFF}\n"
    h += f"{DIM}Started {when}, Claude Code {version.split()[0]}, model haiku. Each row = 3 or 4 real `claude -p` sessions, 3 rows at a time.{OFF}\n"
    h += f"{DIM}plain = no patch | with mod = the mod patches it | in settings.json = same value in the settings file (the control){OFF}\n\n"
    return h + "    " + " | ".join(HEAD[i].ljust(W[i]) for i in range(6)) + " | verdict\n" + "    " + "-+-".join("-" * w for w in W) + "-+-" + "-" * 12


def live_row(i, n, c):
    cs = cells(c)
    cs[0] = name(cs[0])
    label, _, col = VERDICT[kind(c)]
    cs[4] = (col if kind(c) != "CANNOT OBSERVE" else "") + cut(cs[4], W[4]).ljust(W[4]) + (OFF if kind(c) != "CANNOT OBSERVE" else "")
    parts = [cs[j].ljust(W[j]) if j != 4 else cs[j] for j in range(6)]
    parts[1] = BOLD + parts[1] + OFF
    return f"{i:>2}  " + " | ".join(parts) + f" | {col}{label}{OFF}"


def counts(cases):
    n = {"WORKS": 0, "NO EFFECT": 0, "CANNOT OBSERVE": 0}
    for c in cases:
        n[kind(c)] += 1
    return n


def summary_line(cases):
    n = counts(cases)
    return f"{len(cases)} settings tested: {n['WORKS']} work, {n['NO EFFECT']} ignored, {n['CANNOT OBSERVE']} can't see (a headless session can't show them)."


def md_table(cases):
    order = {"WORKS": 0, "NO EFFECT": 1, "CANNOT OBSERVE": 2}
    rows = ["| setting | the mod wrote | the mod read back | Claude Code used (plain) | Claude Code used (with the mod) | same value in `settings.json` | verdict |", "|---|---|---|---|---|---|---|"]
    for c in sorted(cases, key=lambda c: order[kind(c)]):
        cs = [x.replace("|", "\\|") for x in cells(c)]
        key = f"`{c['key']}`"
        if c["key"].startswith(COMPACT):
            key = f"**{key}**"
        rows.append(f"| {key} | `{cs[1]}` | `{cs[2]}` | `{cs[3]}` | `{cs[4]}` | `{cs[5]}` | {VERDICT[kind(c)][1]} |")
    return "\n".join(rows)


def readme_block(R):
    cs = R["cases"]
    return (f"{summary_line(cs)} Run with Claude Code {R['claude_version'].split()[0]} on {R['date']}, model Haiku. Works first, then ignored, then can't see. Bold rows are the compaction settings. "
            f"\"Plain\" is no patch, \"with the mod\" is the mod's patch, and \"settings.json\" is the same value written in the user settings file (the control: it shows the setting can take effect).\n\n" + md_table(cs))


def update_readme():
    R = json.load(open(os.path.join(HERE, "results.json")))
    p = os.path.join(HERE, "README.md")
    s = open(p).read()
    new = re.sub(r"(<!-- table:start -->\n)(?:.*?\n)?(<!-- table:end -->)", lambda m: m.group(1) + readme_block(R) + "\n" + m.group(2), s, flags=re.S)
    open(p, "w").write(new)
    return new != s


if __name__ == "__main__":
    print("README table updated" if update_readme() else "README table already current")
