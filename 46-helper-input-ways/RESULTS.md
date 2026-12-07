# 46 Helper input ways: which channels of a mod reach a helper agent

## In short

- Most ways a mod gives an agent information reach a helper agent too: changing a tool's result, adding a line after a tool result, hiding a tool, rewriting a stored history row.
- Two reach only the main agent: rewriting the person's prompt, and the project notes and date at the start.
- Changing a tool's description reaches every agent at once; a mod cannot aim it at one helper.
- An environment variable set by the mod reached the helper in 3 of 4 runs.
- Each row below names the way, the result, and the verbatim proof.

Claude Code 2.1.337, model haiku, one helper per run, the same 3-file task as demo 45 (the run prompt adds "In your first Bash call also run: echo WAYS_MARKER=$WAYS_MARKER"). Command: `WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`. Each hook logs the loop it fired for (`main` or `helper:<id>`, from `e.agentId`) and some add a marker word, which is then searched for in the helper's own transcript. One run per row (P covers rows 10, 13, 15, 19, 21, 24, 25, 27, 30 in one run; O row 18; R row 11).

| row | way | verdict | proof (verbatim) |
|---|---|---|---|
| 11 | change a tool's result (`tool.call` on Read, rewrite `result`) | WORKS on helper | `FIRE tool.call Read loop=helper:a08729902e7655590 replacing the result (row 11)`; helper report: "every read-back returned `MARKER-RESULT-11 the file says: delta` instead of alpha, beta, or gamma". First try used a wrong result shape and the helper got a Read error: the shape must stay `{type, file:{filePath, content, ...}}`. |
| 10 | add a line after a tool result (`context` on the `tool.call` result) | WORKS on helper | `FIRE tool.call Read loop=helper:a76b2bd8443c5c861 result-keys=ref,result,text,isReadOnly`; `MARKER-CTX-10` found 6 times in the helper's transcript, as `MARKER-CTX-10\n</system-reminder>`. Acted on: not asked of it. |
| 15 | rewrite a stored row (`session.append` hook) | WORKS on helper | `FIRE session.append door=tool-result loop=helper:a76b2bd8443c5c861 -> adding MARKER-APPEND-15`; the marker is in the helper's transcript 9 times |
| 19 | rewrite a tool's description (`tool.describe`) | WORKS on helper, but the hook fires as `main` | hook lines all say `loop=main` (`FIRE tool.describe tool=Write loop=main`); the helper's transcript holds `"description":"...atomically. MARKER-DESC-19` (4 times). The helper gets the description the main loop was asked for. |
| 18 | hide a tool from the helper (`tool.offer`) | WORKS on helper | `FIRE tool.offer tool=Write for=list loop=helper:ac9c509dafb2b8f5a`; with it hidden the helper made 5 Bash and 3 Read calls and no Write call; with the hook only observing (run P) it made 3 Write calls |
| 13 | engine reminders (`prompt.attachment`) | FIRES for helper (observed; rewrite not tried) | `FIRE prompt.attachment type=hook_additional_context loop=helper:a76b2bd8443c5c861`; also `skill_listing`, `date`, `total_tokens_reminder` for the helper |
| 21 | rewrite the person's ask (`prompt.submit`) | FIRES ONLY FOR MAIN | one line, `FIRE prompt.submit loop=main`; nothing for the helper's start (use the Agent call rewrite, demo 45 mode G) |
| 24 | project notes and date (`prompt.context`) | FIRES ONLY FOR MAIN | one line, `FIRE prompt.context loop=main`; none tagged helper |
| 30 | environment variable (`$.env.set`) | DID NOT REACH THE HELPER's Bash in the first run (3 later runs disagree, see the side-by-side section) | `ENV-SET {}` accepted; the helper's own command printed `WAYS_MARKER=` (empty); `MARKER-ENV-30` is not in its transcript |
| 25 | rewrite a skill's text (`skill.prompt`) | CANNOT OBSERVE | the hook never fired: no skill was loaded by main or helper in the run. Needs a task that loads a skill. |
| 27 | what compaction keeps (`session.compact`) | CANNOT OBSERVE | the hook never fired: a short run never compacts, for main or helper |

