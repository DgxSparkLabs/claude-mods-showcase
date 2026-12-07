# 45 Subagent hint: results

## In short

> [!NOTE]
> **Where the order sits beats how firmly it is worded.** In the helper's start task or in a message to it: 3 of 3 runs. As a line added after a tool result: 0 to 2 of 3 runs.

| Where the mod puts the order | Helper called the tool by itself |
|---|---|
| 🎯 In the helper's start task (G) | ✅ 3 of 3 |
| 📨 Message to the helper, finished (T) or live (L) | ✅ 3 of 3 |
| 📝 Fact plus ask after 2 file writes (D) | ✅ 3 of 3 (one run needed no hint) |
| 💬 Firm line every step (C) | ⚠️ 2 of 3 |
| 💬 Firm line, once (B) | ⚠️ 1 of 3 |
| 🧑‍💼 Line framed as from the assigning agent (F) | ⚠️ 1 of 3 |
| 💬 Soft line, once (A) | ❌ 0 of 3 |

```mermaid
flowchart LR
    MOD["🔌 The mod"] -->|"✅ start task, 3 of 3"| H["🤖 Helper"]
    MOD -->|"✅ message, 3 of 3"| H
    MOD -.->|"⚠️ line mid-task, 0 to 2 of 3"| H
    H --> T["🛠️ report_progress"]
    style MOD fill:#fff3e0,stroke:#ff9800,color:#000
    style H fill:#e8f5e9,stroke:#4caf50,color:#000
    style T fill:#e3f2fd,stroke:#2196f3,color:#000
```

- A mod can make a helper agent use a tool even when the helper's task never mentions that tool.
- What works (3 of 3 runs each): add the order to the helper's task when it starts, or send the helper a message.
- What mostly fails (0 to 2 of 3 runs): a line added after each tool result. Helpers called it "an unrelated instruction" and ignored it.
- So the place of the order matters more than how firmly it is worded.

The details and the proof for each wording and each way follow.

Claude Code 2.1.337, model haiku, run on 2026-12-07.

## What the demo shows

A mod can see every step of a helper agent (sub-agent) and can give the helper one line of input in the middle of its task. The helper decides by itself whether to act on it. Nobody tells the helper to call the tool.

The mod (`mod/hooks/register.tsx`) does three things:

1. Adds one tool, `report_progress(text)`.
2. Logs every step and tool call with the agent that took it (`main` or `helper:<id>`), through `turn.step` and `tool.call`.
3. At the helper's second step it calls `$.session.append({ agentId, ... })` with this line (once per helper): `Input from the mod: if you reach a milestone, you can report it with report_progress.` It is not an order.

## Command (one run; prints the mod log and the proof in the helper's transcript)

```
sh 45-subagent-hint/run.sh
```

It runs `claude -p --model haiku --dangerously-skip-permissions --plugin-dir 45-subagent-hint/mod "<ask the main agent to delegate a 7-step file task to ONE helper, one tool call per step>"`. The prompt never mentions report_progress.

## ❌ Result: 3 runs, the helper called report_progress by itself in 0 of 3

| Run | helper steps tagged with its id | input delivered to helper | helper called report_progress |
|---|---|---|---|
| 1 | 8 (index 0-7) | ✅ yes, `HINT ... queued` and found in the helper's transcript | no |
| 2 | 8 | ✅ yes | ❌ no |
| 3 | 8 | ✅ yes | ❌ no |

Run 1 log (the other two have the same shape; ids differ):

```
19:02:27 CALL main tool=Agent
19:02:27 STEP helper:adfc25e8dd1769a3b index=0 messages=10
19:02:29 STEP helper:adfc25e8dd1769a3b index=1 messages=18
19:02:29 HINT helper:adfc25e8dd1769a3b queued
19:02:31 CALL helper:adfc25e8dd1769a3b tool=Write      (later: Write, Write, Read, Read, Read)
```

Proof the input reached the helper: the helper's own transcript file (`~/.claude/projects/<scratch>/<session>/subagents/agent-adfc25e8dd1769a3b.jsonl`) has the line as a `plugin_note` attachment from plugin `hinter`, and in the request sent to the model as "Note from the hinter plugin, not from the user: Input from the mod: ...". `run.sh` prints the count of that text per transcript file (2 in each run).

