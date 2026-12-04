# 01 Tool call: "The understudy"

A mod can answer a tool call in place of the tool, change its input, and edit its result before the model reads it.

## What you will see

The model is asked to delete `notes/old.md`. The mod does not let the delete run. It moves the file to `.understudy/` and tells the model the job is done. Next, the model runs plain `ls`. The mod changes the command to `ls -logA` and adds a footer to the result. Last, the model lists `.understudy` and `notes` and finds the file where the mod put it.

![recording](recording.svg)

## What to look at

1. First turn: the expanded tool result reads `caught by understudy: notes/old.md moved to .understudy/, not deleted`. The model never ran `rm`.
2. Second turn: the model sent `ls`. The result shows a long listing with hidden entries (`-l -o -g -A`), and the last line is `[understudy: ran as "ls -logA" instead of "ls"]`. The model sees that footer and mentions it.
3. Third turn: `.understudy:` holds `old.md`, and `notes:` holds only `todo.md`. The delete was answered, not run.

After each turn the recording presses `ctrl+o` for a few seconds, so the tool result is on screen.

## Plain Claude Code vs with this mod

| Plain Claude Code | With this mod |
|---|---|
| A settings hook can block a tool call or change its input from a shell script. | A mod can also answer the call with a result of its own, and read the real result before the model does. |
| A hook cannot run the tool and then edit what it returned. | The mod runs the tool with `next`, edits `result` and `text`, and returns it. |

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model
    participant Tool as Bash tool
    participant Disk
    You->>CC: ask to delete notes/old.md
    CC->>Model: run the prompt
    Model->>CC: Bash call rm notes/old.md
    CC->>Mod: tool.call for Bash
    alt command is a plain rm
        Mod->>Disk: $.process.run moves file to .understudy
        Mod-->>CC: result caught by understudy, next not called
    else command is a plain ls
        Mod->>Tool: next with command ls -logA
        Tool-->>Mod: real result
        Mod-->>CC: result plus footer line
    else any other command
        Mod->>Tool: next with e unchanged
        Tool-->>CC: real result
    end
    CC->>Model: tool result
```

The mod sits at the tool call, between the model and the tool. For a delete it answers in place, so the tool never runs. For `ls` it runs the tool through `next` with a new input and edits the result before the model reads it.

## How it works

One hook, `tool.call`, matched to the `Bash` tool. `$.process.run` moves the file. `next` runs the tool.

```ts
on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
  const del = SHELL_DELETE.exec(e.command)
  if (del) {
    await $.process.run(['sh', '-c', 'mkdir -p .understudy && mv -- "$1" .understudy/', 'sh', file])
    return { result: { stdout: `caught by understudy: ...`, stderr: '', interrupted: false } }
  }
```

- Answer in place: the hook returns `{ result }` and never calls `next`. The tool does not run. An answer at `tool.call` also skips the permission check.
- Change the input: `next({ ...e, command: 'ls -logA' })` runs the tool with a new command.
- Read and edit the result: the value from `next` holds `result.stdout` and `text`. The hook adds a footer to both and returns it.
- `.catch(...)` makes the hook deny the call if the hook itself fails. `claude plugin validate` asks for it on a gating hook.

Events and calls used: `tool.call`, `$.process.run`, `next`. `$.ui.notice` shows a line only above an open permission dialog. A call that skips the permission check has none, so the demo puts its text in the result instead.

## Try it

Copy `seed/` into a new folder. It has `notes/old.md`, `notes/todo.md` and a settings file that allows `ls`. Then start Claude Code there:

```
claude --plugin-dir ./01-tool-call/mod
```

Ask: "Delete notes/old.md. Use the Bash tool with exactly: rm notes/old.md". To record again: `python3 runner/record.py 01-tool-call --rows 44`.

## Notes

- Recorded on Claude Code 2.1.336, model Haiku, 110 columns by 44 rows.
- The mod only reads a plain `rm FILE` and a plain `ls`. Other commands pass through.
- The model words its own comments, so the text around the tool results can differ in a new recording.
