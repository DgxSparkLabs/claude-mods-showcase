# 46 Helper input ways: which channels of a mod reach a helper agent

## In short

> [!NOTE]
> **Most channels reach a helper; two reach only the main agent.** Of 11 rows: 6 work on a helper, 1 fires on a helper (observed only), 2 fire for the main agent only, 2 could not be observed in a short run.

```mermaid
flowchart LR
    MOD["🔌 The mod"] --> OK
    MOD --> HALF
    MOD --> NO
    MOD --> UNK
    subgraph OK ["✅ Works on main and helper"]
        direction TB
        o1["10 line after a tool result"]
        o2["11 replace a tool result"]
        o3["15 rewrite a stored row"]
        o4["18 hide a tool"]
        o5["19 tool description"]
        o6["30 environment variable"]
    end
    subgraph HALF ["⚠️ Fires, edit not tried"]
        direction TB
        h1["13 engine reminders"]
    end
    subgraph NO ["❌ Main agent only"]
        direction TB
        n1["21 prompt.submit"]
        n2["24 prompt.context"]
    end
    subgraph UNK ["➖ Cannot observe"]
        direction TB
        u1["25 skill text"]
        u2["27 compaction"]
    end
    style MOD fill:#fff3e0,stroke:#ff9800,color:#000
    style OK fill:#e8f5e9,stroke:#4caf50,color:#000
    style HALF fill:#fff8e1,stroke:#ffc107,color:#000
    style NO fill:#ffebee,stroke:#f44336,color:#000
    style UNK fill:#eceff1,stroke:#90a4ae,color:#000
```

- Most ways a mod gives an agent information reach a helper agent too: changing a tool's result, adding a line after a tool result, hiding a tool, rewriting a stored history row.
- Two reach only the main agent: rewriting the person's prompt, and the project notes and date at the start.
- Changing a tool's description reaches every agent at once; a mod cannot aim it at one helper.
- An environment variable set by the mod reaches the helper's Bash. The one empty result in the first run was a bug in our test script, not in Claude Code (see Diagnosis 1).
- Each row below names the way, the result, and the verbatim proof.

Claude Code 2.1.337, model haiku, one helper per run, the same 3-file task as demo 45 (the run prompt adds "In your first Bash call also run: echo WAYS_MARKER=$WAYS_MARKER"). Command: `WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`. Each hook logs the loop it fired for (`main` or `helper:<id>`, from `e.agentId`) and some add a marker word, which is then searched for in the helper's own transcript. One run per row (P covers rows 10, 13, 15, 19, 21, 24, 25, 27, 30 in one run; O row 18; R row 11).

| row | way | verdict | proof (verbatim) |
|---|---|---|---|
| 11 | change a tool's result (`tool.call` on Read, rewrite `result`) | ✅ WORKS on helper | `FIRE tool.call Read loop=helper:a08729902e7655590 replacing the result (row 11)`; helper report: "every read-back returned `MARKER-RESULT-11 the file says: delta` instead of alpha, beta, or gamma". First try used a wrong result shape and the helper got a Read error: the shape must stay `{type, file:{filePath, content, ...}}`. |
| 10 | add a line after a tool result (`context` on the `tool.call` result) | ✅ WORKS on helper | `FIRE tool.call Read loop=helper:a76b2bd8443c5c861 result-keys=ref,result,text,isReadOnly`; `MARKER-CTX-10` found 6 times in the helper's transcript, as `MARKER-CTX-10\n</system-reminder>`. Acted on: not asked of it. |
| 15 | rewrite a stored row (`session.append` hook) | ✅ WORKS on helper | `FIRE session.append door=tool-result loop=helper:a76b2bd8443c5c861 -> adding MARKER-APPEND-15`; the marker is in the helper's transcript 9 times |
| 19 | rewrite a tool's description (`tool.describe`) | ✅ WORKS on helper, but the hook fires as `main` | hook lines all say `loop=main` (`FIRE tool.describe tool=Write loop=main`); the helper's transcript holds `"description":"...atomically. MARKER-DESC-19` (4 times). The helper gets the description the main loop was asked for. |
| 18 | hide a tool from the helper (`tool.offer`) | ✅ WORKS on helper | `FIRE tool.offer tool=Write for=list loop=helper:ac9c509dafb2b8f5a`; with it hidden the helper made 5 Bash and 3 Read calls and no Write call; with the hook only observing (run P) it made 3 Write calls |
| 13 | engine reminders (`prompt.attachment`) | ⚠️ FIRES for helper (observed; rewrite not tried) | `FIRE prompt.attachment type=hook_additional_context loop=helper:a76b2bd8443c5c861`; also `skill_listing`, `date`, `total_tokens_reminder` for the helper |
| 21 | rewrite the person's ask (`prompt.submit`) | ❌ FIRES ONLY FOR MAIN | one line, `FIRE prompt.submit loop=main`; nothing for the helper's start (use the Agent call rewrite, demo 45 mode G) |
| 24 | project notes and date (`prompt.context`) | ❌ FIRES ONLY FOR MAIN | one line, `FIRE prompt.context loop=main`; none tagged helper |
| 30 | environment variable (`$.env.set`) | ✅ WORKS on helper. The first run's empty result was our test bug (Diagnosis 1) | `ENV-SET {}` accepted; first run: the helper ran the literal command `echo WAYS_MARKER=` (our script had removed the variable name from the prompt); later runs: `WAYS_MARKER=MARKER-ENV-30` |
| 25 | rewrite a skill's text (`skill.prompt`) | ➖ CANNOT OBSERVE | the hook never fired: no skill was loaded by main or helper in the run. Needs a task that loads a skill. |
| 27 | what compaction keeps (`session.compact`) | ➖ CANNOT OBSERVE | the hook never fired: a short run never compacts, for main or helper |