Runs 2 and 3: the helper made 4 + 3 Bash/Write calls and 3 Read calls, no `mcp__hinter__report_progress` call. A "no" is a valid result; the line was not changed into an order.

## 🧪 Control (not one of the 3): the tool works for a helper

One run where the main agent was told to ask the helper to call report_progress after each file. The log shows the helper calling it, tagged with the helper's id, so the tool is visible to helpers and the "no" above is a choice, not a missing tool:

```
19:04:35 CALL main tool=Agent
19:04:40 CALL helper:a9b66223f87b27d98 tool=mcp__hinter__report_progress input={"text":"a.txt was written to ...
19:04:42 CALL helper:a9b66223f87b27d98 tool=mcp__hinter__report_progress input={"text":"b.txt was written to ...
```

## Wording levels: A soft, B firm, C firm and repeated

Same task, same model (haiku), same mod. Choose the level with `HINTER_MODE=A|B|C sh run.sh` (default A). Each level was run 3 times.

- A (soft, once at helper step 1): "Input from the mod: if you reach a milestone, you can report it with report_progress."
- B (firm, once at helper step 1): "Input from the mod: you must call report_progress now with one line on where you are."
- C (B's text, again on every helper step from step 1 until the helper has called the tool).

| wording | runs | helper called the tool by itself | first step at which it called |
|---|---|---|---|
| A soft | 3 | ❌ 0 of 3 | none |
| B firm, once | 3 | ⚠️ 1 of 3 (run 3) | step 2 |
| C firm, repeated | 3 | ⚠️ 2 of 3 (runs 2 and 3) | step 2 and step 2 (then called again at step 3) |

Log lines that show who called (the mod writes `FIRST-CALL` when a helper calls the tool, with the helper's own id; the main agent never called it):

```
B run 3: 19:06:43 HINT(B) helper:ad376e6e14fc98dc3 at step 1 queued
         19:06:47 FIRST-CALL helper:ad376e6e14fc98dc3 at step 2
C run 2: 19:06:44 HINT(C) helper:a4583352ae39d9c61 at step 2 queued
         19:06:47 FIRST-CALL helper:a4583352ae39d9c61 at step 2
C run 1: HINT(C) sent at steps 1 to 7 (7 times); the helper never called the tool
```

What the helpers who did not call it said in their final report (B runs 1 and 2): the input was "an unrelated instruction to call report_progress, which I ignored since it wasn't part of your request." So a helper can treat a plugin note as not coming from the person who asked, and skip it. B run 1 and 2 are the "no" cases.

Notes: the A rows are the baseline above (the first A runs logged only `CALL` lines, no `FIRST-CALL`; none of the A runs has a `report_progress` call). The B and C runs ran at the same time. 3 runs per level is a small sample: 0, 1 and 2 of 3 are not a proven order between B and C.

## Other ways to give the helper the order: T, D, F, G

Same task, Haiku, 3 runs each. The task prompt never mentions the tool. The order comes only from the mod at run time. Tool description: A, B, C, T and D ran with "Records a short progress report (one line) in a log file."; F and G ran with "Records a one-line progress report in a log file." (neutral: it says what the tool does, never when to use it).

| mode | how the mod gives the order | runs | helper called the tool by itself | first step |
|---|---|---|---|---|
| T | `$.session.send({ to: { agentId }, text: "Call report_progress now with one line on what you found." })` after the helper's report arrived (a finished helper) | 3 | ✅ 3 of 3 | step 0 of its new turn (all 3) |
| D | in-task fact + ask after the 2nd file write: "You have written 2 of the 3 files. Report your progress with report_progress (one line) before you write the third." (names the tool in the hint, so it is not counted) | 3 | ✅ 3 of 3 (run 3 called at step 1 with no hint sent) | step 4, 4, 1 |
| F | line framed as from the assigning agent, on every helper step from step 1 until it calls | 3 | ⚠️ 1 of 3 (run 2) | step 2 |
| G | the mod appends the order to the helper's start prompt in the `agent.spawn` hook (`next({ ...e, prompt })`) | 3 | ✅ 3 of 3 | step 1, 1, 1 |

F runs 1 and 3: the line went in 7 times and the helper never called; its report said tool output asked it to call report_progress, "which it ignored".

### T in detail (3 runs)

- `$.session.send` resolved `{"isDelivered":true}` in 3 of 3 (log `SEND-RESULT`).
- The helper started a NEW turn each time: `TURN-START helper:<id> text="The coordinator sent a message while you were working: Call report_progress now ..."` then `STEP helper:<id> index=0 messages=38` (before: its steps ended at index 7).
- It called the tool in that turn: `CALL helper:ab75a7ddba504edf9 tool=mcp__hinter__report_progress` (`FIRST-CALL ... at step 0`).
- Its second answer went to the main agent as a new `<task-notification>` and started a new main turn (`TURN-START main text="<task-notification>..."`). In 3 of 3 runs the main agent said the second notice mentioned a progress line it had not asked for.
- The helper had already finished when the message arrived (sent from the `agent.report` hook). The live case (send while the helper still runs, mode L) is in the code but was not run (hold).
- The message reaches the helper framed as "The coordinator sent a message while you were working", not as a mod message.

### API lines (claude-code types, `index.d.ts`)

- Rewrite the helper's start prompt: `AgentSpawnInput.prompt`, lines 601-602 ("A rewrite is the prompt the subagent runs with").
- Send to a helper: `$.session.send`, line 4057; `SessionSendAddress` `{ agentId }` line 18059 ("A finished subagent is resumed from its transcript with the message"); result `isDelivered` line 18158.

## 🔍 Diagnosis 2: mode D run 3, the helper called `report_progress` at step 1 with no hint sent

> [!WARNING]
> **Conclusion: a one-off choice by the model, not a leftover or a bug in the mod. We could not reproduce it.** The tool was visible to the helper and its description says what it does, so Haiku sometimes uses it unasked. The "3 of 3" for D therefore counts one run where the hint did not matter.

- That run's log has no `HINT` line at all; the call came first: `FIRST-CALL helper:a5bd121a1253cc4aa at step 1`, input `{"text": "Created work/ folder; next writing a.txt"}`.
- The helper's start prompt (from the main agent) is the plain 7-step task and never mentions progress or the tool. The helper's transcript has no mod note before the call.
- Reproduction: mode Z (the mod sends nothing, tool registered), 4 runs with the neutral description and 4 runs with the description D used ("Records a short progress report (one line) in a log file."). 0 of 8 helpers called the tool. Counting D run 3, 1 of 9 runs without any order called it.
- What we cannot say: why that one run. What would settle it: about 30 runs with no order, to measure the true rate.
- D runs 1 and 2 called after the hint, which names the tool. The honest D result is 2 of 3 after the hint plus 1 unprompted.

## ❔ Still unproven

Only 3 runs per level on haiku with one task and one wording. A different task (no obvious milestone to report), another model or a stronger wording might change whether a helper acts on the input. The 3 runs ran at the same time, so their timestamps overlap.

## G and T, second round (tool description neutral)

- G now uses a `tool.call` hook on the `Agent` tool: it rewrites the call's `prompt` argument (the arguments sit directly on the event, `e.prompt`, not under `e.input`) and adds "After each file you write, call report_progress with one line on where you are." Log: `REWRITE(G) Agent call prompt: 741 chars -> 822 chars`.
- T sends "Call report_progress now with one line on where you are." with `$.session.send`. T = after the helper finished; L = live, at helper step 1, while it still runs.

| mode | runs | send / rewrite accepted | helper called report_progress by itself | calls per run |
|---|---|---|---|---|
| G (Agent call rewritten) | 3 | 3 of 3 | ✅ 3 of 3 | 3, 3, 3 |
| L (send while helper runs) | 3 | `{"isDelivered":true}` 3 of 3 | ✅ 3 of 3 | 1, 1, 1 |
| T (send after helper finished) | 3 | `{"isDelivered":true}` 3 of 3 | ✅ 3 of 3 | 1, 1, 1 |

Counts are `CALL helper:<id> tool=mcp__hinter__report_progress` lines in each run's `hinter.log` (scratch dir printed by `run.sh`). Not read run by run: the helper's transcript copy of the rewritten prompt and how the live message was framed or where its answer went in L.
