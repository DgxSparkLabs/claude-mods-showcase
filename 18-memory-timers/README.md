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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Host as Host state
    participant Disk as Plugin store file
    Note over Mod: session.start
    Mod->>CC: $.clock.every 5000
    loop each timer tick
        Mod->>Host: update secs
    end
    You->>CC: prompt
    CC->>Mod: prompt.submit
    Mod->>Mod: ensureTimer
    CC->>Mod: tool.call
    Mod->>CC: next e runs the tool
    Mod->>Mod: module variable plus 1
    Mod->>Host: update calls
    Mod->>Disk: $.store.set total
    Mod->>CC: $.ui.invalidate
    CC->>Mod: ui.render AbovePrompt
    Mod-->>You: four numbers in the band
    Note over Mod: file edited so the mod reloads
    Mod->>Mod: module variable and timer are lost
    Host-->>Mod: state calls and secs survive
    Disk-->>Mod: store total survives
```

The mod keeps one count in four places with four lifetimes. A module variable dies at a reload. `$.state` lives in the host and survives it. `$.store` is a file and survives a restart too. The timer is lost at a reload, so each hook asks for it again. The band shows all four side by side.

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
