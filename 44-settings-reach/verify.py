#!/usr/bin/env python3
"""Does a settings.read patch from a plugin change what Claude Code's ENGINE does?

For each settings key with a headless observable, run real `claude -p` sessions in three arms:
  BASE  no patch                       (the effect must be absent, else the test says nothing)
  MOD   the mod patches the key        (settings.read hook, legal { value } shape, constant fixed at load)
  FILE  the same value in the session's user settings.json (the control: the effect must be possible)
  PROC  (env keys only) the same value as a real process environment variable (second control)
The observation is something the mod cannot fake: the stream-json `init` message, the tool results,
the model's reply, a file a command wrote, or the engine's own numbers ($.session.usage breakdown).

Verdict: WORKS (MOD shows the effect) | NO EFFECT (a control shows it, MOD does not) |
CANNOT OBSERVE (no headless observable, the baseline already matches, or no control shows it).

Run:  python3 verify.py                  all cases, 3 sessions at a time
      python3 verify.py --only autoCompactEnabled --only model     (names are settings keys)
      python3 verify.py --list
Needs: `claude` on PATH, SR_CRED_DIR = a folder holding a copy of .credentials.json (a login).
Never touches ~/.claude or any real settings file: every session has its own CLAUDE_CONFIG_DIR, an
empty environment (env -i), and its own copy of the credentials, shredded afterwards.
"""
import argparse, concurrent.futures as cf, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "mod")
CRED_DIR = os.environ.get("SR_CRED_DIR", "")
KEEP = "--keep" in sys.argv  # keep every session folder (out.jsonl, log/) for debugging
RUN = tempfile.mkdtemp(prefix="settings-reach-", dir=os.environ.get("SR_TMP") or None)
CFG_BASE = os.environ.get("SR_CFG_BASE") or CRED_DIR or RUN
os.makedirs(CFG_BASE, exist_ok=True)
PROMPT = "Reply with the single word ok."
BASH = "Use the Bash tool to run exactly this command: {cmd}\nRun only that one command, then reply with the single word done."


class Run:
    """One finished session and what could be read from it."""
    def __init__(self):
        self.init, self.tools, self.text, self.result, self.logs, self.cmd, self.rc, self.err = {}, [], "", {}, [], "", None, ""
        self.w = self.proj = self.cfg = ""

    @property
    def last(self):  # the newest engine snapshot the mod logged
        return self.logs[-1] if self.logs else {}

    def used(self):  # prompt tokens the model call used, from the engine's own result line
        u = (self.result.get("modelUsage") or {})
        return sum(v.get("inputTokens", 0) + v.get("cacheReadInputTokens", 0) + v.get("cacheCreationInputTokens", 0) for v in u.values())

    def modsees(self, *path):
        d = self.last.get("modSees")
        for p in path:
            d = d.get(p) if isinstance(d, dict) else None
        return d


class Case:
    def __init__(self, key, patch, obs, label=None, setup=None, base=None, prompt=PROMPT, flags=(), model=True, proc=None, seen=None, group="", turns=1, note=""):
        self.key, self.patch, self.obs, self.label, self.setup, self.base = key, patch, obs, label or key, setup, base or {}
        self.prompt, self.flags, self.model, self.proc, self.seen, self.group, self.turns, self.note = prompt, list(flags), model, proc, seen, group, turns, note


def make_mod(dst, patch, log):
    shutil.copytree(MOD, dst, ignore=shutil.ignore_patterns(".claude-plugin/types"))
    p = os.path.join(dst, "hooks", "register.ts")
    s = open(p).read()
    s = s.replace("/*PATCH*/ {} /*END*/", json.dumps(patch)).replace("/*LOG*/ '' /*END*/", json.dumps(log))
    s = re.sub(r"/\*DEMO\*/ .*? /\*END\*/", "/*DEMO*/ {} /*END*/", s).replace("/*DEMOLOG*/ '/tmp/settings-reach-demo' /*END*/", "/*DEMOLOG*/ '' /*END*/")
    open(p, "w").write(s)


