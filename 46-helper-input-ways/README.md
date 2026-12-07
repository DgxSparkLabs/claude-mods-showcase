# 46 Helper input ways: "Where does the mod reach, and where not?"

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos)

A mod has many ways to change what an agent sees. This demo shows one that reaches a helper agent (sub-agent) and one that reaches only the main agent.

## What you will see

You ask the main agent to hand a task to one helper. The helper writes `a.txt`, `b.txt` and `c.txt` and reads each back. The mod replaces every Read result of the helper with `MARKER-RESULT-11 the file says: delta`. The helper reports that all three files say that text, not alpha, beta and gamma. Then you ask the model to print the mod's log. It has three `FIRE tool.call Read loop=helper:<id>` lines and three `FIRE prompt.submit loop=main` lines. A hook on your prompt fired for you (main), and never for the helper.

![recording](recording.svg)

## What to look at

- The helper's report: "MARKER-RESULT-11 the file says: delta" instead of alpha, beta, gamma. The mod's replacement reached the helper.
- `FIRE tool.call Read loop=helper:<id> replacing the result`: three times, all tagged with the helper's id.
- `FIRE prompt.submit loop=main`: only `main`. No line carries a helper id. A mod can not rewrite a helper's start prompt through `prompt.submit` (RESULTS.md row 21: 0 helper lines in 3 runs).

## Plain Claude Code vs with this mod

- Plain: the helper reads real files and reports real contents.
- With the mod: the hook on `Read` can change what the helper gets back, and a log line says which loop it was. A hook on `prompt.submit` sees only what you type.

## Behind the scenes

How to read this: time runs top to bottom. Arrows are messages; the step numbers match the list below.

```mermaid
sequenceDiagram
    participant You as You
    participant CC as Claude Code
    participant Mod as The mod
    participant Helper as Helper agent
    You->>CC: 1. you type the task
    CC->>Mod: 2. prompt.submit - loop=main
    CC->>Helper: 3. the main agent starts a helper
    Helper->>CC: 4. Read work/a.txt
    CC->>Mod: 5. tool.call on Read - loop=helper
    Mod-->>CC: 6. the mod returns a changed result
    CC->>Helper: 7. the helper reads the changed text
    You->>CC: 8. you ask for the log
```

<details>
<summary>Step by step</summary>

1. You type the task. It asks for a Write and a Read for each file.
2. Claude Code asks the mod about your prompt. The mod only logs `loop=main`. [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit)
3. The main agent starts one helper. The helper does not trigger `prompt.submit`.
4. The helper reads a file.
5. Claude Code asks the mod about the read. The event carries `e.agentId`, so the mod can tell helper from main. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call)
6. The mod calls `next(e)` to get the real result, then returns it with `file.content` replaced.
7. The helper's next step shows the changed text.
8. You ask the model to print the mod's log file.

</details>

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

- What the recording shows: one run, Haiku. One row that reaches a helper (replace a Read result) and one that fires only for main (`prompt.submit`). It does not show the other rows.
- The recording does not show main and helper under the same row. Side-by-side results for rows 10, 11, 13, 15, 18, 19, 21, 24, 30 are in [RESULTS.md](RESULTS.md) (one run per row and target; row 30 disagreed between runs).
- `prompt.submit` shows 3 lines for main in the recording: your two prompts and the helper's completion note re-entering the main loop. We did not check that third source in this run.
- Rows 25 and 27 could not be observed in a short run.
- The recording needs permission checks off (`--permission-mode bypassPermissions`).
- Results page: [giving-information-to-agents.md](../docs/tested-behavior/giving-information-to-agents.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 46-helper-input-ways --model haiku --rows 44 --env WAYS_MODE=R --claude-args "--permission-mode bypassPermissions"`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-prompt-submit) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`tool.offer`](../docs/DOLLAR_REFERENCE.md#ref-tool-offer) · [`mod/hooks/register.tsx` line 63](mod/hooks/register.tsx#L63)
- [`session.append`](../docs/DOLLAR_REFERENCE.md#ref-session-append) · [`mod/hooks/register.tsx` line 44](mod/hooks/register.tsx#L44)
- [`tool.describe`](../docs/DOLLAR_REFERENCE.md#ref-tool-describe) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)

[← 45 Subagent hint](../45-subagent-hint/) · [All demos](../README.md#demos)
