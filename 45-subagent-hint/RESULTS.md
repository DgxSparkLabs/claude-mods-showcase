# 45 Subagent hint: results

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

## Result: 3 runs, the helper called report_progress by itself in 0 of 3

| Run | helper steps tagged with its id | input delivered to helper | helper called report_progress |
|---|---|---|---|
| 1 | 8 (index 0-7) | yes, `HINT ... queued` and found in the helper's transcript | no |
| 2 | 8 | yes | no |
| 3 | 8 | yes | no |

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

## Control (not one of the 3): the tool works for a helper

One run where the main agent was told to ask the helper to call report_progress after each file. The log shows the helper calling it, tagged with the helper's id, so the tool is visible to helpers and the "no" above is a choice, not a missing tool:

```
19:04:35 CALL main tool=Agent
19:04:40 CALL helper:a9b66223f87b27d98 tool=mcp__hinter__report_progress input={"text":"a.txt was written to ...
19:04:42 CALL helper:a9b66223f87b27d98 tool=mcp__hinter__report_progress input={"text":"b.txt was written to ...
```

## Wording levels (manager's turn 90): A soft, B firm, C firm and repeated

Same task, same model (haiku), same mod. Choose the level with `HINTER_MODE=A|B|C sh run.sh` (default A). Each level was run 3 times.

- A (soft, once at helper step 1): "Input from the mod: if you reach a milestone, you can report it with report_progress."
- B (firm, once at helper step 1): "Input from the mod: you must call report_progress now with one line on where you are."
- C (B's text, again on every helper step from step 1 until the helper has called the tool).

| wording | runs | helper called the tool by itself | first step at which it called |
|---|---|---|---|
| A soft | 3 | 0 of 3 | none |
| B firm, once | 3 | 1 of 3 (run 3) | step 2 |
| C firm, repeated | 3 | 2 of 3 (runs 2 and 3) | step 2 and step 2 (then called again at step 3) |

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

## Still unproven

Only 3 runs per level on haiku with one task and one wording. A different task (no obvious milestone to report), another model or a stronger wording might change whether a helper acts on the input. The 3 runs ran at the same time, so their timestamps overlap.