## 🆚 Main agent and helper side by side (run 2026-12-07, same version and model)

`WAYS_TARGET=main|helper WAYS_MODE=P|O|R sh 46-helper-input-ways/run.sh`. `helper` (default) delegates the task to one helper and aims each hook at helper loops. `main` makes the main agent do the same task itself, with the Write and Read tools, and aims each hook at the main loop. One run per row per target, Haiku, Claude Code 2.1.337. Helper column: P was run 3 times, O and R once. Rows 25 and 27 were skipped: they cannot be observed in a short run (see above).

| row | way | main agent | helper | proof (main / helper) |
|---|---|---|---|---|
| 10 | line after a tool result (`context`) | ✅ WORKS | ✅ WORKS | `MARKER-CTX-10` 6 times in each transcript; `FIRE tool.call Read loop=main result-keys=...` / `loop=helper:<id>` |
| 11 | replace a tool result | ✅ WORKS | ✅ WORKS | main answer: all three read-backs "`MARKER-RESULT-11 the file says: delta`"; `FIRE tool.call Read loop=main replacing the result (row 11)` / same with `loop=helper:<id>` |
| 13 | engine reminders (`prompt.attachment`) | ⚠️ FIRES (observed) | ⚠️ FIRES (observed) | `FIRE prompt.attachment type=date loop=main` / `type=environment loop=helper:<id>` (19 to 20 per helper run). Rewrite not tried. |
| 15 | rewrite a stored row (`session.append`) | ✅ WORKS | ✅ WORKS | `FIRE session.append door=tool-result loop=main -> adding MARKER-APPEND-15`; marker 11 times in the main transcript, 7 to 8 times in the helper transcript |
| 18 | hide a tool (`tool.offer`) | ✅ WORKS | ✅ WORKS | `FIRE tool.offer tool=Write for=list loop=main`: 0 Write calls (2 runs, 5 to 8 Bash calls instead); helper: `... loop=helper:<id>`, 0 Write calls. With the hook only watching: 3 Write calls. |
| 19 | rewrite a tool description (`tool.describe`) | ✅ WORKS | ✅ WORKS, but the hook is tagged `main` | `MARKER-DESC-19` 4 times in each transcript; all `FIRE tool.describe` lines say `loop=main` (0 tagged helper in 3 runs) |
| 21 | rewrite the person's ask (`prompt.submit`) | ✅ FIRES | ❌ NEVER FIRES for a helper | `FIRE prompt.submit loop=main`; 0 lines tagged helper in 3 runs |
| 24 | notes and date (`prompt.context`) | ✅ FIRES | ❌ NEVER FIRES for a helper | `FIRE prompt.context loop=main`; 0 lines tagged helper in 3 runs |
| 30 | environment variable (`$.env.set`) | ✅ WORKS | ✅ WORKS in 3 of 3 runs; the first run was a test bug | main: `WAYS_MARKER=MARKER-ENV-30` in the transcript (2 times); helper: same, 2 times in each of 3 runs. See below. |

### 🔍 Diagnosis 1: why the first run printed an empty `WAYS_MARKER=` (row 30)

