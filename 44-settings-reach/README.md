# 44 Settings reach: "Change a setting from a mod. Does Claude Code listen?"

[← 43 Big-read guard](../43-big-read-guard/) · [All demos](../README.md#demos) · [45 Subagent hint →](../45-subagent-hint/)

**The question:** a mod can change Claude Code's settings while a session runs. Does Claude Code actually follow the changed setting?

**The answer: sometimes.** Some changes take effect, others are silently ignored, and the mod cannot tell the difference by reading the setting back.

The full end result, one row per setting. The same table is on screen in the recording below.

<!-- table:start -->
46 settings tested: 12 work, 22 ignored, 12 can't see (a headless session can't show them). Run with Claude Code 2.1.337 on 2026-12-07, model Haiku. Works first, then ignored, then can't see. Bold rows are the compaction settings. "Plain" is no patch, "with the mod" is the mod's patch, and "settings.json" is the same value written in the user settings file (the control: it shows the setting can take effect).

| setting | the mod wrote | the mod read back | Claude Code used (plain) | Claude Code used (with the mod) | same value in `settings.json` | verdict |
|---|---|---|---|---|---|---|
| `outputStyle` | `Explanatory` | `Explanatory` | `default` | `Explanatory` | `Explanatory` | ✅ works |
| `autoMemoryEnabled` | `false` | `false` | `a path` | `none` | `none` | ✅ works |
| `sandbox.enabled` | `true` | `true` | `false` | `true` | `true` | ✅ works |
| `disableBundledSkills` | `true` | `true` | `33 skills` | `16 skills` | `16 skills` | ✅ works |
| `disableWorkflows` | `true` | `true` | `has Workflow` | `no Workflow` | `no Workflow` | ✅ works |
| `skillOverrides` | `off` | `off` | `33 skills` | `32 skills` | `32 skills` | ✅ works |
| `apiKeyHelper` | `echo sk-ant-ap…` | `echo sk-ant-ap…` | `none` | `apiKeyHelper` | `apiKeyHelper` | ✅ works |
| `hooks` | `{…}` | `{…}` | `no hook run` | `hook ran` | `hook ran` | ✅ works |
| `attribution` | `Signed-by-sett…` | `Signed-by-sett…` | `plain commit` | `signed commit` | `signed commit` | ✅ works |
| `language` | `french` | `french` | `Hello there, g…` | `Bonjour !` | `Bonjour !` | ✅ works |
| `enabledPlugins` | `false` | `false` | `6 plugins` | `5 plugins` | `5 plugins` | ✅ works |
| `includeGitInstructions` | `false` | `false` | `24,075 tokens` | `23,470 tokens` | `23,470 tokens` | ✅ works |
| **`autoCompactEnabled`** | `false` | `false` | `on` | `on` | `off` | ❌ ignored |
| **`autoCompactWindow`** | `100,000` | `100,000` | `1,000,000` | `1,000,000` | `100,000` | ❌ ignored |
| **`env.CLAUDE_CODE_AUTO_COMPACT_WINDOW`** | `100000` | `100000` | `1,000,000` | `1,000,000` | `100,000` | ❌ ignored |
| **`env.DISABLE_AUTO_COMPACT`** | `1` | `1` | `on` | `on` | `off` | ❌ ignored |
| **`fires: window 100000`** | `100000` | `100000` | `no compaction` | `no compaction` | `compacted` | ❌ ignored |
| **`fires: pct 50`** | `50` | `50` | `no compaction` | `no compaction` | `compacted` | ❌ ignored |
| **`fires: autoCompactEnabled false`** | `false` | `false` | `compacted` | `compacted` | `no compaction` | ❌ ignored |
| `model` | `haiku-5-5` | `haiku-5-5` | `opus-5-5` | `opus-5-5` | `haiku-5-5` | ❌ ignored |
| `permissions.defaultMode` | `plan` | `plan` | `default` | `default` | `plan` | ❌ ignored |
| `permissions.additionalDirectories` | `a path` | `a path` | `none` | `none` | `/var/tmp` | ❌ ignored |
| `autoMemoryDirectory` | `a path` | `<tmp>` | `a path` | `a path` | `a path` | ❌ ignored |
| `env` | `zebra-4471` | `zebra-4471` | `probe=` | `probe=` | `probe=zebra-44…` | ❌ ignored |
| `permissions.allow` | `Bash(touch:*)` | `Bash(touch:*)` | `no file` | `no file` | `file made` | ❌ ignored |
| `permissions.deny` | `Bash(echo:*)` | `Bash(echo:*)` | `hello` | `hello` | `denied` | ❌ ignored |
| `disableAllHooks` | `true` | `true` | `hook ran` | `hook ran` | `no hook run` | ❌ ignored |
| `claudeMdExcludes` | `**/CLAUDE.md` | `**/CLAUDE.md` | `QUARTZ-5521` | `QUARTZ-5521` | `(empty)` | ❌ ignored |
| `disabledMcpjsonServers` | `probe` | `probe` | `probe present` | `probe present` | `probe absent` | ❌ ignored |
| `deniedMcpServers` | `probe` | `probe` | `probe present` | `probe present` | `probe absent` | ❌ ignored |
| `disableClaudeAiConnectors` | `true` | `true` | `2 connectors` | `2 connectors` | `0 connectors` | ❌ ignored |
| `allowedMcpServers` | `other` | `other` | `probe present` | `probe present` | `probe absent` | ❌ ignored |
| `env.DISABLE_TELEMETRY` | `1` | `1` | `false` | `false` | `true` | ❌ ignored |
| `env.ANTHROPIC_MODEL` | `haiku-5-5` | `haiku-5-5` | `opus-5-5` | `opus-5-5` | `haiku-5-5` | ❌ ignored |
| **`env.CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`** | `50` | `50` | `67,000` | `67,000` | `67,000` | ➖ can't see |
| `availableModels` | `haiku-5-5` | `haiku-5-5` | `opus-5-5` | `opus-5-5` | `opus-5-5` | ➖ can't see |
| `viewMode` | `verbose` | `verbose` | `default` | `default` | `default` | ➖ can't see |
| `agent` | `Explore` | `Explore` | `no agent seen` | `no agent seen` | `no agent seen` | ➖ can't see |
| `fastMode` | `true` | `true` | `off` | `off` | `off` | ➖ can't see |
| `alwaysThinkingEnabled` | `false` | `false` | `18 think tok` | `49 think tok` | `66 think tok` | ➖ can't see |
| `enableAllProjectMcpServers` | `true` | `true` | `probe present` | `probe present` | `probe present` | ➖ can't see |
| `enabledMcpjsonServers` | `probe` | `probe` | `probe present` | `probe present` | `probe present` | ➖ can't see |
| `claudeMd` | `The organizati…` | `The organizati…` | `(empty)` | `(empty)` | `(empty)` | ➖ can't see |
| `allowManagedHooksOnly` | `true` | `true` | `hook ran` | `hook ran` | `hook ran` | ➖ can't see |
| `requiredMinimumVersion` | `99.0.0` | `99.0.0` | `started` | `started` | `started` | ➖ can't see |
| `forceLoginMethod` | `console` | `console` | `ran, said ok` | `ran, said ok` | `ran, said ok` | ➖ can't see |
<!-- table:end -->

