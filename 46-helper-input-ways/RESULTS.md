# 46 Helper input ways: which channels of a mod reach a helper agent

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
| 30 | environment variable (`$.env.set`) | DOES NOT REACH THE HELPER's Bash | `ENV-SET {}` accepted; the helper's own command printed `WAYS_MARKER=` (empty); `MARKER-ENV-30` is not in its transcript |
| 25 | rewrite a skill's text (`skill.prompt`) | CANNOT OBSERVE | the hook never fired: no skill was loaded by main or helper in the run. Needs a task that loads a skill. |
| 27 | what compaction keeps (`session.compact`) | CANNOT OBSERVE | the hook never fired: a short run never compacts, for main or helper |

## What is still a guess

- One run per row; markers prove a row reached the helper, not that a helper acts on a marker line (only row 11 changed what the helper reported, because it replaced data the helper needed).
- Rows 25 and 27 need a longer run or a skill. Row 13 was observed only, not rewritten.
- `tool.describe` has no helper tag, so it cannot be applied to one helper alone.
