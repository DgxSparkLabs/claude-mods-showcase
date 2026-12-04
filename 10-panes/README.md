# 10 Panes: "Keep or revert, per file"

[← 09 Slash commands and settings rows](../09-commands-settings/) · [All demos](../README.md#demos) · [11 Band and cell beside the prompt →](../11-band-cell/)

A framed panel beside the chat with buttons, inputs and selects.

## What you will see

You ask the model to rename the function `load` to `read_config` in all files of a small project. It edits four files: `config.py`, `app.py`, `cli.py` and `tests/test_config.py`. Then you type `/files`. A pane opens and lists the four files, each with its line count (`+2 -2`). You press `2`, then `r`: the row for `app.py` says `REVERTED` and a toast says "Reverted app.py". You press `4`, then `r`: `tests/test_config.py` is reverted too. Esc closes the pane. `git diff --stat` then shows only `cli.py` and `config.py` changed. The model sees the new state on its next turn and says that two files still import `load`.

![recording](recording.svg)

## What to look at

- The pane rows: `1  config.py  +2 -2`, one line per file the model changed in the turn, filled by the turn itself.
- The row of `app.py` after `2`, `r`: it ends with `REVERTED`.
- The last output, `git diff --stat`: two files, not four. The revert happened on disk.
- The model's last message: it noticed that the reverted files no longer match the rest.

## Plain Claude Code vs with this mod

- Plain: `/rewind` goes back for the whole turn, or to an earlier point. You cannot keep three files of a turn and drop one.
- With the mod: the turn fills a panel with its files, and you decide per file with the keyboard. The pane stays up to date as the model edits.
- The demo shows the cost too: a rename that is half reverted breaks the imports. The pane gives the control, it does not judge.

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
    box rgba(156, 39, 176, 0.18) Model
        participant Model as 🧠 Model
    end
    box rgba(76, 175, 80, 0.18) Files
        participant Disk as 💾 Project files
    end
    Mod->>CC: 1. add the slash command files - $.command.register
    You->>CC: 2. you ask for a rename in all files
    CC->>Mod: 3. a new turn starts - turn.start
    Note over Mod: The mod empties its list of changed files
    Model->>CC: 4. the model edits a file
    CC->>Mod: 5. the mod sees the edit coming - tool.call
    Mod->>Disk: 6. copy the file before the edit - $.fs.read
    CC->>Disk: 7. the edit happens
    Mod->>Disk: 8. copy the file after the edit - $.fs.read
    Note over Mod: Steps 4 to 8 repeat for each edited file
    You->>CC: 9. you type slash files
    CC->>Mod: 10. Claude Code asks the mod to run it - command.run
    Mod->>CC: 11. open a pane - $.ui.open
    CC->>Mod: 12. the pane needs its content - ui.render
    Mod-->>You: 13. one button per changed file
    You->>Mod: 14. you press 2 then r
    Mod->>Disk: 15. write the old text back - $.fs.write
    Mod-->>You: 16. a toast says Reverted - $.ui.toast
```

<details>
<summary>Step by step</summary>

1. When the session opens, the mod adds the command `/files`. [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) ([reference](../docs/DOLLAR_REFERENCE.md#noun-command))
2. You ask the model to rename a function in every file.
3. A new turn starts, so the mod throws away the list from the last turn. [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
4. The model asks Claude Code to edit a file with `Edit`, `Write` or `MultiEdit`.
5. Claude Code tells the mod before it runs the tool. The mod stands beside the call and does not block it. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
6. The mod reads the file as it is now. This is the "before" copy. [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) ([reference](../docs/DOLLAR_REFERENCE.md#noun-fs))
7. The mod lets the edit go on. Claude Code changes the file.
8. The mod reads the file again. This is the "after" copy. Both copies stay in plugin state.
9. You type `/files` when you want to review the changes.
10. Claude Code asks the mod to run the command. [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-command))
11. The mod opens a pane, a panel that takes keyboard focus. [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
12. Claude Code asks the mod what to draw in the pane. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
13. The mod draws one button per file, with its line count and its state. Each button has a number as hotkey.
14. You press `2` to pick a file, then `r` to revert it.
15. The mod writes the "before" copy back over the file. The model is not asked. [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write) ([reference](../docs/DOLLAR_REFERENCE.md#noun-fs))
16. A short message appears: "Reverted app.py". [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))

</details>

What the mod creates: `/files` is a slash command that opens the pane. In the pane, `k` keeps the picked file and `r` reverts it.

The mod sits beside the tool call, not in front of it. For every edit it takes two copies of the file, one before and one after, and keeps both. The pane is a view of that list. A revert is a plain write of the old copy. The model does not know until its next turn, when it reads the files again.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) and call [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register): add `/files`.
- Event [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) and call [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open): open the pane with `focus` and `closeOnEscape`. A pane opens from a slash command.
- Event [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start): empty the list of changes for the new turn (main loop only).
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) for `Edit`, `Write` and `MultiEdit`: read the file with [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) before `next(e)` runs the tool, and again after. The first copy is kept in plugin state (`atom`) as the "before" text.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) for the [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane): one [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button) per file with a `hotkey` (`1`, `2`, ...). Pressing it picks the file. Buttons `k` and `r` act on the picked file.
- Revert is [`$.fs.write(path, before)`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write), then [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast).

Key lines in `mod/hooks/register.tsx`:

```tsx
on('tool.call', { tool: ['Edit', 'Write', 'MultiEdit'] }, async ($, e, next) => {
  const before = await textOf($, e.file_path)
  const ran = await next(e)
  const after = await textOf($, e.file_path)
  await update($, changes, list => /* add { path, before, after } once per file */)
  return ran
})
```

`textOf` and `count` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./10-panes/mod
```

Ask for a change over several files, run `/files`, press a number, then `k` or `r`. Esc closes the pane.

## Limits

- A pane opens from a slash command, and the hotkeys work while it has focus, so the demo types `/files`.
- Walking the buttons with the arrows is not reliable in a recording. So each file row has a digit hotkey and the actions have `k` and `r`.
- A file changed by `Bash` (for example `sed -i`) is not listed: the mod sees `Edit`, `Write` and `MultiEdit` only. The prompt tells the model to use the Edit tool.
- The `+2 -2` counts compare lines without their order. That is enough for a one-line summary.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 10-panes --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 32](mod/hooks/register.tsx#L32)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`$.ui.invalidate`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-invalidate) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 61](mod/hooks/register.tsx#L61)
- [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) · [`mod/hooks/register.tsx` line 83](mod/hooks/register.tsx#L83)
- [`$.ui.open`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-open) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) · [`mod/hooks/register.tsx` line 11](mod/hooks/register.tsx#L11)
- [`$.fs.write`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-write) · [`mod/hooks/register.tsx` line 90](mod/hooks/register.tsx#L90)
- [`Pane`](../docs/DOLLAR_REFERENCE.md#ref-pane) · [`mod/hooks/register.tsx` line 60](mod/hooks/register.tsx#L60)
- [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) · [`mod/hooks/register.tsx` line 66](mod/hooks/register.tsx#L66)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`Button`](../docs/DOLLAR_REFERENCE.md#ref-button) · [`mod/hooks/register.tsx` line 74](mod/hooks/register.tsx#L74)

[← 09 Slash commands and settings rows](../09-commands-settings/) · [All demos](../README.md#demos) · [11 Band and cell beside the prompt →](../11-band-cell/)
