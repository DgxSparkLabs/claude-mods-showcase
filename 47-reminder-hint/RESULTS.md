# 47 Reminder hint: results

## In short

> [!IMPORTANT]
> **The `prompt.attachment` hook works on the real window: one line added to Claude Code's own "environment" note was followed in 2 of 2 live recordings and in 3 of 3 headless runs, one `report_progress` call after each file in all 5.** The task never mentioned the tool. Without the hint: 0 calls in 3 of 3 headless runs and in the plain live recording. A note is added at the start of a turn and then 2 notes before each later model request. **During one long answer with no tool call there is only one model request, so 12 notes arrive before it and none during it** (3 of 3 runs).

Claude Code 2.1.339, model Haiku, 2026-12-08.

## What is a "note"?

Claude Code adds small messages of its own to what the agent reads, next to your prompt. They are stored in the conversation as rows of type `attachment` and the agent reads them inside `<system-reminder>` tags. The hook [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) fires once for each such note, before the row is stored. `e.type` names the note and `e.text` is what the agent reads. A mod may return the note with longer text.

## Does the agent act on the hint? (live window and headless)

| Run | How | Hint added to | `report_progress` calls | Proof |
|---|---|---|---|---|
| Live window, with the mod | interactive `claude`, recorded twice | the `environment` note | 3 (one after each file), 3 in the second recording | [recording.svg](recording.svg) at about 11 s (right pane shows the hint at the same time): `reminderhint - report_progress (MCP)(text: "Wrote work/a.txt (alpha); next: work/b.txt")` |
| Live window, plain | same task, no mod | nothing | 0 | [recording-plain.svg](recording-plain.svg): three `Write` calls and the answer |
| Headless, hint on the `environment` note | `claude -p`, 3 runs | the `environment` note | 3, 3, 3 (at model requests 2, 4, 6: one after each Write) | [measure-runs.md](measure-runs.md), "hint run 1 to 3" |
| Headless, same mod, hint off | `claude -p`, 3 runs | nothing (the mod only logs) | 0, 0, 0 | [measure-runs.md](measure-runs.md), "no-hint run 1 to 3" |
| Headless, all notes (46) | `claude -p`, 3 runs | every note (mode AT of 46) | 3, 3, 3 | [46 ways-runs.md](../46-helper-input-ways/ways-runs.md), `main_AT_1` to `main_AT_3` |

In an earlier live recording (not kept) the agent wrote the three files first and then made three `report_progress` calls, so the hint was followed but "after each file" was not kept. In the kept recordings ([recording.svg](recording.svg), [recording-transcript.svg](recording-transcript.svg)) the calls are interleaved. A model's choice differs between runs.

### Proof that the note reached the agent (verbatim)

The mod's log, from [recording-log.svg](recording-log.svg) at 7 s:

```
FIRE prompt.attachment type=environment request=0 appended: "After each file you write, call report_progress with one line on where you are."
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
STEP 0 (one model request)
AGENT CALLED report_progress (at STEP 1): "Wrote work/a.txt (alpha)"
```

The stored row in Claude Code's own transcript (same recording):

```
transcript row: type=attachment   attachment type=environment   textRewritten="prompt.attachment"
  | After each file you write, call report_progress with one line on where you are.
  | </system-reminder>
```

Claude Code itself marks the row `textRewritten: { by: "prompt.attachment" }`.

### Code the mod ran (`47-reminder-hint/mod/hooks/register.tsx`)

`on('prompt.attachment', ...)`: if `e.type === 'environment'`, `return next({ ...e, text: String(e.text) + '\n' + HINT })`; otherwise `return next(e)` and log the note. The tool: `$.tool.register({ name: 'report_progress', description: 'Records a one-line progress report in a log file.', ... })`, which says what the tool does and never when to use it.

## Question: does Claude Code add a note during a long stretch with no tool calls?

> [!IMPORTANT]
> **No. Notes arrive only between model requests, never inside one. A turn with no tool call is one model request, so all of its notes (12) arrive before it.** Measured: 3 of 3 runs of a long answer with no tool allowed: 1 model request, 12 notes before it, 0 after. A turn with tool calls adds 2 notes before every later request (3 of 3 runs, 8, 8, 8 requests).

Method: the mod only logs (`REMINDER_HINT=0`). Each `turn.step` is one model request. The hook counts the `prompt.attachment` fires between one step and the next. Command: `TASK=long|tools sh 47-reminder-hint/run-measure.sh`.

| Task | Run | Model requests | Notes before request 0 | Notes before each later request |
|---|---|---|---|---|
| long answer (40 lines), no tool | 1 | 1 | 12 | none: no later request |
| long answer, no tool | 2 | 1 | 12 | none |
| long answer, no tool | 3 | 1 | 12 | none |
| three-file task, tool call per step | 1 | 8 | 12 | 2, 2, 2, 2, 2, 2, 2 |
| three-file task | 2 | 8 | 12 | 2, 2, 2, 2, 2, 2, 2 |
| three-file task | 3 | 8 | 12 | 2, 2, 2, 2, 2, 2, 2 |

- The 12 at the start: `model`, `deferred_tools_delta`, `output_style_instructions`, `mcp_instructions_delta`, `agent_listing_delta`, `skill_listing`, `total_tokens_reminder`, `output_style`, `environment`, `session_context`, `date`, `remote_session_change`.
- The 2 before every later request: `total_tokens_reminder` and `output_style`.
- So the `environment` note, which carries the hint in this demo, is added once per turn, before request 0. A hint on it can only reach the agent at the start of a turn.
- "Several model requests in one turn with no tool call" cannot be built: a model request that makes no tool call ends the turn. The closest case is the long answer above (one request). We did not test thinking mode or a stop hook that forces a second request.
- All lines: [measure-runs.md](measure-runs.md).

## Limits and what we did not test

- One task, one model (Haiku), few runs: 2 live recordings and 3 headless runs with the hint, 3 without.
- The transcript view (`ctrl+o`) does not show the note: see the README. The proof of the note is the mod's log and the stored transcript row.
- The hint is harmless and fits the task. We did not test a hint that conflicts with the person's request.