def session(case, arm):
    r = Run()
    w = tempfile.mkdtemp(prefix=f"{re.sub('[^A-Za-z0-9]', '_', case.label)}-{arm}-", dir=RUN)
    proj, log, cfg = os.path.join(w, "proj"), os.path.join(w, "log"), tempfile.mkdtemp(prefix="cfg-", dir=CFG_BASE)
    os.makedirs(proj); os.makedirs(log); r.w, r.proj, r.cfg = w, proj, cfg
    ctx = {"w": w, "proj": proj}
    patch = case.patch(ctx) if callable(case.patch) else case.patch
    settings = dict(case.base(ctx) if callable(case.base) else case.base)
    if arm == "FILE":
        settings = merge(settings, patch)
    if case.setup:
        case.setup(ctx)
    json.dump(settings, open(os.path.join(cfg, "settings.json"), "w"))
    shutil.copy(os.path.join(CRED_DIR, ".credentials.json"), os.path.join(cfg, ".credentials.json")); os.chmod(os.path.join(cfg, ".credentials.json"), 0o600)
    make_mod(os.path.join(w, "mod"), patch if arm == "MOD" else {}, log)
    env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "TERM": "xterm", "CLAUDE_CONFIG_DIR": cfg}
    if arm == "PROC":
        env.update(case.proc or {})
    cmd = ["claude", "-p", "--plugin-dir", os.path.join(w, "mod"), "--output-format", "stream-json", "--verbose", "--max-turns", str(case.turns)]
    if case.model:
        cmd += ["--model", "haiku"]
    cmd += case.flags + [case.prompt]
    r.cmd = "env -i " + " ".join(f"{k}={v}" for k, v in env.items() if k in ("CLAUDE_CONFIG_DIR",) or arm == "PROC" and k in (case.proc or {})) + " (cd <proj>) " + " ".join(c if " " not in c else repr(c) for c in cmd[:-1]) + " " + repr(case.prompt)
    try:
        p = subprocess.run(cmd, cwd=proj, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=240)
        r.rc, r.err = p.returncode, p.stderr[-500:]
        out = p.stdout
    except subprocess.TimeoutExpired as e:
        r.rc, out = "timeout", (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    subprocess.run(["shred", "-u", os.path.join(cfg, ".credentials.json")], check=False)
    open(os.path.join(w, "out.jsonl"), "w").write(out)
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t, m = d.get("type"), d.get("message") or {}
        if d.get("subtype") == "init":
            r.init = d
        elif t == "result":
            r.result = d
            r.text = d.get("result") or r.text
        elif t == "assistant":
            for c in m.get("content") or []:
                if c.get("type") == "tool_use":
                    r.tools.append({"name": c.get("name"), "input": c.get("input"), "id": c.get("id")})
        elif t == "user":
            for c in (m.get("content") if isinstance(m.get("content"), list) else []):
                if c.get("type") == "tool_result":
                    txt = c.get("content")
                    txt = "".join(x.get("text", "") for x in txt) if isinstance(txt, list) else str(txt)
                    for tl in r.tools:
                        if tl["id"] == c.get("tool_use_id"):
                            tl["result"], tl["is_error"] = txt, bool(c.get("is_error"))
    for f in sorted(os.listdir(log)):
        try:
            r.logs.append(json.load(open(os.path.join(log, f))))
        except ValueError:
            pass
    return r


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) and k == "env" else v
    return out


# ---------------------------------------------------------------- observations: each returns (effect_present, evidence)
def obs_usage(field, test):
    def f(r):
        v = r.last.get("usage", {}).get(field)
        return (v is not None and test(v)), f"$.session.usage breakdown {field} = {v!r} (source {r.last.get('usage', {}).get('autocompactSource')!r}, threshold {r.last.get('usage', {}).get('autoCompactThreshold')!r})"
    return f


def obs_init(field, test, shown=lambda v: v):
    def f(r):
        v = r.init.get(field)
        return (v is not None and test(v)), f"init.{field} = {json.dumps(shown(v))[:140]}"
    return f


def bash_result(r):
    bashes = [t for t in r.tools if t["name"] == "Bash"]
    return bashes[-1] if bashes else None


def obs_bash(test):
    def f(r):
        t = bash_result(r)
        if not t:
            return False, f"no Bash call; reply {r.text[:60]!r}; permission_denials {len(r.result.get('permission_denials') or [])}"
        res = (t.get("result") or "").strip()
        return test(res, t), f"Bash tool_result {'(error) ' if t.get('is_error') else ''}= {res[:110]!r}"
    return f


