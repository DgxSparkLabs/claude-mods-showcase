# 46 Helper input ways: "Where does the mod reach, and where not?"

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos)

A mod has many ways to change what an agent sees. This demo shows one that reaches a helper agent (sub-agent) and one that reaches only the main agent.

## What you will see

You ask the main agent to hand a task to one helper. The helper writes `a.txt`, `b.txt` and `c.txt` and reads each back. The mod replaces every Read result of the helper with `MARKER-RESULT-11 the file says: delta`. The helper reports that all three files say that text, not alpha, beta and gamma. Then you ask the model to print the mod's log. It has three `FIRE tool.call Read loop=helper:<id>` lines and three `FIRE prompt.submit loop=main` lines. A hook on your prompt fired for you (main), and never for the helper.

![recording](recording.svg)

## What to look at

- The helper's report: "MARKER-RESULT-11 the file says: delta" instead of alpha, beta, gamma. The mod's replacement reached the helper.
- `FIRE tool.call Read loop=helper:<id> replacing the result`: three times, all tagged with the helper's id.
- `FIRE prompt.submit loop=main`: only `main`. No line carries a helper id. A mod can not rewrite a helper's start prompt through [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) (RESULTS.md row 21: 0 helper lines in 3 runs).

## Plain Claude Code vs with this mod

- Plain: the helper reads real files and reports real contents.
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
    You->>CC: 8. you ask for the log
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
8. You ask the model to print the mod's log file.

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

For the recorded run start it with `WAYS_MODE=R`. Ask the main agent to hand the three-file task to one helper, using the Write and Read tools. Then print `/tmp/ways.log`. Headless: `WAYS_MODE=R sh 46-helper-input-ways/run.sh`. Use `WAYS_TARGET=main` to aim the same row at the main agent.

## Limits

- What the recording shows: one run, Haiku. One row that reaches a helper (replace a Read result) and one that fires only for main ([`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit)). It does not show the other rows.
- The recording does not show main and helper under the same row. Side-by-side results for rows 10, 11, 13, 15, 18, 19, 21, 24, 30 are in [RESULTS.md](RESULTS.md) (one run per row and target; the first row 30 failure was a test-script bug, see RESULTS.md Diagnosis 1).
- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) shows 3 lines for main in the recording: your two prompts and the helper's completion note re-entering the main loop. We did not check that third source in this run.
- Rows 25 and 27 could not be observed in a short run.
- The recording needs permission checks off (`--permission-mode bypassPermissions`).
- Results page: [giving-information-to-agents.md](../docs/tested-behavior/giving-information-to-agents.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 46-helper-input-ways --model haiku --rows 44 --env WAYS_MODE=R --claude-args "--permission-mode bypassPermissions"`.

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

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos)