**Why it matters:** if your mod needs a setting that Claude Code ignores, changing it from the mod does nothing. Tell the person to set it in their `settings.json` instead.

The mod does this with a `settings.read` hook. The types file does not list that hook, so it has no reference entry.

## What you will see

One table that fills row by row, live. The mod's test runs every testable setting in real `claude -p` sessions, three sessions at a time. When a setting is done, its row appears. Each row has seven columns:

1. **setting**: the settings key.
2. **mod wrote**: the value the mod put into the setting.
3. **mod read back**: what the mod reads when it asks for the setting. This only shows that the hook ran.
4. **used: plain**: what Claude Code used with no mod.
5. **used: with mod**: what Claude Code used with the mod's patch. Green means it changed as the mod wanted. Red means it did not.
6. **in settings.json**: what Claude Code used when the same value sits in a user `settings.json`. This is the control: it proves the setting can take effect.
7. **verdict**: ✅ WORKS (green), ❌ IGNORED (red) or ➖ CAN'T SEE (grey, a headless session cannot show it).

The first two rows are the two settings of the three-run example below (`autoCompactWindow`, then `outputStyle`). At the end the finished table stays on screen with a one-line count.

![recording](recording.svg)

The recording is a real run, cut for time: the first three long waits are shown as they were, the rest are cut to 2 seconds. The live run took 11 minutes; the recording is 1 minute, and the finished table stays on screen for 12 seconds. Every value on screen comes from the engine's own numbers, the init line, a tool result or a file, not from the patch. A ➖ row is not a failure of the mod: the test has no way to see the effect (the plain run already matched, or no control showed it). [RESULTS.md](RESULTS.md) has the evidence line for every arm of every row. Each row has a verdict: WORKS (the engine used the patched value), NO EFFECT (shown as IGNORED: the mod saw its own patch, the engine did not use it), or CANNOT OBSERVE (shown as CAN'T SEE).

