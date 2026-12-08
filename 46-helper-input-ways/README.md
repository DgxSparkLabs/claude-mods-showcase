# 46 Helper input ways: "Where does the mod reach, and where not?"

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos) · [47 Reminder hint →](../47-reminder-hint/)

A mod has many ways to change what an agent sees. This demo shows one that reaches a helper agent (sub-agent) and one that reaches only the main agent.

## What you will see

The main recording is the real, interactive Claude Code window, run twice in one terminal. The same prompt is typed both times: hand one job to a helper agent that writes `a.txt` (alpha), `b.txt` (beta) and `c.txt` (gamma) and reads each back. Only the mod changes. The recording opens the helper's own row (`Down`, `Down`, `Enter` on the agent list), so you see the helper's own tool calls and its report.

![recording](recording.svg)

- **RUN 1: plain Claude Code, no mod.** The helper's view shows three `Write` calls, `Read 3 files`, and a report: `work/a.txt: alpha`, `work/b.txt: beta`, `work/c.txt: gamma`. The main agent then tells you the same.
- **RUN 2: with the mod.** The same calls, but the helper's report says the read-backs did not match: `work/a.txt (wrote alpha): MARKER-RESULT-11 the file says: delta`, the same for b and c. The mod replaced each `Read` result. The main agent then tells you what the helper reported.

Each run, and the log of which loop each hook fired for, are also on their own below.

| Run 1, plain Claude Code: the helper reads back alpha, beta, gamma | Run 2, with the mod: the `Read` result is replaced, the helper reports `delta` |
|---|---|
| <a href="recording-plain.svg"><img src="recording-plain.svg" width="400" alt="Run 1, plain Claude Code"></a> | <a href="recording-read-replaced.svg"><img src="recording-read-replaced.svg" width="400" alt="Run 2, Read result replaced in the helper"></a> |
| **The mod's log:** a `Read` hook fired for the helper, the `prompt.submit` hook only for main | |
| <a href="recording-hook-log.svg"><img src="recording-hook-log.svg" width="400" alt="The mod log after run 2"></a> | |

## What to look at

- RUN 1, the helper's report: the real contents, `alpha`, `beta`, `gamma`. This is what you get without the mod.
- RUN 2, the same place: `MARKER-RESULT-11 the file says: delta` three times. The mod's replacement of the `Read` result reached the helper, and the main agent heard about it. (The `Read` result itself is folded to `Read 3 files` in the helper's view; the helper's words show what it got.)
- In the log recording, after the run, the line typed with `!` greps the mod's log: `FIRE tool.call Read loop=helper:<id>` three times, each tagged with the helper's id, and `FIRE prompt.submit loop=main` twice (your prompt, and a second one right after the helper finished; we did not check its source), with no line for a helper. A mod can not rewrite a helper's start prompt through [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) (RESULTS.md row 21: 0 helper lines in 3 runs).

## Plain Claude Code vs with this mod

| | RUN 1: plain Claude Code | RUN 2: with the mod |
|---|---|---|
| What the helper reads back | alpha, beta, gamma | `MARKER-RESULT-11 the file says: delta`, three times |
| What the main agent tells you | the files hold alpha, beta, gamma | what the helper reported (the read-backs did not match) |
| `Read` hook in the helper's loop | not installed | fired 3 times, tagged `helper:<id>` |
| [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) hook | not installed | fired twice, both `main`; never for the helper |

- Plain: the helper reads real files and reports real contents. A mod can not see which agent takes a step.
- With the mod: the hook on `Read` can change what the helper gets back, and a log line says which loop it was. A hook on [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) sees only what you type.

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
    box rgba(156, 39, 176, 0.18) 🤖 Helper agent
      participant Helper as 🤖 Helper agent
    end
    You->>CC: 1. you type the task
    CC->>Mod: 2. your prompt reaches the mod - prompt.submit, loop=main
    CC->>Helper: 3. the main agent starts a helper
    Helper->>CC: 4. Read work/a.txt
    CC->>Mod: 5. the Read is about to run - tool.call, loop=helper
    Mod-->>CC: 6. the mod returns a changed result
    CC->>Helper: 7. the helper reads the changed text
    You->>CC: 8. you open the helper's row and read its report
