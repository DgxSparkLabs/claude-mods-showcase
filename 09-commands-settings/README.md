# 09 Slash commands and settings rows: "Your Makefile, zero-token commands"

[← 08 Custom tools](../08-custom-tools/) · [All demos](../README.md#demos) · [10 Panes →](../10-panes/)

Add `/commands` at run time and guard `/config` rows.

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

- Plain: a custom slash command is a Markdown file. It is a prompt that the model reads and then runs with its tools. That costs a turn and tokens, and the model may word the output its own way. The `/config` list has only the rows the engine ships.
- With the mod: a command is code. It runs the program itself with [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) and prints the result as the command's output. The menu row can be restyled, a settings row can be added, and a change to any row, the engine's own included, can be refused from code.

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
    box rgba(76, 175, 80, 0.18) Files and programs
        participant Disk as 💾 Makefile
        participant Make as 🛠️ make
    end
    CC->>Mod: 1. the session opens - session.start
    Mod->>Disk: 2. read the Makefile - $.fs.read
    Mod->>CC: 3. add one slash command per target - $.command.register
    You->>CC: 4. you type slash make-test
    CC->>Mod: 5. Claude Code asks the mod to run it - command.run
    Mod->>CC: 6. read the quiet setting - $.config.list
    Mod->>Make: 7. run make test - $.process.run
    Make-->>Mod: 8. output and exit code
    Mod-->>CC: 9. print the text, no model turn - command.run answer
    Note over Mod: Answering without passing on means no model turn starts and no token is spent
    CC->>Mod: 10. the menu row is drawn - ui.render
    Mod-->>CC: 11. a green MAKE badge
    You->>CC: 12. you turn quiet mode off while a build runs
    CC->>Mod: 13. the change is offered to the mod - config.set
    Mod-->>CC: 14. refused with the reason
```

<details>
<summary>Step by step</summary>

1. The session opens. The mod gets its first chance to act. [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-session))
2. The mod reads the `Makefile` of the folder to find the targets. [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) ([reference](../docs/DOLLAR_REFERENCE.md#noun-fs))
3. For each target the mod adds a slash command, like `/make-test`. [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) ([reference](../docs/DOLLAR_REFERENCE.md#noun-command))
4. You type one of the new commands.
5. Claude Code does not run it itself. It asks the mod. [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-command))
6. The mod checks whether quiet mode is on, so it knows whether to print the command line. [`$.config.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-config-list) ([reference](../docs/DOLLAR_REFERENCE.md#noun-config))
7. The mod starts the real `make` program with the target name. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) ([reference](../docs/DOLLAR_REFERENCE.md#noun-process))
8. `make` returns its output and an exit code.
9. The mod answers with text: output, exit code, time and `0 tokens`. The model never sees it. [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-command))
10. Claude Code draws each row of the slash menu and offers it to the mod. [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-ui))
11. The mod replaces the row's extra part with a green MAKE badge. Only [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) and [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) are allowed here.
12. You try to switch the quiet setting off with `/config make.quiet=false`, while `/make-build` still runs.
13. Before saving, Claude Code offers the change to the mod. [`config.set`](../docs/DOLLAR_REFERENCE.md#ref-config-set) ([reference](../docs/DOLLAR_REFERENCE.md#event-group-config))
14. The mod says no and gives the reason, because a build is running. The setting stays on.

</details>

What the mod creates: `/make-test`, `/make-lint` and `/make-build` are slash commands that run one Makefile target each. `make.quiet` is a settings row, "Run make in quiet mode", that hides the `$ make ...` line.

The mod turns a Makefile into slash commands. Each command runs a program and prints its text, so no model turn starts and no token is spent. The mod also adds a settings row, with a guard that refuses a change while a build runs.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start): read `Makefile` with [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read), and call [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) once for each target. The name is `make-<target>` (names take letters, digits, `_` and `-`, so a colon is not possible). `immediate: true` lets a command run while another one is busy.
- Event [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run): runs `make` (or `make -s`) with [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) and answers `{ text }`. Answering without calling `next` means the engine starts no turn.
- Event [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) with `component: 'CommandRow'`: draws the badge. Only [`Box`](../docs/DOLLAR_REFERENCE.md#ref-box) and [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) are allowed in this tree.
- The manifest's `userConfig` field `quiet` makes the `/config` row. Event [`config.describe`](../docs/DOLLAR_REFERENCE.md#ref-config-describe) renames it. [`$.config.list()`](../docs/DOLLAR_REFERENCE.md#ref-dollar-config-list) reads its value.
- Event [`config.set`](../docs/DOLLAR_REFERENCE.md#ref-config-set) for the key `make.quiet`: answers `{ deny }` while a build runs.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('config.set', { key: KEY }, ($, e, next) => {
  if (running > 0 && e.value === false) return { deny: `a make command is still running (${running}); try again when it ends` }
  return next(e)
}).catch(($, e, next) => (next.called ? next(e) : { deny: 'config guard failed' }))
```

`targets` and `isQuiet` take `$`. The API needs such helpers at the top level of the module, outside the hooks.

## Try it

```
claude --plugin-dir ./09-commands-settings/mod
```

Start it in a folder that has a `Makefile`. Type `/make`, run a target, then open `/config` and search for `quiet`.

## Limits

- A command name cannot hold a colon, so the commands are `/make-test`, `/make-lint` and `/make-build`.
- Moving through the `/config` menu with the arrow keys was not reliable in tmux (a key landed on the engine's "Claude-drafted feedback" row). So the recording turns the row on with `/config make.quiet=true`, which goes through the same [`config.set`](../docs/DOLLAR_REFERENCE.md#ref-config-set) hook. The menu is used to show that the row is there.
- The command output is plain text, not Markdown code, because the output row printed code fences as they were.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 09-commands-settings --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`ui.render`](../docs/DOLLAR_REFERENCE.md#ref-ui-render) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`command.run`](../docs/DOLLAR_REFERENCE.md#ref-command-run) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`config.set`](../docs/DOLLAR_REFERENCE.md#ref-config-set) · [`mod/hooks/register.tsx` line 59](mod/hooks/register.tsx#L59)
- [`config.describe`](../docs/DOLLAR_REFERENCE.md#ref-config-describe) · [`mod/hooks/register.tsx` line 55](mod/hooks/register.tsx#L55)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 21](mod/hooks/register.tsx#L21)
- [`$.ui.resolve`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-resolve) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`$.command.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-command-register) · [`mod/hooks/register.tsx` line 23](mod/hooks/register.tsx#L23)
- [`$.config.list`](../docs/DOLLAR_REFERENCE.md#ref-dollar-config-list) · [`mod/hooks/register.tsx` line 13](mod/hooks/register.tsx#L13)
- [`$.fs.read`](../docs/DOLLAR_REFERENCE.md#ref-dollar-fs-read) · [`mod/hooks/register.tsx` line 7](mod/hooks/register.tsx#L7)
- [`$.clock.now`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-now) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`CommandRow`](../docs/DOLLAR_REFERENCE.md#ref-commandrow) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`Text`](../docs/DOLLAR_REFERENCE.md#ref-text) · [`mod/hooks/register.tsx` line 51](mod/hooks/register.tsx#L51)

[← 08 Custom tools](../08-custom-tools/) · [All demos](../README.md#demos) · [10 Panes →](../10-panes/)