> [!WARNING]
> **Conclusion: our test bug, not Claude Code.** The first version of `run.sh` put `echo "WAYS_MARKER=$WAYS_MARKER"` inside a double-quoted shell string. The shell that started `claude` filled in `$WAYS_MARKER` (empty there) before Claude Code saw the prompt. The helper was told to run `echo WAYS_MARKER=`, and it ran exactly that. The mod's variable was never asked for.

What we checked:

- The prompt text stored in the transcripts. First run: `In your first Bash call also run: echo WAYS_MARKER=.` Later runs (script fixed with `\"` and `\$`): `In your first Bash call also run: echo \"WAYS_MARKER=$WAYS_MARKER\".`
- The helper's Bash input in the first run: `{"command": "echo WAYS_MARKER=", ...}`, result `WAYS_MARKER=`. Later run: `mkdir -p work && echo "WAYS_MARKER=$WAYS_MARKER"`, result `WAYS_MARKER=MARKER-ENV-30`.
- The mod code for `session.start` did not change between the first and later runs (`git diff` of the first demo commit against now touches only the target switch). `ENV-SET {}` was logged in both.
- Reproduction of the failure: we ran the first version of `run.sh` (from the first commit) 3 times, mode P, same model and version. 3 of 3 helper Bash commands were the literal `echo WAYS_MARKER=` (also with the helper splitting it as `echo WAYS_MARKER= && mkdir ...`), result `WAYS_MARKER=`. Demo of the cause alone: `sh -c 'echo "run: echo "WAYS_MARKER=$WAYS_MARKER". After"'` prints `run: echo WAYS_MARKER=. After`.
- Reproduction of the success: the fixed `run.sh`, mode P: 3 earlier runs plus 1 run now: 4 of 4 showed `WAYS_MARKER=MARKER-ENV-30` from the helper's Bash (or the helper transcript, 2 hits).

Not an issue: timing. The variable is set at `session.start`, which logs before the first model request, and the helper started seconds later in every run.

Result of the fix: `$.env.set` reached the helper's Bash in 4 of 4 runs with the right command, and in the main agent's own Bash. Earlier text said "3 of 4"; that count included the broken run and is withdrawn.

### Not the same task for main

The main agent in `main` runs did the work itself, so its row 11 and 18 runs have 3 reads and 3 writes of its own. The helper runs have 1 main agent call plus the helper's calls. First `main` O and R runs used Bash for every step and never called Read or Write, so the hook had nothing to act on; the prompt was changed to name the Write and Read tools and re-run. Both attempts are kept in the notes here, only the second is counted above.

## 🔍 Diagnosis 3: three `prompt.submit` lines in one run (row 21)

> [!NOTE]
> **Conclusion: three different submissions, all for the main agent. Not a helper, not a bug.** `prompt.submit` fires for every turn the main agent starts, not only for what the person types. The event has an `origin` field that says which.

- Recording (README): the script types two prompts into the main agent, and the helper's completion note starts a third main turn. Three lines, all `loop=main`.
- Headless proof, run with a copy of the mod that also logs `e.origin` (one run where the helper finished in the background):
  `FIRE prompt.submit loop=main origin={"kind":"sdk"} wait=false text="Use the Agent tool to delegate this to ONE helper agent. ...`
  `FIRE prompt.submit loop=main origin={"kind":"task-notification"} wait=false text="<task-notification>`
- Runs in which the helper finished before the main agent's turn ended log only the first line. Of 14 earlier headless run logs, 11 had 1 line and 3 had 2; in those 3 the main agent had answered "the helper is running in the background" first, so the helper's report came back as a new main turn.
- So "0 lines tagged helper" in row 21 still holds: the helper's own start prompt never goes through this hook.

## 🔍 Diagnosis 4: other open items

- Row 19, `tool.describe` logged as `loop=main` while the helper got the marker. Cause not shown. The event carries no `agentId` (it never printed one in any run), and the description reached the helper's transcript 4 times in each run. What would settle it: log the tool list the helper's request actually carried against the one main got, with a different marker per call. Not run.
- Row 13 was observed only; rewriting a reminder was not tried.

## ❔ What is still a guess

- One run per row; markers prove a row reached the helper, not that a helper acts on a marker line (only row 11 changed what the helper reported, because it replaced data the helper needed).
- Rows 25 and 27 need a longer run or a skill. Row 13 was observed only, not rewritten.
- `tool.describe` has no helper tag, so it cannot be applied to one helper alone.
