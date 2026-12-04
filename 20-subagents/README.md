# 20 Subagents: "A second pair of eyes, spawned by the mod"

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
- With the mod: the mod decides when an agent runs (after a turn that edited code), which agent type it is, and which model it uses (all subagents of the session are forced onto `haiku`). It also edits the report before the parent reads it.
- The model is never offered `eyes:review`. Only the mod starts it.

## Behind the scenes

```mermaid
sequenceDiagram
    actor You
    participant CC as Claude Code
    participant Mod as The mod hooks
    participant Model
    participant Agent as eyes review agent
    Mod->>CC: $.agent.register eyes review
    Mod->>CC: agent.offer says not offered
    You->>CC: Add retry logic to fetch.py
    CC->>Model: turn
    Model->>CC: Edit fetch.py
    CC->>Mod: tool.call Edit
    Mod->>Mod: state edited = true
    CC->>Mod: turn.complete on main loop
    Mod->>CC: $.agent.spawn eyes review
    CC->>Mod: agent.spawn
    Mod-->>CC: next with model haiku
    CC->>Agent: start on fetch.py
    Agent-->>CC: report with VERDICT
    CC->>Mod: agent.report
    Mod->>You: $.ui.status and $.ui.toast badge
    Mod-->>CC: report text with badge in front
    You->>CC: What did the review say
    CC->>Model: report with badge is in context
```

The mod, not the model, decides when the agent runs. It watches edits, waits for the turn to end, and starts the agent itself. Two more hooks sit on the agent: one forces its model, one rewrites its report before the parent reads it.

## How it works

- Event `session.start` and call `$.agent.register`: define the agent type `eyes:review` (read-only tool `Read`, its own short prompt).
- Event `agent.offer` with matcher `{ agent: 'eyes:review' }`: answers `{ isOffered: false }`, so the model cannot call it.
- Event `tool.call` for `Edit` and `Write`: set a flag in plugin state.
- Event `turn.complete` on the main loop (no `agentId`): if the flag is set, call `$.agent.spawn`.
- Event `agent.spawn`: sets `model: 'haiku'` for every subagent.
- Event `agent.report` with matcher `{ subagentType: 'eyes:review' }`: reads the verdict, writes the badge to `$.ui.status` and `$.ui.toast`, and returns the report with the badge in front.

Key lines in `mod/hooks/register.tsx`:

```tsx
on('turn.complete', async ($, e, next) => {
  if (e.agentId === undefined && (await read($, edited))) await startReview($)
  return next(e)
})
on('agent.spawn', async ($, e, next) => next({ ...e, model: CHEAP }))
```

`startReview` is a top-level function, because functions that take `$` must be.

Note: the session already runs on Haiku, so the forced model shows the same name as the main model. The line `running on claude-haiku-5-5` is the model the spawn answered with. With a larger main model the agent would still run on Haiku.

## Try it

```
claude --plugin-dir ./20-subagents/mod
```

Run it in a folder with a `fetch.py` (see `seed/`). Ask: "Add retry logic to fetch.py: try up to 3 times." Wait for the badge, then ask "What did the review say?"

## Recorded on

Claude Code 2.1.336, model haiku, 110x44 terminal, by `python3 runner/record.py 20-subagents --rows 44`.
