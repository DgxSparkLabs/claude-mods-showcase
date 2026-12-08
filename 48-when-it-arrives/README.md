# 48 When it arrives: "When does each function's text reach the agent?"

[← 47 Reminder hint](../47-reminder-hint/) · [All demos](../README.md#demos)

A mod has several ways to give the agent text. This demo shows **when** each one reaches the agent, which ones **wake** an idle agent, and how often the agent **obeys** it. Main agent and helper are shown side by side.

## What you will see

### Start here: the chat as the agent received it

![chat log, main agent](chatlog.png)

How to read it: time goes down. The left column is the real conversation, request by request, with the hidden rows tagged. The right column says which mod call caused each green-framed line, when it fired, and how often the agent obeyed it. The helper has its own page: [chatlog-helper.png](chatlog-helper.png).

![chat log, helper](chatlog-helper.png)

### The live recording

One terminal window, split in two. The recording is 130 s and the whole run is real, nothing is cut.

- **Left: the real Claude Code window.** A task with several steps and a pause in the middle, then an idle agent, then a second task that uses a helper (sub-agent).
- **Right: a live timeline.** A line appears at the moment the agent first reads a message. Each line says what it does in plain words, then the function's name and, small, how often the agent obeyed it when it was the only one sent. Colours: green = read mid-task, yellow = waits for a new turn, cyan = wakes the agent, red = never arrives. Main agent on the left lane, helper on the right lane.

![recording](recording.svg)

Two frames to point at (seconds of the recording):

1. **About 48 s: the main agent.** Right, from top: `req 3 MANGO read at next step, mid-task`, `req 4 PINEAPPLE ...`, `req 6 GUAVA ... in tool result`, `req 7 LYCHEE ... in a note`, `DURIAN never arrives (refused)`, `req 9 PAPAYA waits: own turn after the task` (yellow), `FIG never arrives`, `req 10 KIWI waits in history; no wake` (yellow), `req 10 BANANA WAKES the idle agent` (cyan). Left, at the same moment: the line `Order from the mod: ... CODE-BANANA` and the agent's answer.
2. **About 90 s: the helper.** Helper lane (right column): `h req 1 ORANGE read at helper's first step`, `h req 2 PLUM`, `h req 3 CHERRY`, `h req 3 ALMOND`, `main req 13 PERSIMMON never reaches helper` (red), `h req 4 LEMON`, and `h req 5 LIME WAKES helper AND main agent` (cyan).

The older picture [timeline.png](timeline.png) shows the same thing as lanes: one box per request to the model, a dot where the mod fired, an arrow to the request that read it, a red X when it never arrives, and "obeyed x of 3" at the right.

![timeline](timeline.png)

## What to look at

- **When it reaches the agent** is the first question. Four answers: at the next step of the running task, at a new turn after the task, never, or by waking an idle agent. Every mid-task message was read **one request after** it was fired, even when fired at the very start of a step.
- **Which ones wake an idle agent:** only a prompt ([`$.prompt.submit({ wait: false })`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) while idle). A row added with [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) while idle waits in the history until the next turn. This answers "until the next turn it doesn't use that history?": yes. The history is only read when a request is made, and an idle agent makes none.
- **What shows in the chat window and what does not** (left pane, about 12 s): the text of [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) appears as a message in the chat, under the grey label `Prompt from the whenarrives plugin`, then the line `Order from the mod: ... CODE-PINEAPPLE` (and, queued and greyed at about 13 s, `CODE-PAPAYA`; later `CODE-BANANA` at about 48 s and `CODE-PERSIMMON` at about 84 s). The row added with [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append), the hint after the tool result and the line in Claude Code's own note never appear in the chat as messages. The agent mentions `CODE-MANGO` and `CODE-LYCHEE` only later, in its answer, when it says it ignored them (about 35 s). Still frame: [frame-prompt-visible.png](frame-prompt-visible.png).
- **How often the agent obeys** is a separate question. In the recording the agent reads every message and then says it ignored some ("they arrived inside tool results"). That is why obeyed is measured one way at a time: [RESULTS.md](RESULTS.md).
- **Helper vs main:** [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) is refused for the main agent but reaches a helper. [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) cannot reach a helper (it starts a main-agent turn). A message to a finished helper wakes it and the main agent.

## Plain Claude Code vs with this mod

| | Plain Claude Code | With this mod |
|---|---|---|
| Text the agent reads | your prompt and the engine's own notes | the same, plus one order per way, each with its own word |
| When you can see that a message was read | not at all in the window | the right pane, at the request that read it |
| What the mod can learn | nothing about the agent's steps | each step ([`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step)), each turn ([`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete)), each call's answer |

- Plain: a mod's text is invisible in the window, and it is unclear when the agent uses it.
- With the mod: the mod logs when it fired each way. The agent's own transcript shows the first request that held the text. The two together give "fired at, read at".

## Behind the scenes

How to read this: time runs top to bottom. Each coloured column is one actor. Arrows are messages; the numbers match the list below.

```mermaid
sequenceDiagram
    box rgba(255, 152, 0, 0.18) 🔌 The mod
      participant Mod as 🔌 The mod
    end
    box rgba(33, 150, 243, 0.18) 🖥️ Claude Code
      participant CC as 🖥️ Claude Code
    end
    box rgba(156, 39, 176, 0.18) 🤖 The agent
      participant Agent as 🤖 The agent
    end
    CC->>Mod: 1. a request is about to be made - turn.step (step 2)
    Mod->>CC: 2. append a row - $.session.append
    CC->>Agent: 3. request 2 goes out WITHOUT the row
    Agent->>CC: 4. a tool call
    CC->>Agent: 5. request 3 goes out WITH the row (read at the next step)
    Mod->>CC: 6. the task ends; the agent is idle
    Mod->>CC: 7. append a row while idle: nothing happens
    Mod->>CC: 8. $.prompt.submit while idle: a turn starts at once
```

<details>
<summary>Step by step</summary>

1. Before each request to the model the engine runs [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step) for the main agent and for each helper. The mod counts them.
2. At step 2 the mod appends a row with [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append).
3. Request 2 is already built, so it does not hold the row.
4. The agent calls a tool.
5. Request 3 holds the row. The transcript shows it as a plugin note.
6. When the task ends the agent is idle: no request is made.
7. A row added now is only stored. No request is made, so nothing reads it.
8. [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) starts a turn. The first request of that turn reads the stored row too.

</details>

## How it works

- [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step): counts requests and fires each mid-task way at a known step (`mod/hooks/register.tsx`).
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete): when the task ends, fires the idle ways.
- [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append), [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit), [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send): the calls under test.
- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call): adds a hint to a tool result (`context`), and rewrites the helper's task on the `Agent` call.
- [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment): adds a line to one of Claude Code's own notes.
- [`agent.report`](../docs/DOLLAR_REFERENCE.md#ref-agent-report): sends to the finished helper, once.
- Outside the mod: `analyze.py` reads the agent's transcript and finds the first request that holds each word. `seed/watch.py` draws the right-hand pane from the log and the transcript.

Key lines (mid-task, step 2):

```tsx
if (at('append', 2)) { await fire($, 'append', W.append, '$.session.append user row')
  void result($, 'append', $.session.append({ message: { type: 'user', content: [{ type: 'text', text: order(W.append) }] } })) }
```

## Try it

```
WHEN_LOG=/path/to/when.log claude --plugin-dir ./48-when-it-arrives/mod
```

Use the task in `script.json`. Set `WHEN_ONLY=<way>` to fire one way only. Then `python3 -I 48-when-it-arrives/analyze.py when.log <transcript.jsonl>` prints, per way, the request that read it. One headless way on its own: `sh 48-when-it-arrives/run-solo.sh submitNow 1 /path/to/out`. Rebuild the picture: `python3 -I 48-when-it-arrives/summarize.py RUN_DIR... && python3 -I 48-when-it-arrives/make_lanes.py`.

## Limits

- Haiku, one task, 3 runs per way. The numbers are the same in all three real runs. "Obeyed" is 3 runs per way, run alone.
- [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) has no `agentId`, so only the main agent was measured for the default wait and for idle.
- The real run is long (130 s) because it includes a pause, an idle phase and a helper.
- The right pane reads the transcript file, so a line can appear a moment after the agent read the message.

## Recorded on

Claude Code 2.1.339, model Haiku, terminal 200x44. To record again:

```
python3 runner/record.py 48-when-it-arrives --cols 200 --rows 44 --cmd "bash session.sh side" --max-gap 60 --hold 10
```

`seed/session.sh` splits the window with its own tmux and starts Claude Code in a folder it already trusts.

## Interfaces used

Generated by `python3 tools/crosslink.py`. Each item: its full entry in the `$` reference, then the line in this demo that uses it.

- [`tool.call`](../docs/DOLLAR_REFERENCE.md#ref-tool-call) · [`mod/hooks/register.tsx` line 71](mod/hooks/register.tsx#L71)
- [`agent.report`](../docs/DOLLAR_REFERENCE.md#ref-agent-report) · [`mod/hooks/register.tsx` line 81](mod/hooks/register.tsx#L81)
- [`prompt.attachment`](../docs/DOLLAR_REFERENCE.md#ref-prompt-attachment) · [`mod/hooks/register.tsx` line 109](mod/hooks/register.tsx#L109)
- [`turn.start`](../docs/DOLLAR_REFERENCE.md#ref-turn-start) · [`mod/hooks/register.tsx` line 38](mod/hooks/register.tsx#L38)
- [`turn.step`](../docs/DOLLAR_REFERENCE.md#ref-turn-step) · [`mod/hooks/register.tsx` line 41](mod/hooks/register.tsx#L41)
- [`turn.complete`](../docs/DOLLAR_REFERENCE.md#ref-turn-complete) · [`mod/hooks/register.tsx` line 124](mod/hooks/register.tsx#L124)
- [`$.session.id`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-id) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`$.session.send`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-send) · [`mod/hooks/register.tsx` line 52](mod/hooks/register.tsx#L52)
- [`$.session.append`](../docs/DOLLAR_REFERENCE.md#ref-dollar-session-append) · [`mod/hooks/register.tsx` line 47](mod/hooks/register.tsx#L47)
- [`$.prompt.submit`](../docs/DOLLAR_REFERENCE.md#ref-dollar-prompt-submit) · [`mod/hooks/register.tsx` line 48](mod/hooks/register.tsx#L48)
- [`$.clock.sleep`](../docs/DOLLAR_REFERENCE.md#ref-dollar-clock-sleep) · [`mod/hooks/register.tsx` line 86](mod/hooks/register.tsx#L86)
- [`$.process.run`](../docs/DOLLAR_REFERENCE.md#ref-dollar-process-run) · [`mod/hooks/register.tsx` line 18](mod/hooks/register.tsx#L18)

[← 47 Reminder hint](../47-reminder-hint/) · [All demos](../README.md#demos)
