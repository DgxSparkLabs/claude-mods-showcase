# 09 Slash commands and settings rows: "Your Makefile, as commands"

## What you will see

You type `/make` and the menu lists three commands with a green MAKE badge: `/make-test`, `/make-lint` and `/make-build`. The mod read them from the `Makefile` of the folder. You run `/make-test`: the output of `make test` prints under the command, with the exit code, the time and `0 tokens`. No model turn runs. You run `/make-lint`. You open `/config`, search for `quiet`, and find the row "Run make in quiet mode", next to the engine's own rows and marked with the mod's name. You switch it on with `/config make.quiet=true`, and `/make-test` now prints without the `$ make test` line. Last, you start `/make-build` (it takes 14 seconds) and try to switch quiet mode off while it runs. The settings change is refused, and the line says why.

![recording](recording.svg)

## What to look at

- The menu after `/make`: three rows with a MAKE badge. The badge comes from the mod, the descriptions come from the `Makefile` targets.
- The first `/make-test`: the output starts with `$ make test`, and ends with `0 tokens`. The model never saw it.
- The `/config` search for `quiet`: the row "Run make in quiet mode · make" sits in the engine's own settings list.
- The second `/make-test`: the same output, without the `$ make test` line.
- The refusal while `/make-build` runs: "Couldn't save quiet: a make command is still running (1); try again when it ends". When the build ends, its output prints.

## Plain Claude Code vs with this mod

- Plain: a custom slash command is a Markdown file. It is a prompt that the model reads and then runs with its tools, so it costs a turn and tokens, and the model may word the output its own way. The `/config` list has only the rows the engine ships.
- With the mod: a command is code. It runs the program itself with `$.process.run` and prints the result as the command's output. The menu row can be restyled, a settings row can be added, and a change to any row, the engine's own included, can be refused from code.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Disk as Makefile
    participant Make as make process
    CC->>Mod: session.start
    Mod->>Disk: $.fs.read Makefile
    Mod->>CC: $.command.register make-target per target
    You->>CC: run slash make-test
    CC->>Mod: command.run
    Mod->>CC: $.config.list to read make.quiet
    Mod->>Make: $.process.run make test
    Make-->>Mod: output and exit code
    Mod-->>CC: text with exit, time and 0 tokens
    CC->>Mod: ui.render CommandRow gives the MAKE badge
    You->>CC: set make.quiet to false during a build
    CC->>Mod: config.set
    alt a make command is running
        Mod-->>CC: deny with the reason
    else none running
        Mod->>CC: next e
    end
```

The mod turns a Makefile into slash commands. Each command runs code and prints text, so no model turn starts and no token is spent. The mod also adds a settings row, and a guard on it that refuses a change while a build runs.

## How it works

- Event `session.start`: read `Makefile` with `$.fs.read`, and call `$.command.register` once for each target. The name is `make-<target>` (names take letters, digits, `_` and `-`, so a colon is not possible). `immediate: true` lets a command run while another one is busy.
- Event `command.run`: runs `make` (or `make -s`) with `$.process.run` and answers `{ text }`. Answering without calling `next` means the engine starts no turn.
- Event `ui.render` with `component: 'CommandRow'`: draws the badge. Only `Box` and `Text` are allowed in this tree.
- The manifest's `userConfig` field `quiet` makes the `/config` row. Event `config.describe` renames it. `$.config.list()` reads its value.
- Event `config.set` for the key `make.quiet`: answers `{ deny }` while a build runs.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('config.set', { key: KEY }, ($, e, next) => {
  if (running > 0 && e.value === false) return { deny: `a make command is still running (${running}); try again when it ends` }
  return next(e)
}).catch(($, e, next) => (next.called ? next(e) : { deny: 'config guard failed' }))
```

`targets` and `isQuiet` are top-level functions, because functions that take `$` must be.

Things that differ from the first plan:

- The plan used `/make:test`. A command name cannot hold a colon, so the commands are `/make-test`, `/make-lint` and `/make-build`.
- In the trial, moving through the `/config` menu with the arrow keys was not reliable in tmux (a key landed on the engine's "Claude-drafted feedback" row instead). So the recording turns the row on with `/config make.quiet=true`, which goes through the same `config.set` hook. The menu is used to show that the row is there.
- The command output is plain text, not Markdown code, because the output row printed code fences as they were.

## Try it

```
claude --plugin-dir ./09-commands-settings/mod
```

Start it in a folder that has a `Makefile`. Type `/make`, run a target, then open `/config` and search for `quiet`.

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 09-commands-settings --rows 44`.