## What to look at

- **Row 1, `autoCompactWindow`**: the mod wrote 100,000 and read back 100,000. Claude Code still used 1,000,000, the same as plain. The same value in `settings.json` gives 100,000. The window can change; the mod's patch is what is ignored.
- **Row 2, `outputStyle`**: the mod wrote `Explanatory`. Plain used `default`, with the mod Claude Code used `Explanatory`, like the settings file. That patch reached the engine.
- **Read back against used**: in every ❌ row the "mod read back" column equals "mod wrote", yet "used: with mod" equals "used: plain". The read-back alone proves nothing. It shows the hook ran. Only the engine's own number shows the patch was used.
- **The settings.json column** is the control. A ❌ row is only valid because that column shows the effect is possible. In a ➖ row it shows nothing different from plain, so the test cannot judge.

How [RESULTS.md](RESULTS.md) judges each key:

| Verdict | Meaning |
|---|---|
| ✅ WORKS | The engine used the patched value. |
| ❌ NO EFFECT | The mod saw its own patch, a control showed the effect, the engine did not use the patch. |
| ➖ CANNOT OBSERVE | A headless session cannot show it, or no control showed the effect. |

Each row has three arms. MOD is the patch through the hook. FILE is the same value in a user `settings.json`. BASE is no patch. For env keys a fourth arm, PROC, is a real process variable.

## Plain Claude Code vs with this mod

The first two rows of the table are the before and after in short. Same question, only the setup changes:

| Setup | answer style | compaction window |
|---|---|---|
| Plain Claude Code | `default` | 1,000,000 |
| With this mod (patches `outputStyle` and `autoCompactWindow`) | `Explanatory` (works) | 1,000,000 (ignored, although the mod reads back 100,000) |
| No mod, `autoCompactWindow` 100000 written in `settings.json` | | 100,000 (the control) |

A value in a settings file reaches the engine. The same value from a plugin hook does so for some keys (`outputStyle`, `hooks`, `language`, `sandbox`, `enabledPlugins`) and not for others (`model`, `env`, `permissions`, and all compaction keys).

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) 👤 You
      participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) 💾 Log folder and show.py
      participant Log as 💾 Log folder and show.py
    end
    CC->>Mod: 1. Claude Code reads its settings and asks the mod - settings.read
    Mod-->>CC: 2. the mod returns the settings with its patch merged in
    CC->>Mod: 3. a turn ends - turn.complete
    Mod->>Log: 4. the mod writes the engine's own numbers and its read-back - $.session.usage
    You->>CC: 5. you ask the model to run show.py
    Log-->>You: 6. the mod's read-back next to the engine's values
```

<details>
<summary>Step by step</summary>

1. Claude Code reads its settings and asks the mod. `settings.read`
2. The mod returns the settings with its patch merged in (`mod/hooks/register.ts` lines 32 to 38).
3. After each turn Claude Code tells the mod. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete)
4. The mod asks the engine for its own numbers and for what it reads back, and writes them to a folder (`snap`, lines 21 to 30). [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage)
5. `seed/demo.sh` runs `verify.py --live`, which does steps 1 to 4 for every testable setting, three sessions at a time.
6. `table.py` prints one row per setting: what the mod wrote, what it read back, and what the engine used in each arm.

</details>

The recording shows the whole table. `verify.py --live` runs the same mod headless, three or four times per key, and prints a row when a key is done.

## How it works

- `mod/hooks/register.ts`: the `settings.read` hook returns `{ value: { ...r.value, ...PATCH } }`. `PATCH` is a constant fixed at module load, as the purity law of the hook asks. The mod also logs what the engine reports on [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start), [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) and [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact).
- `verify.py`: for each case it copies the mod to a temp folder with the patch written in, then runs `claude -p --output-format stream-json` three times: BASE (no patch), MOD (patched through the hook), FILE (same value in the session's user settings.json). Env keys also get PROC (a real process variable). Every session uses `env -i`, its own `CLAUDE_CONFIG_DIR` and its own copy of the login, shredded afterwards.
- Verdict: WORKS if MOD shows the effect; NO EFFECT if a control shows it and MOD does not; CANNOT OBSERVE otherwise (baseline already matches, or no control shows the effect).
- `settings-keys.json`: the 141 keys of the settings schema (the type file for [`$.settings.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-settings-read) lists none). `make_results.py` turns `results.json` into `RESULTS.md`, and lists every key it did not test with the reason.

## Try it

