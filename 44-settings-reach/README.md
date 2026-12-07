# 44 Settings reach: "Which settings can a mod really change?"

[← 43 Big-read guard](../43-big-read-guard/) · [All demos](../README.md#demos) · [45 Subagent hint →](../45-subagent-hint/)

A mod's `settings.read` hook can patch Claude Code's settings. This demo checks, key by key, whether the engine uses the patch. The answer is in [RESULTS.md](RESULTS.md).

## What you will see

The mod patches two settings: `outputStyle` set to `Explanatory` and `autoCompactWindow` set to 100000. You send one short message, then ask the model to run `show.py`, which prints what the mod read back and what the engine reports. The reply carries an `Insight` block: the engine used the output style. The window stays at `rawMaxTokens = 1000000`, with source `auto`: the engine ignored the patched window. The mod's read-back still says 100000.

![recording](recording.svg)

The recording shows these two keys only. The table of all tested keys is in [RESULTS.md](RESULTS.md). Each row has a verdict: WORKS (the engine used the patched value), NO EFFECT (the mod saw its own patch, the engine did not use it), or CANNOT OBSERVE (a headless session cannot show it, or the test had no valid control).

## What to look at

- In the recording: the two `MOD read-back` lines say Explanatory and 100000. The `ENGINE` lines say Explanatory (the output style row) and 1000000 (the window). One patch reached the engine and one did not.
- The "MOD" column: what the engine itself reported, from the `init` line, a tool result, a file or `$.session.usage`.
- The "Control arms" column: the same value in a user `settings.json` (and, for env keys, a real process variable). A NO EFFECT row is only valid because a control showed the effect.
- The "mod read-back" column: what `$.settings.read()` showed inside the mod. It proves the hook ran. It does not prove the engine used it.

## Plain Claude Code vs with this mod

- Plain: a value in a settings file reaches the engine.
- With this mod: the same value arrives through a plugin hook. Some keys behave the same (for example `outputStyle`, `hooks`, `language`). Others do not (for example `model`, `env`, `permissions`, and all compaction keys).

## Behind the scenes

```mermaid
sequenceDiagram
    participant You as You
    participant CC as Claude Code
    participant Mod as settings-reach mod
    CC->>Mod: 1. settings.read
    Mod-->>CC: 2. { value: { ...r.value, ...patch } }
    CC->>Mod: 3. turn.complete
    Mod->>CC: 4. $.session.usage, $.config.list, $.settings.read (written to a log file)
    You->>CC: 5. you ask for show.py
    CC-->>You: 6. the read-back and the engine's numbers
```

<details>
<summary>Step by step</summary>

1. Claude Code reads its settings and asks the mod. `settings.read`
2. The mod returns the settings with its patch merged in (`mod/hooks/register.ts` lines 32 to 38).
3. After each turn Claude Code tells the mod. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete)
4. The mod asks the engine for its own numbers and for what it reads back, and writes them to a folder (`snap`, lines 21 to 30). [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage)
5. You ask the model to run `show.py` (in `seed/`).
6. It prints the mod's read-back next to the engine's values.

</details>

For the full table, `verify.py` runs the same mod headless, three or four times per key.

## How it works

- `mod/hooks/register.ts`: the `settings.read` hook returns `{ value: { ...r.value, ...PATCH } }`. `PATCH` is a constant fixed at module load, as the purity law of the hook asks. The mod also logs what the engine reports on `session.start`, `turn.complete` and `session.compact`.
- `verify.py`: for each case it copies the mod to a temp folder with the patch written in, then runs `claude -p --output-format stream-json` three times: BASE (no patch), MOD (patched through the hook), FILE (same value in the session's user settings.json). Env keys also get PROC (a real process variable). Every session uses `env -i`, its own `CLAUDE_CONFIG_DIR` and its own copy of the login, shredded afterwards.
- Verdict: WORKS if MOD shows the effect; NO EFFECT if a control shows it and MOD does not; CANNOT OBSERVE otherwise (baseline already matches, or no control shows the effect).
- `settings-keys.json`: the 141 keys of the settings schema (the type file for `$.settings.read` lists none). `make_results.py` turns `results.json` into `RESULTS.md`, and lists every key it did not test with the reason.

## Try it

1. Check the mod: `claude plugin validate 44-settings-reach/mod`
2. Make a folder with a copy of a logged-in `.credentials.json` (the script copies it into throwaway config dirs and shreds those copies): `export SR_CRED_DIR=<folder holding .credentials.json>`
3. Rerun one row, for example the compact window: `cd 44-settings-reach && python3 verify.py --only autoCompactWindow --out /tmp/one.json`. Expect BASE and MOD both showing `rawMaxTokens = 1000000` and FILE showing `100000`, so the verdict reads NO EFFECT.
4. See all cases: `python3 verify.py --list`. Run all (about 12 minutes, 3 sessions at a time): `python3 verify.py`, then `python3 make_results.py`.
5. Optional: `SR_TMP=<folder>` sets where session folders go, `SR_CFG_BASE=<folder>` where the throwaway config dirs go. Each session folder keeps `out.jsonl` (the stream-json output) and `log/` (what the mod logged).

Never run it with your real `CLAUDE_CONFIG_DIR`. The script does not touch `~/.claude`.

To see the demo: `claude --plugin-dir ./44-settings-reach/mod`, send one message, then run `python3 show.py` from `seed/` (it reads `/tmp/settings-reach-demo`). The demo patch sits in `register.ts` line 9 (`DEMO`); `verify.py` empties it.

## Limits

- One patched value per key, one version (see RESULTS.md), one model. A different value can behave differently.
- Headless only. Settings that only change the screen, a dialog, desktop or IDE features, or managed policy (root-owned file) have no reading here. They are listed as CANNOT OBSERVE with the reason.
- Two rows (`language`, `attribution`) depend on the model's reply. The rest read engine output.
- The recording shows two keys in one run. It does not show the other 44 behaviours, the control arms or the file arm. Their proof is the table in [RESULTS.md](RESULTS.md) (one patched value per key, 2.1.337).
- The recording shows `outputStyle` working through the model's reply style (an `Insight` block). That is the engine reading the patch. The compaction window is read from `$.session.usage`, not by filling the window until compaction fires. The rows `fires: window 100000` and `fires: pct 50` in RESULTS.md do that.
- On our machine a user setting sets the window through an environment variable, which hides the patch. The recording clears it with `--settings`. Without that, the engine reports `375000, source: env`.
- Results page: [settings-a-mod-cannot-change.md](../docs/tested-behavior/settings-a-mod-cannot-change.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 110x44. The recording: `python3 runner/record.py 44-settings-reach --model haiku --rows 44 --claude-args "--settings '{\"env\":{\"CLAUDE_CODE_AUTO_COMPACT_WINDOW\":\"\"}}'"`. The table was produced by `verify.py` with the model `haiku`.

## Interfaces used

- [`settings.read`](../docs/DOLLAR_REFERENCE.md#ref-settings-read) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`$.config.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-config-list) · [`mod/hooks/register.ts`](mod/hooks/register.ts)
- [`$.settings.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-settings-read) · [`mod/hooks/register.ts`](mod/hooks/register.ts)

[← 43 Big-read guard](../43-big-read-guard/) · [All demos](../README.md#demos) · [45 Subagent hint →](../45-subagent-hint/)
