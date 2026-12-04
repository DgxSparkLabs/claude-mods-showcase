# 18 Memory: "Survives a reload, survives a restart"

## What you will see

A band above the prompt counts tool calls in three places at once: `module variable`, `this session ($.state)` and `all sessions ($.store)`, plus a `timer` that counts seconds. You ask for two tool calls and all three numbers read 2 (the store also holds counts from earlier sessions). Then the driver edits the mod's source file, changing `const COLOR = 'cyan'` to `'magenta'`. The mod reloads, a line says `tally: reloaded`, and the band turns magenta. The `module variable` falls back to 0. The `$.state` number stays, and so does the timer. After one more call the module variable is 1 and `$.state` is 3. Last, the driver types `/exit` and starts a new session. Now `this session` is 0 and `all sessions` is still 3. One call later it is 4.

![recording](recording.svg)

## What to look at

- The reload moment: `module variable 0 | this session ($.state) 2 | all sessions ($.store) 2`. Two of the three numbers lived through it.
- The timer: it keeps counting after the reload (45s, then 60s), because the mod asks for it again.
- The new session: `module variable 0 | this session ($.state) 0 | all sessions ($.store) 3`. Only the store remembers.
- The color: cyan before the edit, magenta after.

## Plain Claude Code vs with this mod

- Plain: a hook is a shell command that starts and ends on each event. It keeps nothing unless it writes a file itself, and it has no timer and no way to redraw the screen.
- With the mod: the host holds named values for you (`$.state`, kept until the session ends, even across edits of your code), a small store file shared by all sessions (`$.store`), and timers (`$.clock`). Editing the mod while you work does not lose your numbers, and a new session can still read the old ones.
- The part new mod authors get wrong: a normal variable in the file is lost at each reload. Keep anything you draw in `$.state`, and anything you need next week in `$.store`.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(255, 228, 240) 👤 You
      participant You as 👤 You
    end
    box rgb(227, 242, 253) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgb(255, 236, 204) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgb(232, 245, 233) 💾 Host memory
      participant Host as 💾 Host memory
    end
    box rgb(232, 245, 233) 💾 Store file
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

**Step by step**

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

The band is the one thing this mod creates. It shows four numbers with four lifetimes. `tally` is the band's name. `/exit` and the colour edit are done by helper scripts in `seed/`, not by the mod.

The mod keeps one count in four places with four lifetimes. A plain variable dies at a reload. `$.state` lives in the host and survives a reload. `$.store` is a file and survives a restart too. The timer stops at a reload, so each hook asks for it again.

## How it works

- Event `tool.call`: after the tool ran, count one call in a module variable, in `$.state` and in `$.store`.
- `$.state`: the values `calls` and `secs` are declared in `mod/types/index.d.ts` (the contract) and used through `atom`, `read` and `update` from `claude-code`. Reading one while drawing makes the band redraw when it changes.
- `$.store.get` and `$.store.set`: the key `total`, a JSON file of the plugin's own that all sessions share.
- `$.clock.every(5000, ...)`: the timer. The docs say `every` stops at a reload, so `ensureTimer` runs in `session.start`, `prompt.submit` and `tool.call`, and starts it again when the fresh copy of the file has no timer.
- Event `ui.render` for `AbovePrompt`: draws the band.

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

`count` and `ensureTimer` are top-level functions, because functions that take `$` must be.

Notes on the recording:

- The timer ticks every 5 seconds, not every second. The recording tool waits for a quiet screen before it types, and a one-second tick never let it be quiet.
- The edit and the restart come from two small helper scripts in `seed/` that run in a hidden tmux window (`recolor.sh` edits the source file with `sed`; `restart.sh` starts a new `claude` in the same window after `/exit`). They stand in for an editor and a new terminal tab.
- The `all sessions` number shows one call behind for a moment, because the store is written after the state.
- The store file lives in your Claude Code config folder, so a second recording starts at the count the first one left.

## Try it

```
claude --plugin-dir ./18-memory-timers/mod
```

Ask for a tool call such as "Use the Bash tool to run ls". Then change `COLOR` in `18-memory-timers/mod/hooks/register.tsx` and save. Watch the band: one number goes back to 0. Quit and start again to see the last one remain.

## Recorded on

Claude Code 2.1.336, model haiku, 110x36 terminal, by `python3 runner/record.py 18-memory-timers --rows 36`.