1. Check the mod: `claude plugin validate 44-settings-reach/mod`
2. Make a folder with a copy of a logged-in `.credentials.json` (the script copies it into throwaway config dirs and shreds those copies): `export SR_CRED_DIR=<folder holding .credentials.json>`
3. Rerun one row, for example the compact window: `cd 44-settings-reach && python3 verify.py --only autoCompactWindow --out /tmp/one.json`. Expect BASE and MOD both showing `rawMaxTokens = 1000000` and FILE showing `100000`, so the verdict reads NO EFFECT.
4. See all cases: `python3 verify.py --list`. Run all (about 12 minutes, 3 sessions at a time): `python3 verify.py`, then `python3 make_results.py`.
5. Optional: `SR_TMP=<folder>` sets where session folders go, `SR_CFG_BASE=<folder>` where the throwaway config dirs go. Each session folder keeps `out.jsonl` (the stream-json output) and `log/` (what the mod logged).

Never run it with your real `CLAUDE_CONFIG_DIR`. The script does not touch `~/.claude`.

To see the table fill live, with the folder from step 2 set: `cd 44-settings-reach && python3 verify.py --live`. `python3 table.py` rewrites the table at the top of this page from `results.json`.

## Limits

- One patched value per key, one version (see RESULTS.md), one model. A different value can behave differently.
- Headless only. Settings that only change the screen, a dialog, desktop or IDE features, or managed policy (root-owned file) have no reading here. They are listed as CANNOT OBSERVE with the reason.
- Two rows (`language`, `attribution`) depend on the model's reply. The rest read engine output.
- The table shows short values. The full evidence line of each arm, and the exact command, are in [RESULTS.md](RESULTS.md) (one patched value per key).
- The window rows read [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage). The `fires:` rows fill the window with files and check that a compaction really happens.
- Cause of the earlier mixed result in `fires: window 100000` (the `settings.json` arm compacted in one run and not in the next two, while the process-variable arm always did): the test, not the engine. The engine checks the context size only before a model call, and the old prompt let the model choose how to batch its 7 Reads. Two behaviours showed up in 4 reruns with the old prompt (16 sessions). Usual case: one Read per message, so the prompt grew 24045, 32850, 41479, 50140, 58801, 67449 and the engine compacted before the next call. But that crossing was only about 400 tokens above the 67000 threshold (67419 to 67496 in every session). Odd case, seen once in a baseline session: all 7 Reads in one message, prompt 24044 then 84489, never a call in between, so no compaction was possible (`session.compact events = 0`). The failing `settings.json` run in the committed results (84487, no compaction) has the same shape, but its transcript was not kept, so that link is inferred, not shown. The fix: the prompt says one Read per message and the files are bigger (about 105k tokens in total), so the threshold is crossed with about 3000 tokens to spare (prompt 58519, then 69988). After the fix, 4 runs of this row (16 sessions): BASE and MOD never compacted, the `settings.json` arm and the process variable compacted every time (for example prompt 70122, then `COMPACT`, then 36998). The neighbour row `fires: autoCompactEnabled false` got the same change and gave 3 of 3 as expected (BASE and MOD compacted, the `settings.json` arm did not).
- Every session runs with an empty environment and its own settings folder, so nothing from the machine that records it changes the result.
- Results page: [settings-a-mod-cannot-change.md](../docs/tested-behavior/settings-a-mod-cannot-change.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 145x58. The recording: `python3 runner/record.py 44-settings-reach --cols 145 --rows 58 --max-gap 2 --slow-first 3 --hold 12 --cmd "bash demo.sh"` (runs `verify.py --live`, see `seed/demo.sh`; the `SR_*` variables of step 2 and 5 must be set). The table was produced by `verify.py` with the model `haiku`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.ts` line 39](mod/hooks/register.ts#L39)
- [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) · [`mod/hooks/register.ts` line 40](mod/hooks/register.ts#L40)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.ts` line 41](mod/hooks/register.ts#L41)
- [`$.session.model`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-model) · [`mod/hooks/register.ts` line 25](mod/hooks/register.ts#L25)
- [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) · [`mod/hooks/register.ts` line 23](mod/hooks/register.ts#L23)
- [`$.config.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-config-list) · [`mod/hooks/register.ts` line 26](mod/hooks/register.ts#L26)
- [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write) · [`mod/hooks/register.ts` line 17](mod/hooks/register.ts#L17)
- [`$.settings.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-settings-read) · [`mod/hooks/register.ts` line 27](mod/hooks/register.ts#L27)

[← 43 Big-read guard](../43-big-read-guard/) · [All demos](../README.md#demos) · [45 Subagent hint →](../45-subagent-hint/)
