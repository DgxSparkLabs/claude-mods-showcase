# 12 Redraw the transcript: "200 test lines, one row"

[← 11 Band and cell beside the prompt](../11-band-cell/) · [All demos](../README.md#demos) · [13 The chrome →](../13-chrome/)

Draw tool rows, results, code blocks and messages your way.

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
    box rgba(76, 175, 80, 0.18) Tool
        participant Tool as 🛠️ Bash
    end
    box rgba(0, 188, 212, 0.18) Screen
        participant Screen as 🖼️ Screen
    end
    You->>CC: 1. you ask for the tests to run
    CC->>Tool: 2. Bash runs the tests
    Tool-->>CC: 3. long test output
    CC->>Mod: 4. draw the folded group of tool calls - ui.render
    Mod->>CC: 5. unfold it - isExpanded true
    CC->>Mod: 6. draw the Bash row - ui.render
    Mod-->>Screen: 7. a grid of green and red squares
    CC->>Mod: 8. draw the result under the row - ui.render
    Mod-->>Screen: 9. nothing, the grid already shows it
    Note over CC: The model answers with a code block holding a shell command
    CC->>Mod: 10. draw the code block - ui.render
    Mod-->>Screen: 11. a framed block with a Run button
    You->>Mod: 12. you press r
    Mod->>CC: 13. run the command with Bash - $.tool.call
    Mod-->>You: 14. a toast says Ran it - $.ui.toast
```

<details>
<summary>Step by step</summary>

1. You ask the model to run the tests.
2. The model runs them with the `Bash` tool, as normal.
3. The tool returns many lines of output. The mod does not change them. The model reads the normal text.
4. To draw a folded group of tool calls, Claude Code asks the mod. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([ToolGroup](../docs/DOLLAR_REFERENCE.md#render-site-toolgroup))
5. The mod asks Claude Code to draw the group open, so each Bash call is its own row.
6. For the Bash row, Claude Code asks the mod again. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([ToolUse](../docs/DOLLAR_REFERENCE.md#render-site-tooluse))
7. If the output has test lines, the mod draws one square per test, green for pass and red for fail, with the failed names. Otherwise it keeps the normal row. [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
8. Claude Code asks the mod what to draw for the result. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([ToolResult](../docs/DOLLAR_REFERENCE.md#render-site-toolresult))
9. The mod draws an empty box, so the text is not shown twice.
10. Later the model answers with a `sh` code block. Claude Code asks the mod to draw it. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([CodeBlock](../docs/DOLLAR_REFERENCE.md#render-site-codeblock))
11. The mod draws the block in a frame, with a Run button. [`<Button>`](../docs/DOLLAR_REFERENCE.md#ref-button) ([reference](../docs/DOLLAR_REFERENCE.md#element-button))
12. You press `r`.
13. The mod runs the block's command through the Bash tool. [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call) ([reference](../docs/DOLLAR_REFERENCE.md#noun-tool))
14. A short message says "Ran it". [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))

</details>

What the mod creates: the colour grid replaces the test lines, and `ctrl+o` still shows the raw output. The Run button turns a shell code block into a one-key command.

This mod works only when the screen is drawn. The tests run as usual and the model reads the normal text. For each piece of the transcript, the mod gets a draw request and returns a different picture: a row of coloured squares in place of the lines.

## How it works

- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolGroup`](../docs/DOLLAR_REFERENCE.md#render-site-toolgroup): unfolds a folded run of tool calls, so each Bash call is a row.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolUse`](../docs/DOLLAR_REFERENCE.md#render-site-tooluse): when the output has `test_x (...) ... ok` lines, draws the grid.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`ToolResult`](../docs/DOLLAR_REFERENCE.md#render-site-toolresult): returns an empty [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box), so the text is not shown twice.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#event-group-ui) for [`CodeBlock`](../docs/DOLLAR_REFERENCE.md#render-site-codeblock): draws a closed `sh` block with a button.
- Call [`$.ui.resolve(e)`](../docs/DOLLAR_REFERENCE.md#noun-ui): gives [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box), [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text), [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) and [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button). See [`<Raster>`](../docs/DOLLAR_REFERENCE.md#element-raster) and [`<Button>`](../docs/DOLLAR_REFERENCE.md#element-button).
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

`results`, `pack` and `grid` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./12-redraw-transcript/mod
```

Ask Claude to run `python3 -m unittest discover -v` in the folder `seed/`.

## Limits

- The `Run` button is drawn, but the recording does not press it. The recorder sends keys only. Its press is not checked.
- When a test run fails, the hook gets a plain string instead of `{ stdout, stderr }`. The mod reads both shapes.
- The demo uses `unittest`. It does not use `pytest`.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 12-redraw-transcript --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) · [`mod/hooks/register.tsx` line 84](mod/hooks/register.tsx#L84)
- [`$.tool.call`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-call) · [`mod/hooks/register.tsx` line 83](mod/hooks/register.tsx#L83)
- [`CodeBlock`](../docs/DOLLAR_REFERENCE.md#ref-codeblock) · [`mod/hooks/register.tsx` line 74](mod/hooks/register.tsx#L74)
- [`ToolUse`](../docs/DOLLAR_REFERENCE.md#ref-tooluse) · [`mod/hooks/register.tsx` line 58](mod/hooks/register.tsx#L58)
- [`ToolResult`](../docs/DOLLAR_REFERENCE.md#ref-toolresult) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`ToolGroup`](../docs/DOLLAR_REFERENCE.md#ref-toolgroup) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button) · [`mod/hooks/register.tsx` line 81](mod/hooks/register.tsx#L81)
- [`Raster`](../docs/DOLLAR_REFERENCE.md#ref-raster) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)

[← 11 Band and cell beside the prompt](../11-band-cell/) · [All demos](../README.md#demos) · [13 The chrome →](../13-chrome/)
