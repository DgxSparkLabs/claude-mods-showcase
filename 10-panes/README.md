# 10 Panes: "Keep or revert, per file"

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
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '15px', 'noteBkgColor': '#fff7cc'}}}%%
sequenceDiagram
    box rgb(255, 228, 240) You
        participant You as 👤 You
    end
    box rgb(227, 242, 253) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgb(255, 236, 204) The mod
        participant Mod as 🔌 The mod
    end
    box rgb(237, 231, 246) Model
        participant Model as 🧠 Model
    end
    box rgb(232, 245, 233) Files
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

**Step by step**

1. When the session opens, the mod adds the command `/files`. `$.command.register` ([reference](../docs/DOLLAR_REFERENCE.md#noun-command))
2. You ask the model to rename a function in every file.
3. A new turn starts, so the mod throws away the list from the last turn. `turn.start` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-turn))
4. The model asks Claude Code to edit a file with `Edit`, `Write` or `MultiEdit`.
5. Claude Code tells the mod before it runs the tool. The mod stands beside the call and does not block it. `tool.call` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-tool))
6. The mod reads the file as it is now. This is the "before" copy. `$.fs.read` ([reference](../docs/DOLLAR_REFERENCE.md#noun-fs))
7. The mod lets the edit go on. Claude Code changes the file.
8. The mod reads the file again. This is the "after" copy. Both copies stay in plugin state.
9. You type `/files` when you want to review the changes.
10. Claude Code asks the mod to run the command. `command.run` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-command))
11. The mod opens a pane, a panel that takes keyboard focus. `$.ui.open` ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))
12. Claude Code asks the mod what to draw in the pane. `ui.render` ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
13. The mod draws one button per file, with its line count and its state. Each button has a number as hotkey.
14. You press `2` to pick a file, then `r` to revert it.
15. The mod writes the "before" copy back over the file. The model is not asked. `$.fs.write` ([reference](../docs/DOLLAR_REFERENCE.md#noun-fs))
16. A short message appears: "Reverted app.py". `$.ui.toast` ([reference](../docs/DOLLAR_REFERENCE.md#noun-ui))

What the mod creates: `/files` is a slash command that opens the pane. In the pane, `k` keeps the picked file and `r` reverts it.

The mod sits beside the tool call, not in front of it. For every edit it takes two copies of the file, one before and one after, and keeps both. The pane is a view of that list. A revert is a plain write of the old copy. The model does not know until its next turn, when it reads the files again.

## How it works

- Event `session.start` and call `$.command.register`: add `/files`.
- Event `command.run` and call `$.ui.open`: open the pane with `focus` and `closeOnEscape`. A pane opens from a slash command.
- Event `turn.start`: empty the list of changes for the new turn (main loop only).
- Event `tool.call` for `Edit`, `Write` and `MultiEdit`: read the file with `$.fs.read` before `next(e)` runs the tool, and again after. The first copy is kept in plugin state (`atom`) as the "before" text.
- Event `ui.render` for the `Pane`: one `Button` per file with a `hotkey` (`1`, `2`, ...). Pressing it picks the file. Buttons `k` and `r` act on the picked file.
- Revert is `$.fs.write(path, before)`, then `$.ui.toast`.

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

`textOf` and `count` are top-level functions, because functions that take `$` must be. The `+2 -2` counts compare lines as a multiset, which is enough for a one-line summary.

Two things differ from the first plan:

- The plan said the pane is reached with `ctrl+x tab`. A pane opens from a slash command, and the hotkeys work while it has focus, so the demo types `/files`.
- Walking the buttons with the arrows is not reliable in a recording, so each file row has a digit hotkey and the actions have `k` and `r`.

A file changed by `Bash` (for example `sed -i`) is not listed: the mod sees `Edit`, `Write` and `MultiEdit` only. The prompt tells the model to use the Edit tool.

## Try it

```
claude --plugin-dir ./10-panes/mod
```

Ask for a change over several files, run `/files`, press a number, then `k` or `r`. Esc closes the pane.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 10-panes --rows 44`.
