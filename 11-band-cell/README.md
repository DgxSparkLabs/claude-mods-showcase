# 11 The band and the cell: "Footprints"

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

Known limits:

- A Bash command that succeeds gets the grey chip of a read. The mod does not tell a read from a harmless command.
- The cost cell is the engine's estimate since you sent the prompt. It can lag one request behind.
- The red rule also matches "Error" or "Traceback" in the output, even when the exit code is 0.
- The `Write` tool has a chip, but the recording does not use it. It is not tested.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Tool
    participant Screen
    You->>CC: prompt
    CC->>Mod: prompt.submit
    Mod->>Mod: clear chips
    Mod->>CC: $.session.usage start cost
    loop each Read Edit Write Bash
        CC->>Mod: tool.call
        Mod->>Tool: next e runs the tool
        Tool-->>Mod: result or error
        Mod->>Mod: add chip r w or red
        Mod->>CC: $.session.usage
        Mod->>CC: $.ui.invalidate
    end
    CC->>Mod: ui.render AbovePrompt
    Mod-->>Screen: footprints chips
    CC->>Mod: ui.render BesidePrompt
    Mod-->>Screen: cost cell
    CC->>Mod: turn.complete
    Mod->>CC: $.session.usage last cost
```

The mod never changes what a tool does. It lets `next(e)` run the tool, looks at the result, and writes one small chip into plugin state. Two render sites read that state: the row above the prompt box and the cell beside it. The cost is the session estimate minus the value noted at `prompt.submit`.

## How it works

- Event [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#event-group-prompt): clears the chips and notes the session cost at the start.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool) with matchers `Read`, `Edit`, `Write` and `Bash`: runs the tool with `next(e)`, then adds a chip.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn): reads the cost one more time.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`AbovePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-aboveprompt): draws the band.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`BesidePrompt`](../docs/DOLLAR_REFERENCE.md#render-site-besideprompt): draws the cost cell.
- Call [`$.session.usage()`](../docs/DOLLAR_REFERENCE.md#noun-session): returns the session cost estimate.
- Call [`$.ui.invalidate('ui.render')`](../docs/DOLLAR_REFERENCE.md#noun-ui): asks the band and the cell to redraw.
- Call [`$.ui.resolve(e)`](../docs/DOLLAR_REFERENCE.md#noun-ui): gives `Box` and `Text` for this surface. See [`<Box>`](../docs/DOLLAR_REFERENCE.md#element-box) and [`<Text>`](../docs/DOLLAR_REFERENCE.md#element-text).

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

`addChip` and `refreshCost` are top-level functions, because functions that take `$` must be.

## Try it

```
claude --plugin-dir ./11-band-cell/mod
```

Ask Claude to read a file, run a command and edit the file. Use the files in `seed/`.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 11-band-cell --rows 44`.
