# 11 Band and cell beside the prompt: "The turn's trail, always visible"

[← 10 Panes](../10-panes/) · [All demos](../README.md#demos) · [12 Redraw the transcript →](../12-redraw-transcript/)

A live row above the prompt and a small cell next to it.

## What you will see

You ask Claude to read `config.py`, run `check_config.py` (it fails), edit `config.py`, and run the check again. Above the prompt box a row named `footprints` fills with one chip per step: `[r config.py]` for the read, `[! python3 check_config.py]` for the failed run, then `[w config.py]` for the edit. Beside the prompt box a small cell shows the cost of this turn, first `$0.0030`, later `$0.0043`.

![recording](recording.svg)

## What to look at

- The row `footprints [r config.py]` appears as soon as the Read finishes. The tool rows above it scroll away. The band stays.
- The failed command shows as `[! python3 check_config.py]`. The mod draws it red.
- After the edit the row shows `[w config.py]`.
- The cell beside the prompt starts at `$0.0030` and grows to `$0.0043` as the turn goes on.
- The last command, run after the fix, shows as `[r python3 check_config.py]`.

## Plain Claude Code vs with this mod

- Plain: each tool call is a row in the transcript. In a long turn the rows scroll away and the cost is not in sight.
- With the mod: one row above the prompt keeps the trail of files and commands in order. A cell beside the prompt keeps the cost.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant Mod as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Tools
        participant Tool as 🛠️ Read Edit Write Bash
    end
    box rgba(0, 188, 212, 0.18) Screen
        participant Screen as 🖼️ Screen
    end
    You->>CC: 1. you send a prompt
    CC->>Mod: 2. the mod sees it first - prompt.submit
    Mod->>CC: 3. note the cost so far - $.session.usage
    Note over Mod: The cost shown later is the session cost minus this starting value
    CC->>Mod: 4. the model uses a tool - tool.call
    Mod->>Tool: 5. let the tool run as normal
    Tool-->>Mod: 6. result or error
    Mod->>CC: 7. read the new cost - $.session.usage
    Mod->>CC: 8. ask for a redraw - $.ui.invalidate
    Note over Mod: Steps 4 to 8 repeat for each tool call
    CC->>Mod: 9. the row above the prompt needs drawing - ui.render
    Mod-->>Screen: 10. one small chip per tool call
    CC->>Mod: 11. the cell beside the prompt needs drawing - ui.render
    Mod-->>Screen: 12. the cost of this turn
    CC->>Mod: 13. the turn ends - turn.complete
    Mod->>CC: 14. read the final cost - $.session.usage
```

<details>
<summary>Step by step</summary>

1. You send a prompt.
2. Before the model gets it, Claude Code tells the mod. The mod clears the chips of the last prompt. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-prompt))
3. The mod asks for the session cost so far and remembers it. [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) ([reference](../docs/DOLLAR_REFERENCE.md#noun-session))
4. The model calls `Read`, `Edit`, `Write` or `Bash`. Claude Code tells the mod. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
5. The mod does not change the tool. It lets it run.
6. The tool answers with a result or an error.
7. The mod adds one chip: grey `r` for a read, yellow `w` for a write, red `!` for a failure. It reads the cost again.
8. The mod asks Claude Code to redraw the screen. [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
9. Claude Code asks the mod what to draw above the prompt box. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui), [AbovePrompt](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt))
10. The mod answers with the band of chips, called "footprints".
11. Claude Code asks what to draw beside the prompt box. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([BesidePrompt](../docs/DOLLAR_REFERENCE.md#render-site-besideprompt))
12. The mod answers with the cost cell, a green number that grows.
13. The turn ends. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
14. The mod reads the cost one last time, so the cell shows the final number.

</details>

What the mod creates: the "footprints" band is a row of chips, one per tool call, above the prompt. The cost cell is the price of the current turn.

The mod never changes what a tool does. It lets the tool run, looks at the result, and writes one small chip into plugin state. Two places on the screen read that state: the row above the prompt box and the cell beside it.

## How it works

- Event [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt): clears the chips and notes the session cost at the start.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool) with matchers `Read`, `Edit`, `Write` and `Bash`: runs the tool with `next(e)`, then adds a chip.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn): reads the cost one more time.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt): draws the band.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`BesidePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-besideprompt): draws the cost cell.
- Call [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#noun-session): returns the session cost estimate.
- Call [`$.ui.invalidate('ui.render')`](../docs/DOLLAR_REFERENCE.md#noun-ui): asks the band and the cell to redraw.
- Call [`$.ui.resolve(e)`](../docs/DOLLAR_REFERENCE.md#noun-ui): gives [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) and [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) for this surface. See [`<Box>`](../docs/DOLLAR_REFERENCE.md#element-box) and [`<Text>`](../docs/DOLLAR_REFERENCE.md#element-text).

Key lines in `mod/hooks/register.tsx`:

```tsx
on('tool.call', { tool: 'Edit' }, async ($, e, next) => {
  const out = await next(e)
  await addChip($, { kind: out.isError ? 'fail' : 'write', label: base(e.file_path) })
  return out
})
```

```tsx
const v = await read($, usd)
if (e.props.maxColumns < 8 || v === 0) return next(e)
return <Text color="green" bold>${v.toFixed(4)}</Text>
```

`addChip` and `refreshCost` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./11-band-cell/mod
```

Ask Claude to read a file, run a command and edit the file. Use the files in `seed/`.

## Limits

- A Bash command that succeeds gets the grey chip of a read. The mod does not tell a read from a harmless command.
- The cost cell is the engine's estimate since you sent the prompt. It can lag one request behind.
- The red rule also matches "Error" or "Traceback" in the output, even when the exit code is 0.
- The `Write` tool has a chip, but the recording does not use it. It is not tested.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 11-band-cell --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 59](mod/hooks/register.tsx#L59)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 68](mod/hooks/register.tsx#L68)
- [`$.session.usage`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-usage) · [`mod/hooks/register.tsx` line 18](mod/hooks/register.tsx#L18)
- [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#ref-aboveprompt) · [`mod/hooks/register.tsx` line 65](mod/hooks/register.tsx#L65)
- [`BesidePrompt`](../docs/DOLLAR_REFERENCE.md#ref-besideprompt) · [`mod/hooks/register.tsx` line 80](mod/hooks/register.tsx#L80)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 70](mod/hooks/register.tsx#L70)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 71](mod/hooks/register.tsx#L71)

[← 10 Panes](../10-panes/) · [All demos](../README.md#demos) · [12 Redraw the transcript →](../12-redraw-transcript/)
