# 12 Redraw the transcript: "Test output, as a grid"

## What you will see

You ask Claude to run `python3 -m unittest discover -v`. The Bash row is not text. It is one line of 36 squares, one per test, green or red. Under it you read `36 tests, 5 failed` and the names of the five failed tests. Then you ask for a fix and a second run. The grid is now all green: `36 tests, 0 failed`. Last, Claude answers with a shell command in a code block, and the block is drawn with a `[ Run ]` button.

![recording](recording.svg)

## What to look at

- The grid line of squares under `Bash(python3 -m unittest discover -v)`.
- The summary `36 tests, 5 failed`, then one line per failed test: `x test_dash_kept`, `x test_end_dash`, `x test_start_dash`, `x test_tab`, `x test_underscore`.
- The dim line `drawn by testgrid (ctrl+o shows the raw output)`.
- After the fix: `36 tests, 0 failed`.
- The code block `$ python3 -m unittest -v tests/test_slug.py` with a `[ Run ]` button.

## Plain Claude Code vs with this mod

- Plain: the Bash row prints the output text. A verbose test run is 36 lines or more.
- With the mod: the row is a different tree, not a recolored one. The run becomes one line you read at a glance.
- The raw output is still there. `ctrl+o` shows it.

Known limits:

- The `Run` button is drawn, but the recording does not press it. The recorder sends keys only. Its press is not checked.
- When a test run fails, the hook gets a plain string instead of `{ stdout, stderr }`. The mod reads both shapes.
- The demo uses `unittest`. It does not use `pytest`.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Tool as Bash
    participant Screen
    You->>CC: run the unittest command
    CC->>Tool: Bash runs the tests
    Tool-->>CC: verbose test output
    CC->>Mod: ui.render ToolGroup
    Mod->>CC: next with isExpanded true
    CC->>Mod: ui.render ToolUse
    alt output has test lines
        Mod-->>Screen: Raster grid and failed names
    else no test lines
        Mod->>CC: next e default row
    end
    CC->>Mod: ui.render ToolResult
    Mod-->>Screen: empty Box so no second copy
    Note over CC: model answers with an sh block
    CC->>Mod: ui.render CodeBlock
    Mod-->>Screen: framed block with Run button
    You->>Mod: press r
    Mod->>CC: $.tool.call Bash
    Mod-->>You: $.ui.toast Ran it
```

This mod works only at draw time. The tests run as usual and the model reads the normal text. The mod receives the render request for each piece of the transcript and returns a different tree, a row of colored squares in place of the lines. The raw output is untouched, so `ctrl+o` still shows it.

## How it works

- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolGroup`](../docs/DOLLAR_REFERENCE.md#render-site-toolgroup): unfolds a folded run of tool calls, so each Bash call is a row.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolUse`](../docs/DOLLAR_REFERENCE.md#render-site-tooluse): when the output has `test_x (...) ... ok` lines, draws the grid.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolResult`](../docs/DOLLAR_REFERENCE.md#render-site-toolresult): returns an empty `Box`, so the text is not shown twice.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`CodeBlock`](../docs/DOLLAR_REFERENCE.md#render-site-codeblock): draws a closed `sh` block with a button.
- Call [`$.ui.resolve(e)`](../docs/DOLLAR_REFERENCE.md#noun-ui): gives `Box`, `Text`, `Raster` and `Button`. See [`<Raster>`](../docs/DOLLAR_REFERENCE.md#element-raster) and [`<Button>`](../docs/DOLLAR_REFERENCE.md#element-button).
- Call [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#noun-tool): the button runs the command through the Bash tool.
- Call [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#noun-ui): says "Ran it" after the button runs.

Key lines in `mod/hooks/register.tsx`:

```tsx
words[i * 3] = 0x25a0 // a filled square
words[i * 3 + 1] = r.ok ? GREEN : RED
```

```tsx
<Raster key="grid" columns={rows.length} rows={1} cells={pack(rows, rows.length)} />
```

```tsx
await $.tool.call({ tool: 'Bash', command: p.source.trim() })
$.ui.toast('Ran it')
```

`results`, `pack` and `grid` are top-level functions, because functions that take `$` must be.

## Try it

```
claude --plugin-dir ./12-redraw-transcript/mod
```

Ask Claude to run `python3 -m unittest discover -v` in the folder `seed/`.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 12-redraw-transcript --rows 44`.
