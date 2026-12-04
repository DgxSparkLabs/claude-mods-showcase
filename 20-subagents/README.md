# 20 Subagents: "The mod hires its own reviewer"

[← 19 The model, called by the mod](../19-model-calls/) · [All demos](../README.md#demos) · [21 Compaction and the conversation →](../21-compaction/)

Define agent types, spawn agents and review their reports.

## What you will see

You ask the model to add retry logic to `fetch.py`. It edits the file and answers in one sentence. When that turn ends, the mod starts a review agent of its own, `eyes:review`, on the edited file. The model did not ask for it. A row for the agent shows in the agent list, and the status line says which model it runs on. When the agent finishes, the status line and a toast show a badge such as `[eyes: 2 ISSUE(S)]`. You then ask "What did the review say?" and the model quotes the verdict, badge first.

![recording](recording.svg)

## What to look at

- The status line right after the first answer: `eyes: review agent running on claude-haiku-5-5`. Nobody asked for an agent.
- The agent row `eyes:review` ("Review the edit") in the agent list under the prompt box.
- The toast and status line `[eyes: N ISSUE(S)]`, written by the mod before the report reached the main thread.
- The last answer: the model quotes the report, and the badge stands in front of the agent's own `VERDICT:` line.

## Plain Claude Code vs with this mod

- Plain: a subagent runs only when the model decides to call the Agent tool. You can ask for a review in the prompt, but nothing starts one after each edit, and nothing sits between the agent's report and the parent.
- With the mod: the mod decides when an agent runs (after a turn that edited code) and which agent type it is. It also picks the model: all subagents of the session are forced onto `haiku`. It also edits the report before the parent reads it.
- The model is never offered `eyes:review`. Only the mod starts it.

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
    box rgba(156, 39, 176, 0.18) 🧠 Model
      participant Model as 🧠 Model
    end
    box rgba(156, 39, 176, 0.18) 🤖 Review agent
      participant Agent as 🤖 Review agent
    end
    box rgba(0, 188, 212, 0.18) 🖼️ Screen
      participant Screen as 🖼️ Screen
    end
    Mod->>CC: 1. the session opens and the mod defines a review agent - $.agent.register
    Mod->>CC: 2. the mod says the model may not call this agent - agent.offer
    You->>CC: 3. you ask for retry logic in fetch.py
    Model->>CC: 4. the model edits fetch.py with the Edit tool
    CC->>Mod: 5. an edit is about to run - tool.call
    Note over Mod: it notes in state that code changed
    CC->>Mod: 6. the turn on the main thread ends - turn.complete
    Mod->>CC: 7. the mod starts the review agent itself - $.agent.spawn
    CC->>Mod: 8. Claude Code asks the mod about the start, and the mod picks the small model haiku - agent.spawn
    CC->>Agent: 9. the agent starts and reads fetch.py
    Agent-->>CC: 10. the agent sends its report with a VERDICT line
    CC->>Mod: 11. Claude Code hands the report to the mod - agent.report
    Mod->>Screen: 12. the mod shows a badge in the status line and in a toast - $.ui.status
    Mod-->>CC: 13. the mod returns the report with the badge in front
    You->>CC: 14. you ask what the review said and the model quotes the badge
```

<details>
<summary>Step by step</summary>

1. At the start of the session the mod defines an agent type named `eyes:review`. It may only read files and has its own short prompt. [`$.agent.register`](../docs/DOLLAR_REFERENCE.md#noun-agent)
2. The mod tells Claude Code that the model is never offered this agent. Only the mod can start it. [`agent.offer`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
3. You ask for a code change. [`prompt`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)
4. The model edits the file. `Edit`
5. Claude Code tells the mod about the edit. The mod sets a flag in plugin state. [`tool.call`](../docs/DOLLAR_REFERENCE.md#event-group-tool)
6. The turn on the main thread ends. The mod checks the flag, which is set. [`turn.complete`](../docs/DOLLAR_REFERENCE.md#event-group-turn)
7. The mod starts the review agent on the edited file, without the model asking. [`$.agent.spawn`](../docs/DOLLAR_REFERENCE.md#noun-agent)
8. Before the agent starts, the mod forces it onto the cheap model haiku. This holds for every subagent of the session. [`agent.spawn`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
9. The agent starts, reads the file once and gives a verdict. [`subagentType`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
10. The agent answers with `VERDICT: ok` or `VERDICT: N issue(s)` and one line per issue. [`report`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
11. Claude Code hands the report to the mod before the main model sees it. [`agent.report`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
12. The mod turns the verdict into a badge such as `[eyes: 2 ISSUE(S)]`. It shows the badge in the status line and as a toast. [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#noun-ui)
13. The mod returns the report with the badge written in front, so the main model reads the badge first. [`agent.report`](../docs/DOLLAR_REFERENCE.md#event-group-agent)
14. You ask what the review said. The model quotes the report, badge first. [`prompt`](../docs/DOLLAR_REFERENCE.md#event-group-prompt)

</details>

`eyes:review` is the review agent this mod adds. It reads the edited file and replies with a verdict. The badge, for example `[eyes: PASS]`, is the short result the mod writes in front of that report.

The mod, not the model, decides when the agent runs. It watches for edits, waits for the turn to end, and starts the agent itself. Two more hooks sit on the agent. One forces its model, and one rewrites its report before the parent reads it.

## How it works

- Event [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) and call [`$.agent.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-agent-register): define the agent type `eyes:review` (read-only tool `Read`, its own short prompt).
- Event [`agent.offer`](../docs/DOLLAR_REFERENCE.md#ref-agent-offer) with matcher `{ agent: 'eyes:review' }`: answers `{ isOffered: false }`, so the model cannot call it.
- Event [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) for `Edit` and `Write`: set a flag in plugin state.
- Event [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) on the main loop (no `agentId`): if the flag is set, call [`$.agent.spawn`](../docs/DOLLAR_REFERENCE.md#ref-dollar-agent-spawn).
- Event [`agent.spawn`](../docs/DOLLAR_REFERENCE.md#ref-agent-spawn): sets `model: 'haiku'` for every subagent.
- Event [`agent.report`](../docs/DOLLAR_REFERENCE.md#ref-agent-report) with matcher `{ subagentType: 'eyes:review' }`: reads the verdict, writes the badge to [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) and [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast), and returns the report with the badge in front.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('turn.complete', async ($, e, next) => {
  if (e.agentId === undefined && (await read($, edited))) await startReview($)
  return next(e)
})
on('agent.spawn', async ($, e, next) => next({ ...e, model: CHEAP }))
```

`startReview` takes `$`. The API needs such a helper at the top level of the module, outside the hooks.

Note: the session already runs on Haiku, so the forced model shows the same name as the main model. The line `running on claude-haiku-5-5` is the model the spawn answered with. With a larger main model the agent would still run on Haiku.

## Try it

```
claude --plugin-dir ./20-subagents/mod
```

Run it in a folder with a `fetch.py` (see `seed/`). Ask: "Add retry logic to fetch.py: try up to 3 times." Wait for the badge, then ask "What did the review say?"

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x44. To record again: `python3 runner/record.py 20-subagents --rows 44`.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 36](mod/hooks/register.tsx#L36)
- [`agent.offer`](../docs/DOLLAR_REFERENCE.md#ref-agent-offer) · [`mod/hooks/register.tsx` line 33](mod/hooks/register.tsx#L33)
- [`agent.spawn`](../docs/DOLLAR_REFERENCE.md#ref-agent-spawn) · [`mod/hooks/register.tsx` line 46](mod/hooks/register.tsx#L46)
- [`agent.report`](../docs/DOLLAR_REFERENCE.md#ref-agent-report) · [`mod/hooks/register.tsx` line 49](mod/hooks/register.tsx#L49)
- [`session.start`](../docs/DOLLAR_REFERENCE.md#ref-session-start) · [`mod/hooks/register.tsx` line 27](mod/hooks/register.tsx#L27)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 40](mod/hooks/register.tsx#L40)
- [`$.ui.toast`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-toast) · [`mod/hooks/register.tsx` line 54](mod/hooks/register.tsx#L54)
- [`$.ui.status`](../docs/DOLLAR_REFERENCE.md#ref-dollar-ui-status) · [`mod/hooks/register.tsx` line 22](mod/hooks/register.tsx#L22)
- [`$.agent.spawn`](../docs/DOLLAR_REFERENCE.md#ref-dollar-agent-spawn) · [`mod/hooks/register.tsx` line 17](mod/hooks/register.tsx#L17)
- [`$.agent.register`](../docs/DOLLAR_REFERENCE.md#ref-dollar-agent-register) · [`mod/hooks/register.tsx` line 28](mod/hooks/register.tsx#L28)

[← 19 The model, called by the mod](../19-model-calls/) · [All demos](../README.md#demos) · [21 Compaction and the conversation →](../21-compaction/)