```

<details>
<summary>Step by step</summary>

1. You type the task. It asks for a Write and a Read for each file.
2. Claude Code asks the mod about your prompt. The mod only logs `loop=main`. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit)
3. The main agent starts one helper. The helper does not trigger [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit).
4. The helper reads a file.
5. Claude Code asks the mod about the read. The event carries `e.agentId`, so the mod can tell helper from main. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call)
6. The mod calls `next(e)` to get the real result, then returns it with `file.content` replaced.
7. The helper's next step shows the changed text.
8. You open the helper's row in the agent list and read what it reported.

</details>

The mod sits on two hooks and tells them apart with `e.agentId`. A hook on your prompt is the one place a helper never reaches. The next demo before this one, [45](../45-subagent-hint/), shows the way that does reach a helper's task: rewriting the `Agent` call.

## How it works

- `mod/hooks/register.tsx` line 4: `loop(e)` is `main` when `e.agentId` is undefined, else `helper:<id>`.
- Event [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) (line 27): logs and passes on.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) with matcher `{ tool: 'Read' }` (lines 52 to 57): in mode R it replaces `result.file.content` for helper loops.

Key lines (lines 52 to 57):

```tsx
on('tool.call', { tool: 'Read' }, async ($, e: any, next) => {
  const r: any = await next(e)
  if ((await isTarget($, e)) && (await getMode($)) === 'R') {
    return { ...r, result: { ...r.result, file: { ...r.result.file, content: 'MARKER-RESULT-11 the file says: delta', numLines: 1, totalLines: 1 } } }
  }
```

The module has more rows (10, 13, 15, 18, 19, 21, 24, 25, 27, 30). Each one has a verdict for main and helper in [RESULTS.md](RESULTS.md).

## Try it

```
claude --plugin-dir ./46-helper-input-ways/mod
```

For the recorded mode, start it with `WAYS_MODE=R`. Ask the main agent to hand the three-file task to one helper, using the Write and Read tools. While it runs, press `Down` twice and `Enter` to open the helper's row. The mod's log is the file named by `WAYS_LOG`. Headless: `WAYS_MODE=R sh 46-helper-input-ways/run.sh`. Use `WAYS_TARGET=main` to aim the same row at the main agent.

## Limits

- What the recordings show: two runs in the real interactive window, Haiku, one each with and without the mod. One row that reaches a helper (replace a Read result) and one that fires only for main ([`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit), shown in the log recording). They do not show the other rows.
- The recordings do not show main and helper under the same row. Side-by-side results for rows 10, 11, 13, 15, 18, 19, 21, 24, 30 are in [RESULTS.md](RESULTS.md) (one run per row and target; the first row 30 failure was a test-script bug, see RESULTS.md Diagnosis 1).
- The log recording runs `!grep ...` in the session. Claude Code then sends the command and its output to the model, which comments on it; ignore that comment.
- The helper's `Read` calls are folded to `Read 3 files` in its view. What the helper got back is in its own report.
- Rows 25 and 27 could not be observed in a short run.
- The recording needs permission checks off (`--permission-mode bypassPermissions`).
- Results page: [giving-information-to-agents.md](../docs/tested-behavior/giving-information-to-agents.md).

## Recorded on

Claude Code 2.1.339, model Haiku, terminal 110x44. To record again (one at a time):

```
python3 runner/record.py 46-helper-input-ways --cols 110 --rows 44 --cmd "bash session.sh both" --max-gap 60 --hold 10
python3 runner/record.py 46-helper-input-ways --cols 110 --rows 44 --cmd "bash session.sh plain" --max-gap 60 --hold 9 --script script-plain.json --out recording-plain.svg
python3 runner/record.py 46-helper-input-ways --cols 110 --rows 44 --cmd "bash session.sh mod" --max-gap 60 --hold 9 --script script-mod.json --out recording-read-replaced.svg
python3 runner/record.py 46-helper-input-ways --cols 110 --rows 44 --cmd "bash session.sh mod" --max-gap 60 --hold 9 --script script-log.json --out recording-hook-log.svg
```

`seed/session.sh` starts Claude Code in a folder it already trusts, and sets `WAYS_MODE=R` for RUN 2. Haiku runs the helper in the background by itself; the recording opens the helper's row at once.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`prompt.context`](../docs/DOLLAR_REFERENCE.md#ref-prompt-context) · [`mod/hooks/register.tsx` line 29](mod/hooks/register.tsx#L29)
- [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) · [`mod/hooks/register.tsx` line 39](mod/hooks/register.tsx#L39)
- [`tool.describe`](../docs/DOLLAR_REFERENCE.md#ref-tool-describe) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`tool.offer`](../docs/DOLLAR_REFERENCE.md#ref-tool-offer) · [`mod/hooks/register.tsx` line 63](mod/hooks/register.tsx#L63)
- [`skill.prompt`](../docs/DOLLAR_REFERENCE.md#ref-skill-prompt) · [`mod/hooks/register.tsx` line 31](mod/hooks/register.tsx#L31)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 22](mod/hooks/register.tsx#L22)
- [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`session.compact`](../docs/DOLLAR_REFERENCE.md#ref-session-compact) · [`mod/hooks/register.tsx` line 69](mod/hooks/register.tsx#L69)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 6](mod/hooks/register.tsx#L6)
- [`$.env.set`](../docs/DOLLAR_REFERENCE.md#ref-dollar-env-set) · [`mod/hooks/register.tsx` line 23](mod/hooks/register.tsx#L23)

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos) · [47 Reminder hint →](../47-reminder-hint/)