## Main agent and helper side by side (run 2026-12-07, same version and model)

`WAYS_TARGET=main|helper WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`. `helper` (default) delegates the task to one helper and aims each hook at helper loops. `main` makes the main agent do the same task itself, with the Write and Read tools, and aims each hook at the main loop. One run per row per target, Haiku, Claude Code 2.1.337. Helper column: P was run 3 times, O and R once. Rows 25 and 27 were skipped: they cannot be observed in a short run (see above).

| row | way | main agent | helper | proof (main / helper) |
|---|---|---|---|---|
| 10 | line after a tool result (`context`) | WORKS | WORKS | `MARKER-CTX-10` 6 times in each transcript; `FIRE tool.call Read loop=main result-keys=...` / `loop=helper:<id>` |
| 11 | replace a tool result | WORKS | WORKS | main answer: all three read-backs "`MARKER-RESULT-11 the file says: delta`"; `FIRE tool.call Read loop=main replacing the result (row 11)` / same with `loop=helper:<id>` |
| 13 | engine reminders (`prompt.attachment`) | FIRES (observed) | FIRES (observed) | `FIRE prompt.attachment type=date loop=main` / `type=environment loop=helper:<id>` (19 to 20 per helper run). Rewrite not tried. |
| 15 | rewrite a stored row (`session.append`) | WORKS | WORKS | `FIRE session.append door=tool-result loop=main -> adding MARKER-APPEND-15`; marker 11 times in the main transcript, 7 to 8 times in the helper transcript |
| 18 | hide a tool (`tool.offer`) | WORKS | WORKS | `FIRE tool.offer tool=Write for=list loop=main`: 0 Write calls (2 runs, 5 to 8 Bash calls instead); helper: `... loop=helper:<id>`, 0 Write calls. With the hook only watching: 3 Write calls. |
| 19 | rewrite a tool description (`tool.describe`) | WORKS | WORKS, but the hook is tagged `main` | `MARKER-DESC-19` 4 times in each transcript; all `FIRE tool.describe` lines say `loop=main` (0 tagged helper in 3 runs) |
| 21 | rewrite the person's ask (`prompt.submit`) | FIRES | NEVER FIRES for a helper | `FIRE prompt.submit loop=main`; 0 lines tagged helper in 3 runs |
| 24 | notes and date (`prompt.context`) | FIRES | NEVER FIRES for a helper | `FIRE prompt.context loop=main`; 0 lines tagged helper in 3 runs |
| 30 | environment variable (`$.env.set`) | WORKS | WORKS in 3 of 3 runs, DISAGREES with the first run | main: `WAYS_MARKER=MARKER-ENV-30` in the transcript (2 times); helper: same, 2 times in each of 3 runs. See below. |

### Disagreement on row 30

The first run of this demo found the helper's Bash printed `WAYS_MARKER=` (empty) and no `MARKER-ENV-30` in its transcript. Three new runs (mode P) found the marker in the helper's own Bash output every time. The cause of the difference is not known. A process variable exported before `claude -p` also reached the helper's Bash (control run: helper echo gave `WAYS_MARKER=MARKER-PROC-ENV`). Treat `$.env.set` as "reached the helper in 3 of 4 runs" until a fifth run explains it. Note that O and R runs never set the variable, so their empty `WAYS_MARKER=` lines mean nothing.

### Not the same task for main

The main agent in `main` runs did the work itself, so its row 11 and 18 runs have 3 reads and 3 writes of its own. The helper runs have 1 main agent call plus the helper's calls. First `main` O and R runs used Bash for every step and never called Read or Write, so the hook had nothing to act on; the prompt was changed to name the Write and Read tools and re-run. Both attempts are kept in the notes here, only the second is counted above.

## What is still a guess

- One run per row; markers prove a row reached the helper, not that a helper acts on a marker line (only row 11 changed what the helper reported, because it replaced data the helper needed).
- Rows 25 and 27 need a longer run or a skill. Row 13 was observed only, not rewritten.
- `tool.describe` has no helper tag, so it cannot be applied to one helper alone.
