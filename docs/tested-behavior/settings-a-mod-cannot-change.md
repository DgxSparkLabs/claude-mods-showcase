# Settings a mod cannot change

[← Tested behavior](README.md) · [All demos](../../README.md#demos)

🔌 **Proven by:** [demo 44 Settings reach](../../44-settings-reach/) · [all 46 rows: 44 RESULTS.md](../../44-settings-reach/RESULTS.md) · [the mod](../../44-settings-reach/mod/hooks/register.ts)

**Settings a mod patches through settings.read.** 46 behaviours tested, 3 sessions each (12 WORKS, 22 NO EFFECT, 12 CANNOT OBSERVE). Nine examples shown. The hook is the same for every row: `on('settings.read', async ($, e, next) => { const r = await next(e); const value = { ...r.value, ...PATCH }; return { value } })` (register.ts:27-33). Only PATCH changes.

> [!WARNING]
> **In short: most settings cannot be changed from a mod.** Through `settings.read`, 22 of 46 behaviours had no effect, 12 worked and 12 could not be observed. It works for things read late (output style, language, hooks, plugins, skills). It does not work for the compaction window, the model, permissions, MCP servers or `env`.

```mermaid
pie showData title 46 behaviours, 3 sessions each
    "✅ WORKS" : 12
    "❌ NO EFFECT" : 22
    "➖ CANNOT OBSERVE" : 12
```

Legend: ✅ works, ❌ no effect, ➖ cannot observe.

| Setting | Code the mod executes | Verdict |
|---|---|---|
| language: french | `PATCH = {"language": "french"}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ✅ WORKS |
| outputStyle: Explanatory | `PATCH = {"outputStyle": "Explanatory"}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ✅ WORKS |
| hooks (UserPromptSubmit) | `PATCH = {"hooks": {"UserPromptSubmit": [...]}}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ✅ WORKS |
| autoCompactWindow: 100000 | `PATCH = {"autoCompactWindow": 100000}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ❌ NO EFFECT |
| autoCompactEnabled: false | `PATCH = {"autoCompactEnabled": false}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ❌ NO EFFECT |
| model | `PATCH = {"model": "claude-haiku-5-5"}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ❌ NO EFFECT |
| permissions.allow | `PATCH = {"permissions": {"allow": ["Bash(touch:*)"]}}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ❌ NO EFFECT |
| env: SR_PROBE | `PATCH = {"env": {"SR_PROBE": "zebra-4471"}}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ❌ NO EFFECT |
| viewMode: verbose | `PATCH = {"viewMode": "verbose"}`<br>44-settings-reach/mod/hooks/register.ts:27-33 (PATCH merged at line 30) | ➖ CANNOT OBSERVE |

## ❓ Question

A mod can change the settings the engine reads, with a `settings.read` hook. Which settings does the engine really use from that patch? Which does it ignore?

## 💭 What we expected

The same value in the patch would act the same as in the user's `settings.json`.

## 🧪 How we tested

- Claude Code 2.1.337, Haiku (the model rows use the account default), run 2026-12-07.
- 46 behaviours, from 141 settings keys in the published schema, plus `autoCompactWindow` and `env.*` variables. The other 107 keys have no headless observable and are listed in 44 RESULTS.md with the reason.
- Three sessions per row (four for env keys):
  - BASE: no patch. The effect must be absent.
  - MOD: a mod whose `settings.read` hook returns `{ value: { ...r.value, ...patch } }`.
  - FILE: the same value in the session's own `settings.json`. It proves we can see the effect.
  - PROC (env keys): a real process variable.
- We read the effect from what the mod cannot fake: the stream-json `init` line, tool results, a file a command wrote, or the engine's own [`$.session.usage`](../DOLLAR_REFERENCE.md#ref-dollar-session-usage) numbers.
- Commands: `python3 44-settings-reach/verify.py --only '<key>'` for one row; `python3 44-settings-reach/verify.py` for all.

## 📋 What happened

Full table with verbatim evidence: [44 RESULTS.md](../../44-settings-reach/RESULTS.md) (header lines 1 to 8, rows from line 35).

- ✅ **12 WORKS**: `outputStyle`, `autoMemoryEnabled`, `sandbox.enabled`, `disableBundledSkills`, `disableWorkflows`, `skillOverrides`, `apiKeyHelper`, `hooks`, `attribution`, `language`, `enabledPlugins`, `includeGitInstructions`.
- ❌ **22 NO EFFECT** (the mod's read-back shows the patch, the engine ignores it, the file version works): `autoCompactEnabled`, `autoCompactWindow`, `env.CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `env.DISABLE_AUTO_COMPACT`, the three "fires" rows, `model`, `permissions.defaultMode`, `permissions.additionalDirectories`, `permissions.allow`, `permissions.deny`, `autoMemoryDirectory`, `env`, `disableAllHooks`, `claudeMdExcludes`, `disabledMcpjsonServers`, `deniedMcpServers`, `disableClaudeAiConnectors`, `allowedMcpServers`, `env.DISABLE_TELEMETRY`, `env.ANTHROPIC_MODEL`.
- ➖ **12 CANNOT OBSERVE**: the baseline already matched or no control arm showed the effect (for example `viewMode`, `fastMode`, `agent`, `alwaysThinkingEnabled`, `env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`).

Compaction rows, as proof lines (MOD vs FILE):

| Key | MOD | FILE |
|---|---|---|
| `autoCompactWindow` 100000 | `rawMaxTokens = 1000000 (source 'model-default', threshold 967000)` | `rawMaxTokens = 100000 (source 'settings', threshold 67000)` |
| `autoCompactEnabled` false | `isAutoCompactEnabled = True` | `isAutoCompactEnabled = False` |
| fires: window 100000 (about 105k tokens read) | `session.compact events = 0` | `session.compact events = 1 (trigger ['auto'])` |
| fires: autoCompactEnabled false | `session.compact events = 1` (compacted anyway) | `session.compact events = 0` |

The code every row runs. Only `PATCH` changes between rows (the value in the Patched value column of 44 RESULTS.md):

```ts
// 44-settings-reach/mod/hooks/register.ts:27-33
on('settings.read', async ($: any, e: any, next: any) => {
  const r = await next(e)
  if (!r || !('value' in r) || !r.value || !Object.keys(PATCH).length) return r
  const value: any = { ...r.value, ...PATCH }
  if (PATCH.env) value.env = { ...(r.value.env ?? {}), ...PATCH.env }
  return { value }
})
```
```json
// PATCH for the autoCompactWindow row (WORKS-vs-NO EFFECT is decided by the engine, not by this code)
{"autoCompactWindow": 100000}
```
```json
// PATCH for the language row (WORKS)
{"language": "french"}
```

## 🎯 Conclusion

> [!IMPORTANT]
> A mod cannot move the compaction window, turn auto-compaction off, or change its threshold through `settings.read`. It also cannot change the model, permissions, MCP servers or environment. It can change what is read late: skills, tools, plugins, hooks, output style, language, attribution.

## ⚠️ Edge cases and surprises

- 🪞 The mod sees its own patch when it reads back ([`$.settings.read()`](../DOLLAR_REFERENCE.md#ref-dollar-settings-read)). That is not proof of effect. Three rows say the patch is there and the engine ignores it.
- Pattern, not proven: keys that work are read late; keys that do not work are read at startup. These runs do not show the cause.
- `env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` could not be observed by the breakdown number: it ignores the percent in every arm, including a real process variable. Only the "fires" row can show it.
- `attribution` and `language` depend on what the model writes. Model-dependent.
- Rows are one value and one version. Another value or version can differ.
- A `settings.read` patch of `env` did not reach Bash (`Bash tool_result = 'probe='`), but a real process variable reaches a helper: see [environment-and-helpers.md](environment-and-helpers.md).

## 🔁 How to rerun

```
cd 44-settings-reach
python3 verify.py --only 'autoCompactWindow'
python3 verify.py
```

[← Tested behavior](README.md) · [All demos](../../README.md#demos)
