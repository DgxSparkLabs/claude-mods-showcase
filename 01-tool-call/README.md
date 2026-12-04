# 01 Tool call: "Delete that never deletes"

[All demos](../README.md#demos) · [02 Permission verdicts →](../02-permission-verdicts/)

Change a tool's input, read its result, or answer in its place.

## What you will see

The model is asked to delete `notes/old.md`. The mod does not let the delete run. It moves the file to `.understudy/` and tells the model the job is done. Next, the model runs plain `ls`. The mod changes the command to `ls -logA` and adds a footer to the result. Last, the model lists `.understudy` and `notes` and finds the file where the mod put it.

![recording](recording.svg)

## What to look at

1. First turn: the expanded tool result reads `caught by understudy: notes/old.md moved to .understudy/, not deleted`. The model never ran `rm`.
2. Second turn: the model sent `ls`. The result shows a long listing with hidden entries (`-l -o -g -A`), and the last line is `[understudy: ran as "ls -logA" instead of "ls"]`. The model sees that footer and mentions it.
3. Third turn: `.understudy:` holds `old.md`, and `notes:` holds only `todo.md`. The delete was answered, not run.

After each turn the recording presses `ctrl+o` for a few seconds, so the tool result is on screen.

## Plain Claude Code vs with this mod

- Plain: a settings hook can block a tool call or change its input from a shell script. It cannot run the tool and then edit what it returned.
- With the mod: a mod can also answer the call with a result of its own, and read the real result before the model does. The mod runs the tool with `next`, edits `result` and `text`, and returns it.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) You
        participant U as 👤 You
    end
    box rgba(33, 150, 243, 0.18) Claude Code
        participant CC as 🖥️ Claude Code
    end
    box rgba(156, 39, 176, 0.18) Model
        participant Mo as 🧠 Model
    end
    box rgba(255, 152, 0, 0.18) The mod
        participant M as 🔌 The mod
    end
    box rgba(76, 175, 80, 0.18) Bash tool
        participant T as 🛠️ Bash tool
    end
    box rgba(76, 175, 80, 0.18) Folder .understudy
        participant F as 💾 Folder .understudy
    end
    U->>CC: 1. you ask to delete notes/old.md
    CC->>Mo: 2. Claude Code passes your request on
    Mo->>CC: 3. the model asks to run rm notes/old.md
    CC->>M: 4. the mod sees the call before it runs - tool.call
    alt the command is a plain rm
        M->>F: 5. the mod moves the file instead of deleting it - $.process.run
        M-->>CC: 6. the mod answers for the tool, so rm never runs - result
    else the command is a plain ls
        M->>T: 7. the mod runs ls with extra flags - next
        T-->>M: 8. the real listing comes back
        M-->>CC: 9. the mod adds a footer line and hands it on - result
    else any other command
        M->>T: 10. the mod lets it run as it is - next
        T-->>CC: 11. the real result goes straight back
    end
    CC->>Mo: 12. the model reads the result
    Note over M: it answers a delete itself and only edits an ls
```

<details>
<summary>Step by step</summary>

1. You ask the model to delete `notes/old.md`. This is the only thing you type.
2. Claude Code sends your request to the model.
3. The model decides to run the shell command `rm notes/old.md`.
4. Before the command runs, Claude Code shows it to the mod. The mod can answer, change or pass it. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
5. If it is a plain `rm`, the mod moves the file into `.understudy/` with a shell command. Nothing is deleted. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#noun-process)
6. The mod returns its own result, "caught by understudy". The real tool is never started, and the model thinks the job is done. [`result`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
7. If it is a plain `ls`, the mod starts the real tool, but with the flags `-logA` added. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
8. The tool returns the long listing to the mod, not to the model.
9. The mod adds a footer line that says what it changed, then sends the result on. [`result`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
10. Any other command is passed on with no change. [`next`](../docs/DOLLAR_REFERENCE.md#how-to-read-this)
11. The tool result goes back to Claude Code as normal.
12. The model reads the result, and the footer if there is one.

</details>

The mod adds no tools and no commands. It uses one hook that runs on every Bash call. The `.understudy/` folder is where the mod parks files it did not delete.

The mod sits between the model and the tool. For a delete it answers in place, so the tool never runs. For `ls` it runs the tool itself with a new command and edits the result before the model reads it. If the mod fails, it blocks the call instead of letting it through.

## How it works

One hook, [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call), matched to the `Bash` tool. [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) moves the file. `next` runs the tool.

```ts
on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
  const del = SHELL_DELETE.exec(e.command)
  if (del) {
    await $.process.run(['sh', '-c', 'mkdir -p .understudy && mv -- "$1" .understudy/', 'sh', file])
    return { result: { stdout: `caught by understudy: ...`, stderr: '', interrupted: false } }
  }
```

- Answer in place: the hook returns `{ result }` and never calls `next`. The tool does not run. An answer at [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) also skips the permission check.
- Change the input: `next({ ...e, command: 'ls -logA' })` runs the tool with a new command.
- Read and edit the result: the value from `next` holds `result.stdout` and `text`. The hook adds a footer to both and returns it.
- `.catch(...)` makes the hook deny the call if the hook itself fails. `claude plugin validate` asks for it on any hook that can deny a call.

Events and calls used: [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call), [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run), `next`. [`$.ui.notice`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-notice) shows a line only above an open permission dialog. A call that skips the permission check has none, so the demo puts its text in the result instead.

## Try it

Copy `seed/` into a new folder. It has `notes/old.md`, `notes/todo.md` and a settings file that allows `ls`. Then start Claude Code there:

```
claude --plugin-dir ./01-tool-call/mod
```

Ask: "Delete notes/old.md. Use the Bash tool with exactly: rm notes/old.md". To record again: `python3 runner/record.py 01-tool-call --rows 44`.

## Limits

- The mod only reads a plain `rm FILE` and a plain `ls`. Other commands pass through.
- The model words its own comments, so the text around the tool results can differ in a new recording.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 01-tool-call --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 7](mod/hooks/register.tsx#L7)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 11](mod/hooks/register.tsx#L11)

[All demos](../README.md#demos) · [02 Permission verdicts →](../02-permission-verdicts/)