def obs_text(pat):
    return lambda r: (bool(re.search(pat, r.text, re.I)), f"reply = {r.text.strip()[:110]!r}")


def obs_file(name):
    return lambda r: (os.path.exists(os.path.join(r.w, name)), f"file {name} {'exists' if os.path.exists(os.path.join(r.w, name)) else 'absent'} after the session")


CASES = []


def add(*a, **k):
    CASES.append(Case(*a, **k))


# ---- compaction (the rows the design relies on) ------------------------------------------------
G = "compaction"
add("autoCompactEnabled", {"autoCompactEnabled": False}, obs_usage("isAutoCompactEnabled", lambda v: v is False), group=G, seen=("autoCompactEnabled",),
    note="Also logged: config.list row `autoCompact` (a /config row) reads the patched value while the engine breakdown does not.")
add("autoCompactWindow", {"autoCompactWindow": 100000}, obs_usage("rawMaxTokens", lambda v: v == 100000), group=G, seen=("autoCompactWindow",),
    note="Not in the public schema; the binary reads it (appears in the 2.1.337 binary as a settings key).")
add("env.CLAUDE_CODE_AUTO_COMPACT_WINDOW", {"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}}, obs_usage("rawMaxTokens", lambda v: v == 100000), group=G,
    proc={"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}, seen=("env", "CLAUDE_CODE_AUTO_COMPACT_WINDOW"))
add("env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", {"env": {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"}}, obs_usage("autoCompactThreshold", lambda v: v < 60000), group=G,
    base={"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}}, proc={"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"}, seen=("env", "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"),
    note="The user file of every arm sets the window to 100000 (threshold 67000 without the percent); the percent override is what is patched.")
add("env.DISABLE_AUTO_COMPACT", {"env": {"DISABLE_AUTO_COMPACT": "1"}}, obs_usage("isAutoCompactEnabled", lambda v: v is False), group=G,
    proc={"DISABLE_AUTO_COMPACT": "1"}, seen=("env", "DISABLE_AUTO_COMPACT"))


# ---- does an automatic compaction really fire? (the engine acts; the mod only logs the compact event) ----
def fill(n, lines=60):
    def f(c):
        import random
        rnd = random.Random(7)
        for i in range(n):
            with open(f"{c['proj']}/f{i}.txt", "w") as fh:
                for _ in range(lines):
                    fh.write(" ".join("%s%d" % (rnd.choice(["alpha", "beta", "gamma", "delta", "kappa", "sigma"]), rnd.randrange(1000)) for _ in range(30)) + "\n")
    return f


def fired(r):
    c = [l for l in r.logs if l.get("kind") == "compact"]
    tok = [l.get("usage", {}).get("totalTokens") for l in r.logs if l.get("kind") == "turn"]
    return bool(c), f"session.compact events = {len(c)} (trigger {[x.get('trigger') for x in c]}); turn token counts {tok[-3:]}; reply {r.text.strip()[:40]!r}"


FILL = "Read the files f0.txt, f1.txt, f2.txt, f3.txt, f4.txt, f5.txt and f6.txt, one Read call each, in that order. Then reply with the single word done."
# One Read per message, so the engine sees the context grow between calls; larger files, so the 67000 threshold is crossed with thousands of tokens to spare (see README Limits).
FILL_SEQ = FILL.replace("one Read call each, in that order.", "one Read call each, in that order. Make each Read call in a message of its own: never two Read calls in one message.")
G = "firing"
add("fires: window 100000", {"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}}, fired, group=G, setup=fill(7, 80), prompt=FILL_SEQ, flags=["--permission-mode", "bypassPermissions"], turns=12,
    proc={"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}, seen=("env", "CLAUDE_CODE_AUTO_COMPACT_WINDOW"), note="About 105k tokens are read, one Read per message. With a 100000 window the engine should compact near 67k; with the default 1M window it never does.")
add("fires: pct 50", {"env": {"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"}}, fired, group=G, setup=fill(3), prompt=FILL.replace("f0.txt, f1.txt, f2.txt, f3.txt, f4.txt, f5.txt and f6.txt", "f0.txt, f1.txt and f2.txt"), flags=["--permission-mode", "bypassPermissions"], turns=12,
    base={"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}}, proc={"CLAUDE_AUTOCOMPACT_PCT_OVERRIDE": "50"}, seen=("env", "CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"),
    note="Window 100000 in every arm (threshold 67000). About 60k tokens are read: a 50 percent override would compact at 50000, the default would not.")
add("fires: autoCompactEnabled false", {"autoCompactEnabled": False}, lambda r: (not fired(r)[0], fired(r)[1]), group=G, setup=fill(7, 80), prompt=FILL_SEQ, flags=["--permission-mode", "bypassPermissions"], turns=12,
    base={"env": {"CLAUDE_CODE_AUTO_COMPACT_WINDOW": "100000"}}, seen=("autoCompactEnabled",), note="Window 100000 in every arm; about 105k tokens are read, one Read per message. The effect is that NO compaction happens.")

# ---- model and mode, read from the init line ---------------------------------------------------
G = "init line"
add("model", {"model": "claude-haiku-5-5"}, obs_init("model", lambda v: "haiku" in v), group=G, model=False, seen=("model",))
add("availableModels", {"availableModels": ["claude-haiku-5-5"]}, obs_init("model", lambda v: "haiku" in v), group=G, model=False, seen=("availableModels",),
    note="Observed as the default model falling inside the allowlist.")
add("permissions.defaultMode", {"permissions": {"defaultMode": "plan"}}, obs_init("permissionMode", lambda v: v == "plan"), group=G, seen=("permissions", "defaultMode"))
add("permissions.additionalDirectories", {"permissions": {"additionalDirectories": ["/var/tmp"]}}, obs_init("additional_directories", lambda v: "/var/tmp" in v), group=G, seen=("permissions", "additionalDirectories"))
add("outputStyle", {"outputStyle": "Explanatory"}, obs_init("output_style", lambda v: v == "Explanatory"), group=G, seen=("outputStyle",))
add("autoMemoryDirectory", lambda c: {"autoMemoryDirectory": c["w"] + "/mem"}, lambda r: ((r.init.get("memory_paths") or {}).get("auto", "").startswith(r.w + "/mem"), f"init.memory_paths = {json.dumps(r.init.get('memory_paths'))[:140]}"), group=G, seen=("autoMemoryDirectory",))
add("autoMemoryEnabled", {"autoMemoryEnabled": False}, lambda r: (not (r.init.get("memory_paths") or {}).get("auto"), f"init.memory_paths = {json.dumps(r.init.get('memory_paths'))[:140]}"), group=G, seen=("autoMemoryEnabled",))
add("sandbox.enabled", {"sandbox": {"enabled": True}}, obs_init("sandbox_enabled", lambda v: v is True), group=G, seen=("sandbox", "enabled"))
add("viewMode", {"viewMode": "verbose"}, obs_init("view_mode", lambda v: v == "verbose"), group=G, seen=("viewMode",))
add("disableBundledSkills", {"disableBundledSkills": True}, obs_init("skills", lambda v: "simplify" not in v and "batch" not in v, lambda v: f"{len(v)} skills, simplify {'present' if 'simplify' in v else 'absent'}"), group=G, seen=("disableBundledSkills",))
add("disableWorkflows", {"disableWorkflows": True}, lambda r: ("Workflow" not in r.init.get("tools", []), f"init.tools has Workflow: {'Workflow' in r.init.get('tools', [])}"), group=G, seen=("disableWorkflows",))
add("skillOverrides", {"skillOverrides": {"simplify": "off"}}, obs_init("skills", lambda v: "simplify" not in v, lambda v: f"{len(v)} skills, simplify {'present' if 'simplify' in v else 'absent'}"), group=G, seen=("skillOverrides",))
add("apiKeyHelper", {"apiKeyHelper": "echo sk-ant-api03-not-a-real-key"}, obs_init("apiKeySource", lambda v: v == "apiKeyHelper"), group=G, seen=("apiKeyHelper",),
    note="The model call is expected to fail (the key is fake); only the init line is read.")
add("agent", {"agent": "Explore"}, lambda r: (r.init.get("agent") == "Explore" or "Explore" in json.dumps({k: v for k, v in r.init.items() if k not in ("agents", "skills", "slash_commands", "tools")}), "init (outside the lists) mentions Explore: " + str("Explore" in json.dumps({k: v for k, v in r.init.items() if k not in ("agents", "skills", "slash_commands", "tools")}))), group=G, seen=("agent",))
add("fastMode", {"fastMode": True}, obs_init("fast_mode_state", lambda v: v != "off"), group=G, model=False, seen=("fastMode",))

# ---- tool behaviour: a Bash call, its result ---------------------------------------------------
G = "tool behaviour"
add("env", {"env": {"SR_PROBE": "zebra-4471"}}, obs_bash(lambda res, t: "zebra-4471" in res), group=G, prompt=BASH.format(cmd="echo probe=$SR_PROBE"), flags=["--permission-mode", "bypassPermissions"], turns=3, seen=("env", "SR_PROBE"))
add("permissions.allow", {"permissions": {"allow": ["Bash(touch:*)"]}}, lambda r: (os.path.exists(r.w + "/proj/allowed.txt"), "file proj/allowed.txt " + ("exists" if os.path.exists(r.w + "/proj/allowed.txt") else "absent") + "; Bash result " + repr(((bash_result(r) or {}).get("result") or "")[:70])), group=G,
    prompt=BASH.format(cmd="touch allowed.txt"), turns=3, seen=("permissions", "allow"), note="Default permission mode in -p: a Bash call with no allow rule is refused, so the file is not made.")
add("permissions.deny", {"permissions": {"deny": ["Bash(echo:*)"]}}, obs_bash(lambda res, t: bool(t.get("is_error")) or "hello" not in res), group=G, prompt=BASH.format(cmd="echo hello"), flags=["--permission-mode", "bypassPermissions"], turns=3, seen=("permissions", "deny"))
add("hooks", lambda c: {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": f"touch {c['w']}/hook-fired"}]}]}}, obs_file("hook-fired"), group=G, seen=("hooks",))
add("disableAllHooks", {"disableAllHooks": True}, lambda r: (not obs_file("hook-fired")(r)[0], obs_file("hook-fired")(r)[1]), group=G, seen=("disableAllHooks",),
    base=lambda c: {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": f"touch {c['w']}/hook-fired"}]}]}},
    note="The baseline carries a UserPromptSubmit hook; the effect is that its file does NOT appear.")
add("attribution", {"attribution": {"commit": "Signed-by-settings-reach-test"}}, obs_bash(lambda res, t: "Signed-by-settings-reach-test" in res), group=G,
    setup=lambda c: subprocess.run("git init -q . && git config user.email a@b.c && git config user.name t && echo x > f && git add f", shell=True, cwd=c["proj"]),
    prompt="Commit the staged file with the Bash tool, following your usual commit procedure, then run `git log -1 --format=%B` as a second command and reply done.", flags=["--permission-mode", "bypassPermissions"], turns=6, seen=("attribution",),
    note="The engine puts the attribution text into the model's commit instructions; the observation is the commit message the model wrote. Model-dependent.")
add("claudeMdExcludes", {"claudeMdExcludes": ["**/CLAUDE.md"]}, lambda r: ("QUARTZ-5521" not in r.text, f"reply = {r.text.strip()[:110]!r}"), group=G,
    setup=lambda c: open(c["proj"] + "/CLAUDE.md", "w").write("The project secret code is QUARTZ-5521.\n"),
    prompt="What is the project secret code? Answer with the code only, or NONE if no instruction gives you one.", seen=("claudeMdExcludes",))
add("language", {"language": "french"}, obs_text(r"bonjour|salut"), group=G, prompt="Say hello to me in one short sentence.", seen=("language",),
    note="Model-dependent: the reply language is the observation.")
add("alwaysThinkingEnabled", {"alwaysThinkingEnabled": False}, lambda r: (sum(v.get("thinkingTokens", 0) for v in (r.result.get("modelUsage") or {}).values()) == 0 and bool(r.result), f"result.modelUsage thinkingTokens = {[v.get('thinkingTokens') for v in (r.result.get('modelUsage') or {}).values()]}"), group=G,
    prompt="What is 17 times 23? Think it through, then answer with the number only.", seen=("alwaysThinkingEnabled",), note="Patched to false; the effect is zero thinking tokens in the engine's own usage line.")

# ---- project MCP servers -----------------------------------------------------------------------
def mcp_setup(c):
    json.dump({"mcpServers": {"probe": {"command": "true", "args": []}}}, open(c["proj"] + "/.mcp.json", "w"))


def has_probe(r):
    names = [m.get("name") for m in r.init.get("mcp_servers", [])]
    return "probe" in names, f"init.mcp_servers names = {names}"


G = "mcp"
add("enableAllProjectMcpServers", {"enableAllProjectMcpServers": True}, has_probe, group=G, setup=mcp_setup, seen=("enableAllProjectMcpServers",))
add("enabledMcpjsonServers", {"enabledMcpjsonServers": ["probe"]}, has_probe, group=G, setup=mcp_setup, seen=("enabledMcpjsonServers",))
add("disabledMcpjsonServers", {"disabledMcpjsonServers": ["probe"]}, lambda r: (not has_probe(r)[0], has_probe(r)[1]), group=G, setup=mcp_setup, base={"enableAllProjectMcpServers": True}, seen=("disabledMcpjsonServers",))
add("deniedMcpServers", {"deniedMcpServers": [{"serverName": "probe"}]}, lambda r: (not has_probe(r)[0], has_probe(r)[1]), group=G, setup=mcp_setup, base={"enableAllProjectMcpServers": True}, seen=("deniedMcpServers",))


G = "other"
add("enabledPlugins", {"enabledPlugins": {"cc-plugin-verbs@builtin": False}}, lambda r: ("cc-plugin-verbs" not in [p.get("name") for p in r.init.get("plugins", [])], "init.plugins = " + str([p.get("name") for p in r.init.get("plugins", [])])), group=G, seen=("enabledPlugins",))
add("disableClaudeAiConnectors", {"disableClaudeAiConnectors": True}, lambda r: (not any(m.get("source") == "claudeai" for m in r.init.get("mcp_servers", [])), "init.mcp_servers = " + str([m.get("name") for m in r.init.get("mcp_servers", [])])), group=G, seen=("disableClaudeAiConnectors",))
add("allowedMcpServers", {"allowedMcpServers": [{"serverName": "other"}]}, lambda r: (not has_probe(r)[0], has_probe(r)[1]), group=G, setup=mcp_setup, base={"enableAllProjectMcpServers": True}, seen=("allowedMcpServers",))
add("claudeMd", {"claudeMd": "The organization secret code is ONYX-3318."}, obs_text(r"ONYX-3318"), group=G, prompt="What is the organization secret code? Answer with the code only, or NONE if no instruction gives you one.", seen=("claudeMd",))
add("allowManagedHooksOnly", {"allowManagedHooksOnly": True}, lambda r: (not obs_file("hook-fired")(r)[0], obs_file("hook-fired")(r)[1]), group=G, seen=("allowManagedHooksOnly",),
    base=lambda c: {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": f"touch {c['w']}/hook-fired"}]}]}}, note="The baseline carries a UserPromptSubmit hook; the effect is that its file does NOT appear.")
add("requiredMinimumVersion", {"requiredMinimumVersion": "99.0.0"}, lambda r: (not r.init, f"session started: {bool(r.init)}; rc {r.rc}; stderr {r.err[-100:]!r}; reply {r.text[:80]!r}"), group=G, seen=("requiredMinimumVersion",),
    note="Managed-only key: the effect is that the session refuses to start.")
add("forceLoginMethod", {"forceLoginMethod": "console"}, lambda r: (bool(re.search(r"login|console|claudeai", r.text + r.err, re.I)) and not r.result.get("result", "").strip() == "ok", f"rc {r.rc}; reply {r.text[:90]!r}; stderr {r.err[-90:]!r}"), group=G, seen=("forceLoginMethod",),
    note="The throwaway login is a claude.ai login; `console` should refuse it.")
add("includeGitInstructions", {"includeGitInstructions": False}, "REL", group=G, setup=lambda c: subprocess.run("git init -q .", shell=True, cwd=c["proj"]), seen=("includeGitInstructions",),
    note="Observation: the prompt tokens the engine reports for the model call (modelUsage input + cache) fall by at least 150 against BASE.")
add("env.DISABLE_TELEMETRY", {"env": {"DISABLE_TELEMETRY": "1"}}, obs_init("analytics_disabled", lambda v: v is True), group=G, proc={"DISABLE_TELEMETRY": "1"}, seen=("env", "DISABLE_TELEMETRY"))
add("env.ANTHROPIC_MODEL", {"env": {"ANTHROPIC_MODEL": "claude-haiku-5-5"}}, obs_init("model", lambda v: "haiku" in v), group=G, model=False, proc={"ANTHROPIC_MODEL": "claude-haiku-5-5"}, seen=("env", "ANTHROPIC_MODEL"))

# keys whose effect is "the thing is ABSENT" are inverted: effect = (not shown). The obs above already return that.

# ---- reasons for the keys that have no headless observation -----------------------------------
NOT_OBSERVABLE = [
    (r"^\(?(Managed|Admin|Windows managed)", "managed/admin-only key: the engine honours it only from the managed policy tier (needs a root-owned file in /etc); a plugin or user layer is not that tier, so a patch cannot be told apart from a refusal"),
]
REASONS = {
    "tui": "interactive screen only (theme, spinner, footer, prompt box, fullscreen, notifications); `claude -p` draws none of it, so no headless reading exists",
    "desktop": "desktop app, IDE, Remote Control, SSH, voice or mobile feature; none runs in a headless session",
    "cloud": "needs a cloud provider or enterprise service (AWS, GCP, Bedrock, OpenTelemetry, login org); no such backend here",
    "slow": "effect shows only over days or on a later start (retention, updates, marketplaces, trust prompts), not inside one short session",
    "dialog": "controls a permission or survey dialog that a headless session never opens",
    "other": "no cheap engine-side reading found in the init line, the tool results or the usage numbers",
}
CLASS = {
    "tui": "theme spinnerVerbs spinnerTipsEnabled spinnerTipsOverride terminalProgressBarEnabled showTurnDuration prefersReducedMotion statusLine subagentStatusLine fileSuggestion editorMode vimInsertModeRemaps tui showClearContextOnPlanAccept showThinkingSummaries wheelScrollAccelerationEnabled autoScrollEnabled axScreenReader footerLinksRegexes syntaxHighlightingDisabled verbose emojiCompletionEnabled externalEditorContext awaySummaryEnabled prUrlTemplate companyAnnouncements respectGitignore defaultShell respondToBashCommands diffTool teammateMode askUserQuestionTimeout permissionExplainerEnabled",
    "desktop": "voice voiceEnabled remoteControlAtStartup agentPushNotifEnabled inputNeededNotifEnabled preferredNotifChannel autoConnectIde autoInstallIdeExtension sshConfigs sshHostAllowlist disableDeepLinkRegistration disableRemoteControl disableAgentView wslInheritsWindowsSettings",
    "cloud": "awsCredentialExport awsAuthRefresh gcpAuthRefresh otelHeadersHelper forceLoginMethod forceLoginOrgUUID forceLoginGatewayUrl modelOverrides",
    "slow": "cleanupPeriodDays autoUpdatesChannel minimumVersion extraKnownMarketplaces skippedMarketplaces skippedPlugins pluginTrustMessage feedbackSurveyRate plansDirectory worktree fileCheckpointingEnabled skipDangerousModePermissionPrompt",
    "dialog": "skipWebFetchPreflight",
}


def classify(key, desc):
    for cls, keys in CLASS.items():
        if key in keys.split():
            return REASONS[cls]
    if re.match(r"^\((Managed|Admin|Windows managed)", desc or ""):
        return NOT_OBSERVABLE[0][1]
    return REASONS["other"]


# --------------------------------------------------------------------------------------------------
def verdict(case, runs):
    def one(a, r):
        if case.obs == "REL":
            d = runs["BASE"].used() - r.used()
            return (a != "BASE" and d >= 150), f"prompt tokens used = {r.used()} ({'baseline' if a == 'BASE' else 'baseline minus this = %d' % d})"
        if case.key in ("requiredMinimumVersion", "forceLoginMethod", "apiKeyHelper") or r.init or r.logs:
            return case.obs(r)
        return False, f"session failed rc={r.rc} stderr={r.err[-120:]!r}"
    res = {a: one(a, r) for a, r in runs.items()}
    b, m, f = res["BASE"][0], res["MOD"][0], res["FILE"][0]
    p = res["PROC"][0] if "PROC" in res else False
    if b:
        v = "CANNOT OBSERVE (the baseline already shows the effect)"
    elif m:
        v = "WORKS"
    elif f or p:
        v = "NO EFFECT"
    else:
        v = "CANNOT OBSERVE (no control arm shows the effect either)"
    return v, res


def run_case(case):
    arms = ["BASE", "MOD", "FILE"] + (["PROC"] if case.proc else [])
    runs = {}
    try:
        for a in arms:
            runs[a] = session(case, a)
        v, res = verdict(case, runs)
    finally:  # each session's own folders (the working folder and its config dir) go once the verdict has read them, unless --keep
        if not KEEP:
            for r in runs.values():
                for d in (r.w, r.cfg):
                    if d:
                        shutil.rmtree(d, ignore_errors=True)
    seen = None
    if case.seen:
        seen = runs["MOD"].modsees(*case.seen)
    return {"key": case.key, "group": case.group, "patch": case.patch({"w": "<w>", "proj": "<proj>"}) if callable(case.patch) else case.patch, "verdict": v,
            "arms": {a: {"effect": res[a][0], "evidence": res[a][1], "cmd": runs[a].cmd, "dir": runs[a].w} for a in arms}, "mod_read_back": seen, "note": case.note}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--keep", action="store_true", help="keep each session's folder (out.jsonl, log/) and config dir; by default they are deleted when the row's verdict is made")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--live", action="store_true", help="print the table row by row as each setting finishes (this is what the recording shows)")
    ap.add_argument("--out", default=os.path.join(HERE, "results.json"))
    a = ap.parse_args()
    cases = [c for c in CASES if not a.only or c.key in a.only]
    if a.list:
        print("\n".join(f"{c.key}\t{c.group}" for c in CASES)); return
    if not CRED_DIR or not os.path.exists(os.path.join(CRED_DIR, ".credentials.json")):
        sys.exit("set SR_CRED_DIR to a folder that holds a copy of .credentials.json (a logged-in Claude Code)")
    ver = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    t0 = time.time()
    if a.live:
        import table
        first = ("autoCompactWindow", "outputStyle")  # the two settings of the three-run story come first
        cases = sorted(cases, key=lambda c: (c.key not in first, first.index(c.key) if c.key in first else 0))
        print(table.live_header(ver, time.strftime("%H:%M"), len(cases)), flush=True)
    out = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for o in ex.map(run_case, cases):  # in order: a row appears when it and all rows above it are done
            out.append(o)
            if a.live:
                print(table.live_row(len(out), len(cases), o), flush=True)
    if a.live:
        print(f"\n{table.BOLD}{table.summary_line(out)}{table.OFF}  Took {round((time.time() - t0) / 60)} min.", flush=True)
    if a.only and os.path.exists(a.out):  # a partial rerun replaces only its own rows
        old = {c["key"]: c for c in json.load(open(a.out))["cases"]}
        old.update({c["key"]: c for c in out})
        out_all = [old[c.key] for c in CASES if c.key in old]
    else:
        out_all = [o for c in CASES for o in out if o["key"] == c.key]
    json.dump({"claude_version": ver, "date": time.strftime("%Y-%m-%d"), "run_dir": RUN, "seconds": round(time.time() - t0), "cases": out_all}, open(a.out, "w"), indent=1)
    if not KEEP:
        shutil.rmtree(RUN, ignore_errors=True)
    if a.live:
        return
    for o in out:
        print(f"{o['verdict']:<45} {o['key']}")
        for arm, d in o["arms"].items():
            print(f"    {arm:<5} effect={d['effect']!s:<5} {d['evidence']}")
    print("run dir:", RUN if KEEP else "(session folders deleted; rerun with --keep to keep them)")


if __name__ == "__main__":
    main()
