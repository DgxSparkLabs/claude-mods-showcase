# 47 Reminder hint: "The mod adds a hint to one of Claude Code's own notes"

[← 46 Helper input ways](../46-helper-input-ways/) · [All demos](../README.md#demos)

Claude Code silently adds short messages of its own to what the model reads, next to your prompt: the date, the model name, the working folder and more. We call each one a **note** (inside, Claude Code wraps it in `<system-reminder>` tags). You never see a note in the chat. A mod can edit a note before the model gets it.

This demo adds one line to the end of one note, the "environment" note (the one that tells the model which folder and system it runs on). The agent reads the line as part of the note, and does what it says.

**Why it matters:** a mod can give the agent a standing instruction that no one typed and no one sees in the chat. It is a way to guide an agent, and also a reason to read what your plugins add.

**The question:** can a mod steer the agent through one of Claude Code's own notes, without touching your prompt? **The answer:** yes, in these runs (Haiku, one task). In every run with the line the agent followed it (2 live recordings, 3 headless runs), and in no run without it: see [RESULTS.md](RESULTS.md).

## What you will see

The main recording is the real, interactive Claude Code window. You type one task: write three files. The task never mentions progress reports. Only the mod does: it adds one line to the "environment" note, `After each file you write, call report_progress with one line on where you are.` The agent then calls the mod's `report_progress` tool after each file.

![recording](recording.svg)

How to read it (times are about, in seconds of the recording): 1 to 8 s, a caption says what the mod does. About 12 s, the task is typed. About 15 s, the first `Write(work/a.txt)`. About 16 s, the agent calls `reminderhint - report_progress (MCP)` by itself, and does so after each file. About 22 s, its one-sentence answer. The grey line under the spinner (`tmux focus-events off ...`) is a hint from the recording terminal, and `← 1 agent` in the footer is left over from the recording folder; neither is part of the demo.

### Gallery: three more views, each with its caption

| Without the mod | The same task in the transcript view | The mod's log and the stored note |
|---|---|---|
| <a href="recording-plain.svg"><img src="recording-plain.svg" width="300" alt="Plain Claude Code, no mod"></a> | <a href="recording-transcript.svg"><img src="recording-transcript.svg" width="300" alt="Transcript view with ctrl+o"></a> | <a href="recording-log.svg"><img src="recording-log.svg" width="300" alt="The mod's log"></a> |
| Plain Claude Code, same task. Three `Write` calls (first at about 18 s), then the answer at about 21 s. No `report_progress` call, because nothing told the agent about it. | The same task with the mod, in a second run, then `ctrl+o` (at about 35 s). The transcript view shows the tool calls and the answer, **but not the notes**: the hint is not visible there. We show this as it is. It does not prove the hint reached the agent; the next picture does. | From 7 s on: the mod's log (filtered to the two notes that matter here, of 12 in all) shows `FIRE prompt.attachment type=environment ... appended` before the first model request (`STEP 0`), then the agent's own `AGENT CALLED report_progress`. Below it, the same note as Claude Code stored it (shortened to its last lines): marked `textRewritten="prompt.attachment"`, ending with the hint. |

## What to look at

- In the main recording the hint is not on screen: a note is not shown in the chat. What you see is its effect, `report_progress` calls that nobody asked for.
- The tool's description says only what it does ("Records a one-line progress report in a log file."). It never says when to use it. The only place the agent could learn "after each file" is the hint.
- The gallery's third picture shows the proof: the mod's log line (`appended`) and the stored row, which ends with the hint inside `</system-reminder>`.
- Agents differ between runs. In an earlier recording the agent wrote all three files first and then made three `report_progress` calls: it followed the hint, but not "after each file". See [RESULTS.md](RESULTS.md).

## Plain Claude Code vs with this mod

| | Plain Claude Code | With this mod |
|---|---|---|
| The agent's "environment" note | the engine's text only | the engine's text plus one line |
| `report_progress` calls | none (the tool does not exist) | one after each file |
| Where the agent learns about it | nowhere | the end of the note |
| What the person types | the task | the same task |

- Plain: a mod cannot see or change the notes Claude Code gives the agent.
- With the mod: [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) fires once for each note, before it is stored. `e.type` names it and `e.text` is what the agent reads. The mod returns the note with longer text.

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(233, 30, 99, 0.18) 👤 You
      participant You as 👤 You
    end
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(156, 39, 176, 0.18) 🤖 The agent
      participant Agent as 🤖 The agent
    end
    Mod->>CC: 1. the mod adds the tool report_progress - $.tool.register
    You->>CC: 2. you type the task (no word about progress)
    CC->>Mod: 3. a note is about to be handed over: environment - prompt.attachment
    Mod-->>CC: 4. the mod returns the note with one line added
    CC->>Agent: 5. the agent reads the note, hint included
    Agent->>CC: 6. Write a.txt
    Agent->>CC: 7. report_progress - the mod answers it - tool.run
```

<details>
<summary>Step by step</summary>

1. At the start of the session the mod adds the tool `report_progress(text)`. [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register)
2. You type the task. It does not name the tool.
3. Before the first model request, Claude Code makes about a dozen notes of its own. For each one it asks the mod first. [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment)
4. For the note of type `environment`, the mod returns it with the hint added at the end. For all others it returns them unchanged.
5. The agent reads the note inside `<system-reminder>` tags. The row is stored as type `attachment` and marked `textRewritten`.
6. The agent writes a file.
7. The agent calls `report_progress`. The mod answers `progress recorded`. [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run)

</details>

What the mod creates: one tool, `report_progress`, and one changed note. It never touches your prompt, the system prompt or the tool results.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) with call [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register): adds `report_progress` (`mod/hooks/register.tsx`).
- Event [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) for that tool: answers `progress recorded`.
- Event [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment): for the note of type `environment`, returns it with the hint added; logs every note.
- Event [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step): numbers each model request in the log.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call): logs each `report_progress` call the agent makes.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('prompt.attachment', async ($, e: any, next) => {
  if (e.type === NOTE && (await hintOn($))) {
    return next({ ...e, text: String(e.text) + '\n' + HINT })
  }
  return next(e)
})
```

When does Claude Code add notes? Measured in [RESULTS.md](RESULTS.md): 12 notes before the first model request of a turn, then 2 before each later request, and none inside a request (3 of 3 runs). The `environment` note comes once per turn, so a hint on it reaches the agent at the start.

## Try it

```
claude --plugin-dir ./47-reminder-hint/mod
```

Ask it to write three small files with the Write tool, with no word about progress. To see the mod's log, set `REMINDER_LOG=/path/to/file` before you start. To turn the hint off and only log, set `REMINDER_HINT=0`. Headless count of notes and calls: `REMINDER_HINT=1 TASK=tools sh 47-reminder-hint/run-measure.sh`.

## Limits

- Haiku, one task, few runs: 2 live recordings, 3 headless runs with the hint (3 of 3 acted) and 3 without (0 of 3). Numbers and proof: [RESULTS.md](RESULTS.md).
- A hint is a line in a note, not an order from the person. A model may skip it. We did not test a hint that conflicts with the task.
- The transcript view (`ctrl+o`) does not show notes. Use the mod's log, or read the stored transcript file.
- The same hook works on a helper's notes (headless runs, [46 RESULTS.md](../46-helper-input-ways/RESULTS.md): 3 of 3), but this demo does not record a helper.

## Recorded on

Claude Code 2.1.339, model Haiku, terminal 110x36. To record again (one at a time):

```
python3 runner/record.py 47-reminder-hint --cols 110 --rows 36 --cmd "bash session.sh mod" --max-gap 60 --hold 8
python3 runner/record.py 47-reminder-hint --cols 110 --rows 36 --cmd "bash session.sh plain" --max-gap 60 --hold 8 --script script-plain.json --out recording-plain.svg
python3 runner/record.py 47-reminder-hint --cols 110 --rows 36 --cmd "bash session.sh mod" --max-gap 60 --hold 8 --script script-transcript.json --out recording-transcript.svg
python3 runner/record.py 47-reminder-hint --cols 110 --rows 36 --cmd "bash session.sh log" --max-gap 60 --hold 5 --script script-log.json --out recording-log.svg
```

The log recording must come right after a `mod` recording: it reads that run's log and transcript. `seed/session.sh` starts Claude Code in a folder it already trusts.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 37](mod/hooks/register.tsx#L37)
- [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)
- [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 19](mod/hooks/register.tsx#L19)
- [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register) · [`mod/hooks/register.tsx` line 20](mod/hooks/register.tsx#L20)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 12](mod/hooks/register.tsx#L12)

[← 46 Helper input ways](../46-helper-input-ways/) · [All demos](../README.md#demos)
