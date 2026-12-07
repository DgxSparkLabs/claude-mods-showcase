#!/usr/bin/env python3
"""Turn results.json (written by verify.py) and settings-keys.json into RESULTS.md.

Run: python3 make_results.py   (offline; reads the two JSON files in this folder)
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("SR_TMP", "/tmp")
import verify  # for classify(); creating verify's run dir is harmless

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
K = json.load(open(os.path.join(HERE, "settings-keys.json")))
cases = {c["key"]: c for c in R["cases"]}


def short(c):
    return {"WORKS": "WORKS", "NO EFFECT": "NO EFFECT"}.get(c["verdict"], "CANNOT OBSERVE")


def cell(s, n=150):
    return str(s).replace("|", "\\|").replace("\n", " ")[:n]


def row(c):
    a = c["arms"]
    ctrl = "FILE" + (" / PROC" if "PROC" in a else "")
    ctl = "; ".join(f"{k}: {a[k]['evidence']}" for k in ("FILE", "PROC") if k in a)
    rb = c.get("mod_read_back")
    return (f"| `{c['key']}` | `{cell(json.dumps(c['patch']), 70)}` | **{short(c)}** | {cell(a['MOD']['evidence'], 160)} | {cell(ctl, 200)} | {cell(a['BASE']['evidence'], 100)} | {cell(json.dumps(rb), 40) if rb is not None else 'n/a'} | `python3 verify.py --only '{c['key']}'` |")


out = []
w = out.append
cnt = {"WORKS": 0, "NO EFFECT": 0, "CANNOT OBSERVE": 0}
for c in cases.values():
    cnt[short(c)] += 1
tested = len(cases)
top_covered = {c["key"].split(".")[0] for c in cases.values()}
rest = [k for k in K["keys"] if k["key"] not in top_covered]
cnt_rest = len(rest)
w("# Results: which settings can a plugin change through `settings.read`?\n")
w(f"- Claude Code version: **{R['claude_version']}**")
w(f"- Date: **{R['date']}** (model `haiku` for every session except the rows whose key is the model itself, which use the account default)")
w(f"- Keys: {len(K['keys'])} settings keys in the schema Claude Code points to (schemastore.org, `claude-code-settings.json`), plus the engine-only key `autoCompactWindow` and `env.*` variables. **{tested} behaviours were tested with real sessions**; {len(rest)} schema keys have no headless observable and are listed with the reason.")
w(f"- Tested: **{cnt['WORKS']} WORKS**, **{cnt['NO EFFECT']} NO EFFECT**, **{cnt['CANNOT OBSERVE']} CANNOT OBSERVE** (control arm or baseline made the test void). Untested: {cnt_rest} keys, all CANNOT OBSERVE with a reason.")
w("- The plugin type file (`index.d.ts`) types the result of `$.settings.read` as `Readonly<Record<string, unknown>>` and lists no keys, so the key list comes from the schema it names.\n")
w("## How to read a row\n")
w("Three sessions per row (four for env keys). **BASE** has no patch: the effect must be absent. **MOD** loads this plugin, whose `settings.read` hook returns `{ value: { ...r.value, ...patch } }` with the patch fixed at module load (the legal shape, DESIGN 7.0). **FILE** puts the same value in the session's own user `settings.json` (a throwaway config dir): the control that proves the observation can see the effect. **PROC** (env keys) sets a real process variable. The observation is read from what the mod cannot fake: the stream-json `init` line, tool results, the model's reply, a file a command wrote, or the engine's own `$.session.usage` numbers. `mod read-back` is what `$.settings.read()` showed inside the mod: it shows the hook ran, and it is NOT proof of effect.\n")
w("- **WORKS**: MOD shows the effect.  **NO EFFECT**: a control shows the effect, MOD does not.  **CANNOT OBSERVE**: no headless observable, the baseline already matched, or no control arm showed the effect either.\n")

key3 = ["autoCompactEnabled", "autoCompactWindow", "env.CLAUDE_CODE_AUTO_COMPACT_WINDOW", "env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", "env.DISABLE_AUTO_COMPACT", "fires: window 100000", "fires: pct 50", "fires: autoCompactEnabled false"]
w("## What a plugin can and cannot change (read from the rows below)\n")
works = [c["key"] for c in R["cases"] if short(c) == "WORKS"]
noeff = [c["key"] for c in R["cases"] if short(c) == "NO EFFECT"]
w("- **WORKS** (the engine used the plugin's patch, same as the same value in a settings file): " + ", ".join(f"`{k}`" for k in works) + ".")
w("- **NO EFFECT** (the hook ran and `$.settings.read()` inside the mod shows the patch, yet the engine behaved as if it was absent, while the same value in the user settings file took effect): " + ", ".join(f"`{k}`" for k in noeff) + ".")
w("- Observed pattern, not proven: the keys that work are read late (skills, tools, plugins, hooks, output style, system prompt text); the keys that do not work are read at startup (model, env, permissions, MCP servers, compaction). A cause is not shown by these runs.")
w("- Rows are one session per arm, one patched value. A different value or version can differ.\n")
w("## Compaction rows (the design's claim: a plugin patch does not move window, auto-compaction or threshold)\n")
hdr = "| Key | Patched value | Verdict | MOD: what the engine showed | Control arms | BASE | mod read-back | Rerun |\n|---|---|---|---|---|---|---|---|"
w(hdr)
for k in key3:
    if k in cases:
        w(row(cases[k]))
w("")
w("## All tested behaviours\n")
w(hdr)
for g in ("compaction", "firing", "init line", "tool behaviour", "mcp", "other"):
    sel = [c for c in R["cases"] if c["group"] == g]
    if sel:
        w(f"| **group: {g}** | | | | | | | |")
        for c in sel:
            w(row(c))
w("")
w("## Notes per row\n")
for c in R["cases"]:
    if c.get("note"):
        w(f"- `{c['key']}`: {c['note']}")
w("- `env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`: the breakdown's threshold number ignores the percent in EVERY arm (real process variable included), so that number cannot show it. The firing row `fires: pct 50` is the observation that does: FILE and PROC compact at about 50k tokens, BASE and MOD do not.")
w("")
w("## Schema keys with no headless observable (CANNOT OBSERVE)\n")
w("Each reason is a class, not a guess per key: if a reader finds a headless reading for one of these, add a case to `verify.py` and rerun.\n")
w("| Key | Type | CANNOT OBSERVE because | What the schema says |\n|---|---|---|---|")
for k in rest:
    w(f"| `{k['key']}` | {k['type']} | {verify.classify(k['key'], k['description'])} | {cell(k['description'], 110)} |")
w("")
w("## Raw evidence\n")
w("`results.json` holds, per row and arm, the command line, the observation and the session folder (stream-json output in `out.jsonl`, the mod's log in `log/`). Session folders live in the run directory `" + R["run_dir"] + "` on the machine that ran it; they are not committed.\n")
open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(out) + "\n")
print("wrote RESULTS.md", cnt, len(rest))
import table; table.update_readme()
