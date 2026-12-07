# 44 Settings reach: "Change a setting from a mod. Does Claude Code listen?"

[← 43 Big-read guard](../43-big-read-guard/) · [All demos](../README.md#demos) · [45 Subagent hint →](../45-subagent-hint/)

**The question:** a mod can change Claude Code's settings while a session runs. Does Claude Code actually follow the changed setting?

**The answer: sometimes.** Some changes take effect, others are silently ignored, and the mod cannot tell the difference by reading the setting back.

| The mod changes… | The mod reads back… | Claude Code… |
|---|---|---|
| 🎨 the answer style (`outputStyle`) to Explanatory | Explanatory | ✅ follows it: the answers change |
| 🗜️ when compaction starts (`autoCompactWindow`) to 100,000 tokens | 100,000 | ❌ ignores it: the window does not change |

Of 46 settings tested, 12 work, 22 are ignored, and 12 cannot be checked without a screen. The full list is in [RESULTS.md](RESULTS.md).

**Why it matters:** if your mod needs a setting that Claude Code ignores, changing it from the mod does nothing. Tell the person to set it in their `settings.json` instead.

The mod does this with a `settings.read` hook. The types file does not list that hook, so it has no reference entry.

## What you will see

Three short runs of the same question: "Which shell command lists files here, newest first? Give the command and say why." Each run is labelled on screen and ends with one line from the engine: `answer style: ... | window: ... (source: ...)`.

1. **RUN 1: plain Claude Code, no patch.** The answer style is `Default` and the window is `400,000` (source: Claude Code default). There is no `Insight` block.
2. **RUN 2: with the mod.** The mod patches `outputStyle` to `Explanatory` and `autoCompactWindow` to 100000. The answer style becomes `Explanatory` and the answer carries an `Insight` block. The window is still `400,000`, although the mod reads back `100,000`. Claude Code ignored that patch.
3. **RUN 3: no patch, `autoCompactWindow` 100000 written in a `settings.json`.** The window is `100,000`. The setting works when it sits in the file.

![recording](recording.svg)

Runs 1 and 3 load the same mod with no patch. It only reads the engine's own numbers, so the line under each run comes from the engine and not from a patch. The recording shows these two keys only. The table of all tested keys is in [RESULTS.md](RESULTS.md). Each row has a verdict: WORKS (the engine used the patched value), NO EFFECT (the mod saw its own patch, the engine did not use it), or CANNOT OBSERVE (a headless session cannot show it, or the test had no valid control).

## What to look at

- RUN 1 against RUN 2, line `answer style`: `Default` becomes `Explanatory`, and the `Insight` block appears. That patch reached the engine.
- RUN 1 against RUN 2, line `window`: it stays `400,000`, while `what the mod read back` says `100,000`. That patch did not reach the engine.
- RUN 3: the same value in a `settings.json` gives `window: 100,000`. So the window can change; the mod's patch is what is ignored.
- The read-back alone proves nothing. It shows the hook ran. Only the engine's own number shows the patch was used.

How [RESULTS.md](RESULTS.md) judges each key:

| Verdict | Meaning |
|---|---|
| ✅ WORKS | The engine used the patched value. |
| ❌ NO EFFECT | The mod saw its own patch, a control showed the effect, the engine did not use the patch. |
| ➖ CANNOT OBSERVE | A headless session cannot show it, or no control showed the effect. |

Each row has three arms. MOD is the patch through the hook. FILE is the same value in a user `settings.json`. BASE is no patch. For env keys a fourth arm, PROC, is a real process variable. A NO EFFECT row is only valid because FILE showed the effect.

## Plain Claude Code vs with this mod

- RUN 1 is plain Claude Code. RUN 2 is the same question with this mod. The style changes (`Default` to `Explanatory`, with an `Insight` block). The window does not (`400,000` in both).
- RUN 3 is the control. The window value 100000 in a `settings.json` gives `100,000`. A value in a settings file reaches the engine. The same value from a plugin hook does not, for the window. Some keys behave the same either way (for example `outputStyle`, `hooks`, `language`). Others do not (for example `model`, `env`, `permissions`, and all compaction keys).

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
5. `seed/demo.sh` runs the same question three times, then `show.py` (in `seed/`).
6. It prints the mod's read-back next to the engine's values.

</details>

The recording shows two keys. For the full table of 46 behaviours, `verify.py` runs the same mod headless, three or four times per key.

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

To see the demo: `cd 44-settings-reach && FEATURE=$PWD bash seed/demo.sh` (from a folder holding a copy of `seed/`). It runs the three runs with `claude -p`. The demo patch sits in `register.ts` line 9 (`DEMO`); `verify.py` empties it.

## Limits

- One patched value per key, one version (see RESULTS.md), one model. A different value can behave differently.
- Headless only. Settings that only change the screen, a dialog, desktop or IDE features, or managed policy (root-owned file) have no reading here. They are listed as CANNOT OBSERVE with the reason.
- Two rows (`language`, `attribution`) depend on the model's reply. The rest read engine output.
- The recording shows two keys in three runs. It does not show the other 44 behaviours, the control arms or the file arm. Their proof is the table in [RESULTS.md](RESULTS.md) (one patched value per key, 2.1.337).
- The recording shows `outputStyle` working through the model's reply style (an `Insight` block). That is the engine reading the patch. The compaction window is read from [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage), not by filling the window until compaction fires. The rows `fires: window 100000` and `fires: pct 50` in RESULTS.md do that.
- On our machine a user setting sets the window through an environment variable, which hides the patch. The recording leaves out the user settings (`--setting-sources project,local`) and the variable (`env -u`). Without that, the engine reports `375000, source: env`.
- Results page: [settings-a-mod-cannot-change.md](../docs/tested-behavior/settings-a-mod-cannot-change.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 110x44. The recording: `python3 runner/record.py 44-settings-reach --rows 44 --cmd "bash demo.sh; sleep 60"` (runs `claude -p` three times, see `seed/demo.sh`). The table was produced by `verify.py` with the model `haiku`.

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
