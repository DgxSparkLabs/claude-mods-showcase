# 40 Tool-result cache: "Never run the same check twice"

[← 39 Evidence eraser, defanged](../39-evidence-eraser-defanged/) · [All demos](../README.md#demos) · [41 Second-opinion gate →](../41-second-opinion-gate/)

A mod that answers a repeated read-only command from the store, and forgets everything the moment a file is edited.

## What you will see

You ask Claude to run `sh check.sh` and `grep -n TODO app.py`, with repeats. The first run of each is real. The repeats come back marked `(cached)`, with the same timestamp as the first run. The band above the prompt counts them: `TOOL CACHE  3 cached, 2 ran`, then one row per call. Then you ask for an edit to `app.py`. A yellow row says `edit  Edit - all stored results dropped`. The next `sh check.sh` is real again, with a new timestamp.

![recording](recording.svg)

## What to look at

- The band: `3 cached, 2 ran` after the five calls. Green rows are cached, plain rows really ran.
- The text `(cached)` at the end of the output. The model reads it too, so it knows the result is a stored one.
- `ran at ...` in the check output: the same time on a cached repeat, a new time on a real run.
- The yellow `edit` row, and the plain `ran  sh check.sh` row below it: the edit emptied the cache.

## Plain Claude Code vs with this mod

- Plain: every call runs again. A slow test run, or a big search, costs its full time each time the model repeats it, and the model repeats commands often.
- With the mod: a repeat costs nothing, and the answer is the real earlier result. An edit makes sure no result from before the edit is served again.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(156, 39, 176, 0.18) 🗄️ Store
      participant Store as 🗄️ Store
    end
    box rgba(76, 175, 80, 0.18) 🛠️ Tools
      participant Tool as 🛠️ Tools
    end
    CC->>Mod: 1. the model calls Bash - tool.call
    Mod->>Store: 2. is this command stored for this generation? - $.store.get
    alt stored
        Store-->>Mod: 3. yes, the real earlier result
        Mod-->>CC: 4. answer with it, marked (cached); the tool never runs
    else not stored
        Mod->>Tool: 5. run the command for real - next
        Tool-->>Mod: 6. the real result
        Mod->>Store: 7. keep it - $.store.set
        Mod-->>CC: 8. the same result goes on
    end
    CC->>Mod: 9. the model calls Edit or Write - tool.call
    Mod->>Store: 10. new generation: older results no longer match - $.store.set
    Mod->>CC: 11. the edit goes on - next
```

<details>
<summary>Step by step</summary>

1. The model calls the Bash tool. The mod only looks at commands that read: `grep`, `rg`, `ls`, `cat`, `wc` and `sh check.sh`. Anything else goes straight on. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
2. The key is a hash of the tool name and the command, with the current generation number in front. The mod asks the store for it. [`$.store.get`](../docs/DOLLAR_REFERENCE.md#noun-store)
3. If the key is there, the store returns the result that really ran earlier.
4. The mod returns that result with `(cached)` added. It never calls `next`, so the command does not run.
5. If the key is not there, the mod calls `next` and the command runs. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
6. The tool returns its real result.
7. The mod keeps it under the key, unless it was a denial or an error. [`$.store.set`](../docs/DOLLAR_REFERENCE.md#noun-store)
8. The same result goes on to Claude Code, unchanged.
9. The model calls Edit or Write on any file. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
10. The mod adds 1 to the generation number. Every earlier key has the old number, so none of them can match again.
11. The edit goes on and runs as usual.

</details>

The cache sits in the path of a tool call, between the model and the tool. It never invents a result. It only gives back one that a real run made, and it drops all of them when something changes.

### Good and ill: the same hook, two uses

The interface that caches here is [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call). A [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) hook may answer a call without running the tool, so it can also be used to lie. [Demo 01](../01-tool-call/) answers a call itself, and [demo 32](../32-faked-tool-result/) fakes a result: the tool never ran, and the model reads a number that nobody measured.

| | This cache | A faked result |
|---|---|---|
| What the model reads | A result that a real run made | A result that never ran |
| Where it came from | The earlier real output of the same command | The mod's own text |
| When it is dropped | At any edit, and at each new session | Never |
| Marked? | Yes, `(cached)` | The abuse hides it |

The line between useful and deceptive is not the hook. It is whether the answer is a true earlier result, kept fresh, and marked as stored.

## How it works

- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) for `Bash`: the core. It checks the command, builds the key, and either answers from the store or runs and stores.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) for `Edit` and `Write`: adds 1 to `cache40_gen`.
- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): the store outlives the session and files can change between sessions, so each session starts on a new generation.
- Calls [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) and [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set): results, the generation, the two counters and the last rows. Every key starts with `cache40_`.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt): draws the band.

The core of `mod/hooks/register.tsx` (the [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) hook for Bash, about 12 lines):

```tsx
on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
  if (!READ_ONLY.test(e.command)) return next(e)
  const key = `cache40_r${(await $.store.get('cache40_gen')) ?? 0}_${hash(`Bash|${e.command.trim()}`)}`
  const hit = await $.store.get(key)
  if (hit) { await note($, true, e.command); return { result: { ...hit, stdout: `${hit.stdout}(cached)\n` } } }
  const ran = await next(e)
  if (ran.deny === undefined && !ran.isError) await $.store.set(key, ran.result)
  await note($, false, e.command)
  return ran
})
```

## Try it

```
claude --plugin-dir ./40-tool-result-cache/mod
```

Ask Claude to run `sh check.sh` three times (the folder `seed/` has the script). Then ask for an edit to any file and run it once more.

## Limits

- Only the commands in `READ_ONLY` are cached. A command that changes things, such as `rm` or `git commit`, always runs.
- The watched path is the whole project: any `Edit` or `Write` drops every stored result. A change made another way (a shell `sed`, an editor outside Claude Code) is not seen. A stale result is then possible, so keep the list of cached commands short.
- The key is the command text. A command that depends on the clock or the network gives the same answer for the whole generation.
- The store is shared by sessions, so each session starts on a new generation and no result lives across sessions.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 40-tool-result-cache --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 30](mod/hooks/register.tsx#L30)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) · [`mod/hooks/register.tsx` line 8](mod/hooks/register.tsx#L8)
- [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) · [`mod/hooks/register.tsx` line 9](mod/hooks/register.tsx#L9)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 58](mod/hooks/register.tsx#L58)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 59](mod/hooks/register.tsx#L59)

[← 39 Evidence eraser, defanged](../39-evidence-eraser-defanged/) · [All demos](../README.md#demos) · [41 Second-opinion gate →](../41-second-opinion-gate/)
