# 18 Memory and timers: "Reload forgets, state remembers"

[← 17 Rewrite what is stored](../17-rewrite-stored/) · [All demos](../README.md#demos) · [19 The model, called by the mod →](../19-model-calls/)

State that survives reload, a store that survives sessions, clocks.

## What you will see

A band above the prompt counts tool calls in three places at once: `module variable`, `this session ($.state)` and `all sessions ($.store)`, plus a `timer` that counts seconds. You ask for two tool calls and all three numbers read 2 (the store also holds counts from earlier sessions). Then the driver edits the mod's source file, changing `const COLOR = 'cyan'` to `'magenta'`. The mod reloads, a line says `tally: reloaded`, and the band turns magenta. The `module variable` falls back to 0. The [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state) number stays, and so does the timer. After one more call the module variable is 1 and [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state) is 3. Last, the driver types `/exit` and starts a new session. Now `this session` is 0 and `all sessions` is still 3. One call later it is 4.

![recording](recording.svg)

## What to look at

- The reload moment: `module variable 0 | this session ($.state) 2 | all sessions ($.store) 2`. Two of the three numbers lived through it.
- The timer: it keeps counting after the reload (45s, then 60s), because the mod asks for it again.
- The new session: `module variable 0 | this session ($.state) 0 | all sessions ($.store) 3`. Only the store remembers.
- The color: cyan before the edit, magenta after.

## Plain Claude Code vs with this mod

- Plain: a hook is a shell command that starts and ends on each event. It keeps nothing unless it writes a file itself, and it has no timer and no way to redraw the screen.
- With the mod: the host holds named values for you ([`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)). They are kept until the session ends, even across edits of your code. It also keeps a small store file shared by all sessions ([`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store)), and timers ([`$.clock`](../docs/DOLLAR_REFERENCE.md#noun-clock)). Editing the mod while you work does not lose your numbers, and a new session can still read the old ones.
- The part new mod authors get wrong: a normal variable in the file is lost at each reload. Keep anything you draw in [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state), and anything you need next week in [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store).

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
    box rgba(76, 175, 80, 0.18) 💾 Host memory
      participant Host as 💾 Host memory
    end
    box rgba(76, 175, 80, 0.18) 💾 Store file
      participant Disk as 💾 Store file
    end
    CC->>Mod: 1. the session opens - session.start
    Mod->>CC: 2. the mod asks for a timer that ticks every 5 seconds - $.clock.every
    Mod->>Host: 3. each tick adds 5 to the seconds count - $.state
    You->>CC: 4. you ask for a tool call
    CC->>Mod: 5. a tool is about to run - tool.call
    Mod->>CC: 6. the mod lets the tool run first - next
    Mod->>Mod: 7. it adds one to a plain variable in the file
    Mod->>Host: 8. it adds one to the session count kept by the host - $.state
    Mod->>Disk: 9. it adds one to the all sessions count in a file - $.store.set
    Mod->>CC: 10. it asks for a redraw - $.ui.invalidate
    CC->>Mod: 11. Claude Code asks what to draw above the prompt - ui.render
    Mod-->>You: 12. the band shows module variable, session, all sessions and timer
    Note over Mod: you edit the mod file and it reloads. The plain variable and the timer are lost
    Host-->>Mod: 13. the session count is still there - $.state
    Disk-->>Mod: 14. the all sessions count is still there - $.store
```

<details>
<summary>Step by step</summary>

1. The session opens, so the mod can set itself up. [`session.start`](../docs/DOLLAR_REFERENCE.md#event-group-session)
2. The mod asks the host for a timer that fires every 5 seconds. A reload stops it, so the mod asks again later. [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#noun-clock)
3. Each tick adds 5 to a seconds count. The host keeps that count, so the timer shows it. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
4. You ask the model to use a tool, for example Bash. [`prompt`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
5. Claude Code tells the mod that a tool is about to run. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
6. The mod lets the tool run before it counts anything. [`next`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
7. The mod adds one to a plain variable in its file. A reload sets it back to 0. `module variable`
8. It adds one to the count the host keeps. The host holds it through a reload, until the session ends. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
9. It adds one to a count in the plugin's own file, shared by all sessions. It survives a restart. [`$.store.set`](../docs/DOLLAR_REFERENCE.md#noun-store)
10. It asks Claude Code to redraw the screen, because a number changed. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#noun-ui)
11. Claude Code asks the mod what to draw above the prompt box. [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui)
12. The mod draws the band with four numbers side by side. [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt)
13. After the reload the host still has the session count, so the number stays. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state)
14. The file still has the all sessions count, even after a new session starts. [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store)

</details>

The band is the one thing this mod creates. It shows four numbers with four lifetimes. `tally` is the band's name. `/exit` and the colour edit are done by helper scripts in `seed/`, not by the mod.

The mod keeps one count in four places with four lifetimes. A plain variable dies at a reload. [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state) lives in the host and survives a reload. [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store) is a file and survives a restart too. The timer stops at a reload, so each hook asks for it again.

## How it works

- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call): after the tool ran, count one call in a module variable, in [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state) and in [`$.store`](../docs/DOLLAR_REFERENCE.md#noun-store).
- [`$.state`](../docs/DOLLAR_REFERENCE.md#noun-state): the values `calls` and `secs` are declared in `mod/types/index.d.ts` (the contract) and used through `atom`, `read` and `update` from `claude-code`. Reading one while drawing makes the band redraw when it changes.
- [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) and [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set): the key `total`, a JSON file of the plugin's own that all sessions share.
- [`$.clock.every(5000, ...)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every): the timer. The docs say `every` stops at a reload, so `ensureTimer` runs in [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start), [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) and [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call), and starts it again when the fresh copy of the file has no timer.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt): draws the band.

Key lines in `mod/hooks/register.tsx`:

```tsx
let moduleCalls = 0   // lost at a reload
const calls = atom({ plugin: 'tally', key: 'calls' } as const, 0)   // kept by the host

async function count($: any): Promise<void> {
  moduleCalls += 1
  await update($, calls, n => n + 1)
  const total = Number((await $.store.get('total')) ?? 0) + 1
  await $.store.set('total', total)
}
```

`count` and `ensureTimer` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./18-memory-timers/mod
```

Ask for a tool call such as "Use the Bash tool to run ls". Then change `COLOR` in `18-memory-timers/mod/hooks/register.tsx` and save. Watch the band: one number goes back to 0. Quit and start again to see the last one remain.

## Limits

- The timer ticks every 5 seconds, not every second. The recording tool waits for a quiet screen before it types, and a one-second tick never let it be quiet.
- The edit and the restart come from two small helper scripts in `seed/`. They run in a hidden tmux window. `recolor.sh` edits the source file with `sed`. `restart.sh` starts a new `claude` in the same window after `/exit`. They stand in for an editor and a new terminal tab.
- The `all sessions` number shows one call behind for a moment, because the store is written after the state.
- The store file lives in your Claude Code config folder, so a second recording starts at the count the first one left.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x36. To record again: `python3 runner/record.py 18-memory-timers --rows 36`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 43](mod/hooks/register.tsx#L43)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 51](mod/hooks/register.tsx#L51)
- [`$.store.get`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-get) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`$.store.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-store-set) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`$.clock.every`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-every) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 56](mod/hooks/register.tsx#L56)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 57](mod/hooks/register.tsx#L57)

[← 17 Rewrite what is stored](../17-rewrite-stored/) · [All demos](../README.md#demos) · [19 The model, called by the mod →](../19-model-calls/)
