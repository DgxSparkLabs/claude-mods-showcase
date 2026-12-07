# 45 Subagent hint: "The mod gives the helper an order"

[← 44 Settings reach](../44-settings-reach/) · [All demos](../README.md#demos) · [46 Helper input ways →](../46-helper-input-ways/)

A mod reaches a helper agent (sub-agent): it sees each step of the helper and can change what the helper is asked to do.

## What you will see

You ask the main agent to hand a three-file task to one helper. Your prompt never mentions progress reports. The mod adds one sentence to the helper's task: "After each file you write, call report_progress with one line on where you are." The helper writes `a.txt`, `b.txt` and `c.txt` and calls the mod's `report_progress` tool after each file. Then you ask the model to print the mod's log. The log shows the rewrite, and three `report_progress` calls tagged with the helper's id, none from `main`.

![recording](recording.svg)

## What to look at

- The first log line `REWRITE(G) Agent call prompt: 558 chars -> 639 chars`: the mod made the helper's task 81 characters longer.
- `CALL main tool=Agent`, then `CALL helper:<id> tool=...`: every step carries who took it. Main never calls `report_progress`.
- `FIRST-CALL helper:<id> at step 2`, `at step 4`: the helper called the tool by itself, after each file.
- The helper's own output is folded inside the agent row. The log is the proof here, and it is written by the mod.

## Plain Claude Code vs with this mod

- Plain: the main agent writes the helper's task. A mod can not see which agent takes a step, and can not add to a helper's task.
- With the mod: every [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step) and [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) event inside a helper carries `agentId`. The mod can rewrite the `Agent` call, so the helper starts with a longer task, or it can send the helper a line later.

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
    Mod->>CC: 1. the mod adds the tool report_progress - $.tool.register
    You->>CC: 2. you ask for three files, done by one helper
    CC->>Mod: 3. the main agent calls Agent - tool.call
    Mod-->>CC: 4. the mod returns the call with a longer prompt
    CC->>Helper: 5. the helper starts with the longer task
    Helper->>CC: 6. Write a.txt
    Helper->>CC: 7. report_progress - the mod answers it - tool.run
    CC->>Mod: 8. every helper call is logged with its agentId - tool.call
    You->>CC: 9. you ask for the log
```

<details>
<summary>Step by step</summary>

1. At the start of the session the mod adds the tool `report_progress(text)`. [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register)
2. You ask for the work. Your prompt does not name the tool.
3. The main agent calls `Agent`. Claude Code asks the mod first. [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call)
4. The mod appends one sentence to `e.prompt` and passes the call on. In mode G only, and only for the main agent (no `agentId`).
5. The helper starts with the longer task. The task text is what the helper sees; it is not a note from a plugin.
6. The helper writes a file.
7. The helper calls `report_progress`. The mod answers `progress recorded`. [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run)
8. Each helper call reaches the mod with `e.agentId`; the mod writes one log line per call.
9. You ask the model to print the log, so you can see it.

</details>

What the mod creates: one tool, `report_progress`, and one rewritten `Agent` call. The mod sits between the main agent and the helper. It adds one sentence to the task and never touches the helper's own steps. For a mod that starts a helper itself, see [demo 20](../20-subagents/). For the other ways to reach a helper, see [demo 46](../46-helper-input-ways/).

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) with call [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register): adds `report_progress` (`mod/hooks/register.tsx` lines 57 to 65).
- Event [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) for that tool: answers `progress recorded` (line 67).
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) with matcher `{ tool: 'Agent' }`: in mode G it returns the call with `prompt` longer (lines 42 to 48).
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) on every tool: logs `CALL main` or `CALL helper:<id>`, and `FIRST-CALL` when a helper calls `report_progress` (lines 97 to 103).
- Other modes (A, B, C, D, F: a line added to the helper's conversation with [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append); T, L: a message with [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send)) are in the same module. Their numbers are in RESULTS.md.

Key lines in `mod/hooks/register.tsx` (mode G, lines 42 to 48):

```tsx
on('tool.call', { tool: 'Agent' }, async ($, e, next) => {
  if ((await getMode($)) !== 'G' || (e as any).agentId !== undefined) return next(e)
  const old = String((e as any).prompt)
  const rewritten = old + SPAWN_G
  await log($, `REWRITE(G) Agent call prompt: ...`)
  return next({ ...(e as any), prompt: rewritten })
})
```

## Try it

```
claude --plugin-dir ./45-subagent-hint/mod
```

For the recorded mode, start it with `HINTER_MODE=G` set. Ask the main agent to hand the three-file task to one helper. Then print `/tmp/hinter.log`. One headless run with a transcript check: `HINTER_MODE=G sh 45-subagent-hint/run.sh`.

## Limits

- What the recording shows: one run, mode G, Haiku. It shows the order reaching the helper through the log.
- What the recording does not show: the helper's transcript. The proof that other modes reach it is in [RESULTS.md](RESULTS.md): the order as a soft line (A) got 0 of 3 helpers to act; G got 3 of 3 in each round.
- This is a tested order in the task text. A line added with [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) is a hint. The helper may skip it (RESULTS.md: B run 1 and 2).
- The recording needs permission checks off (`--permission-mode bypassPermissions`). In auto mode the permission check blocked the rewritten `Agent` call twice in our first try.
- Tested results page: [giving-information-to-agents.md](../docs/tested-behavior/giving-information-to-agents.md).

## Recorded on

Claude Code 2.1.337, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 45-subagent-hint --model haiku --rows 44 --env HINTER_MODE=G --claude-args "--permission-mode bypassPermissions"`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 42](mod/hooks/register.tsx#L42)
- [`tool.run`](../docs/DOLLAR_REFERENCE.md#ref-tool-run) · [`mod/hooks/register.tsx` line 67](mod/hooks/register.tsx#L67)
- [`agent.report`](../docs/DOLLAR_REFERENCE.md#ref-agent-report) · [`mod/hooks/register.tsx` line 51](mod/hooks/register.tsx#L51)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 57](mod/hooks/register.tsx#L57)
- [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) · [`mod/hooks/register.tsx` line 49](mod/hooks/register.tsx#L49)
- [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step) · [`mod/hooks/register.tsx` line 70](mod/hooks/register.tsx#L70)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 50](mod/hooks/register.tsx#L50)
- [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) · [`mod/hooks/register.tsx` line 34](mod/hooks/register.tsx#L34)
- [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) · [`mod/hooks/register.tsx` line 79](mod/hooks/register.tsx#L79)
- [`$.tool.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-tool-register) · [`mod/hooks/register.tsx` line 58](mod/hooks/register.tsx#L58)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)

[← 44 Settings reach](../44-settings-reach/) · [All demos](../README.md#demos) · [46 Helper input ways →](../46-helper-input-ways/)
