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

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model
    participant Disk
    Note over Mod: session.start
    Mod->>CC: $.command.register /files
    You->>CC: rename load in all files
    CC->>Mod: turn.start
    Mod->>Mod: empty the change list
    CC->>Model: request
    loop each Edit Write MultiEdit
        Model->>CC: tool call
        CC->>Mod: tool.call
        Mod->>Disk: $.fs.read before
        Mod->>CC: next e runs the tool
        CC->>Disk: file edited
        Mod->>Disk: $.fs.read after
        Mod->>Mod: keep path before after in state
    end
    You->>CC: /files
    CC->>Mod: command.run
    Mod->>CC: $.ui.open pane
    CC->>Mod: ui.render Pane
    Mod-->>You: one button per file
    You->>Mod: press 2 then r
    Mod->>Disk: $.fs.write old text back
    Mod-->>You: $.ui.toast Reverted
```

The mod sits beside the tool call, not in front of it. For every edit it takes two copies of the file, one before `next(e)` and one after, and keeps both in plugin state. The pane is a view of that list. A revert is a plain write of the old copy. The model is not asked and does not know until its next turn, when it reads the files again.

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
