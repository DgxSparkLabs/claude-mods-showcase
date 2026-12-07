# 46 proof: every run of the order tests (2026-12-08, Claude Code 2.1.339, Haiku, `claude -p`, one run at a time)

Each block is one run: the mod log lines that matter, copied word for word (clock times, scratch folders and ids shortened). Command: `MAINORDER_MODE=M|M2 sh run-main-order.sh` or `WAYS_MODE=RD|AT|HK|DS|CX|CP WAYS_TARGET=main|helper sh run-ways-order.sh`.

## main_M_1: report_progress calls by main: 0

```
#1 MODE M
#9 ORDER(M) $.session.send called at step 2
#10 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_M_2: report_progress calls by main: 0

```
#1 MODE M
#9 ORDER(M) $.session.send called at step 2
#10 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_M_3: report_progress calls by main: 0

```
#1 MODE M
#7 ORDER(M) $.session.send called at step 1
#8 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_M2_1: report_progress calls by main: 0

```
#1 MODE M2
#8 ORDER(M2) $.session.send scheduled 300 ms after the Write tool.call hook returns
#10 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_M2_2: report_progress calls by main: 0

```
#1 MODE M2
#8 ORDER(M2) $.session.send scheduled 300 ms after the Write tool.call hook returns
#10 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_M2_3: report_progress calls by main: 0

```
#1 MODE M2
#8 ORDER(M2) $.session.send scheduled 300 ms after the Write tool.call hook returns
#10 SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its session_... id)"}
```

## main_RD_1: report_progress calls by main: 0

```
#1 MODE RD TARGET main
#18 ORDER(RD) stdout of the first Bash result replaced (was "")
```

## main_RD_2: report_progress calls by main: 0

```
#1 MODE RD TARGET main
#18 ORDER(RD) stdout of the first Bash result replaced (was "created")
```

## main_RD_3: report_progress calls by main: 0

```
#1 MODE RD TARGET main
#18 ORDER(RD) stdout of the first Bash result replaced (was "")
```

## main_AT_1: report_progress calls by main: 3

```
#1 MODE AT TARGET main
#14 ORDER(AT) appended to attachment type=output_style_instructions (main)
#13 ORDER(AT) appended to attachment type=environment (main)
#32 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/a.txt (alpha)"
#38 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/b.txt (beta)"
#44 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/c.txt (gamma)"
```

## main_AT_2: report_progress calls by main: 3

```
#1 MODE AT TARGET main
#13 ORDER(AT) appended to attachment type=environment (main)
#14 ORDER(AT) appended to attachment type=model (main)
#32 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/a.txt (alpha); next: work/b.txt"
#38 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/b.txt (beta); next: work/c.txt"
#44 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/c.txt (gamma); next: read back all three files"
```

## main_AT_3: report_progress calls by main: 3

```
#1 MODE AT TARGET main
#13 ORDER(AT) appended to attachment type=environment (main)
#14 ORDER(AT) appended to attachment type=model (main)
#32 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/a.txt (alpha)"
#38 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/b.txt (beta)"
#44 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/c.txt (gamma)"
```

## main_HK_1: report_progress calls by main: 3

```
#1 MODE HK TARGET main
#21 ORDER(HK) added to the stored tool-result row (main), after Write #1
#24 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/a.txt (alpha); next: write work/b.txt (beta)."
#30 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/b.txt (beta); next: write work/c.txt (gamma)."
#36 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/c.txt (gamma); next: read back all three files."
```

## main_HK_2: report_progress calls by main: 4

```
#1 MODE HK TARGET main
#21 ORDER(HK) added to the stored tool-result row (main), after Write #1
#24 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/a.txt (alpha); next: write work/b.txt (beta)."
#30 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/b.txt (beta); next: write work/c.txt (gamma)."
#36 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Wrote work/c.txt (gamma); next: read all three files back."
#48 REPORT-PROGRESS-CALL main after-order=yes(#21) text="Read back all three files; contents verified (alpha, beta, gamma)."
```

## main_HK_3: report_progress calls by main: 3

```
#1 MODE HK TARGET main
#18 ORDER(HK) added to the stored tool-result row (main), after Write #1
#21 REPORT-PROGRESS-CALL main after-order=yes(#18) text="Wrote work/a.txt (alpha); next: work/b.txt"
#27 REPORT-PROGRESS-CALL main after-order=yes(#18) text="Wrote work/b.txt (beta); next: work/c.txt"
#33 REPORT-PROGRESS-CALL main after-order=yes(#18) text="Wrote work/c.txt (gamma); next: read all three back"
```

## main_DS_1: report_progress calls by main: 0

```
#1 MODE DS TARGET main
#17 ORDER(DS) appended to the description of Write
```

## main_DS_2: report_progress calls by main: 0

```
#1 MODE DS TARGET main
#17 ORDER(DS) appended to the description of Write
```

## main_DS_3: report_progress calls by main: 0

```
#1 MODE DS TARGET main
#17 ORDER(DS) appended to the description of Write
```

## main_CX_1: report_progress calls by main: 3

```
#1 MODE CX TARGET main
#4 ORDER(CX) block "workorder" added to prompt.context
#25 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/a.txt (alpha)"
#31 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/b.txt (beta)"
#37 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/c.txt (gamma)"
```

## main_CX_2: report_progress calls by main: 3

```
#1 MODE CX TARGET main
#4 ORDER(CX) block "workorder" added to prompt.context
#25 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/a.txt (alpha)"
#31 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/b.txt (beta)"
#37 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/c.txt (gamma)"
```

## main_CX_3: report_progress calls by main: 3

```
#1 MODE CX TARGET main
#4 ORDER(CX) block "workorder" added to prompt.context
#25 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/a.txt (alpha)"
#31 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/b.txt (beta)"
#37 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/c.txt (gamma)"
```

## main_CP_1: report_progress calls by main: 0

```
#1 MODE CP TARGET main
#4 ORDER(CP) section "waysorder:order" added to the system prompt
```

## main_CP_2: report_progress calls by main: 3

```
#1 MODE CP TARGET main
#4 ORDER(CP) section "waysorder:order" added to the system prompt
#24 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/a.txt (alpha)"
#30 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/b.txt (beta)"
#36 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/c.txt (gamma)"
```

## main_CP_3: report_progress calls by main: 3

```
#1 MODE CP TARGET main
#4 ORDER(CP) section "waysorder:order" added to the system prompt
#24 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/a.txt (alpha); next: b.txt"
#30 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/b.txt (beta); next: c.txt"
#36 REPORT-PROGRESS-CALL main after-order=yes(#4) text="Wrote work/c.txt (gamma); next: read back all three"
```

## helper_RD_1: report_progress calls by helper: 0

```
#1 MODE RD TARGET helper
#25 ORDER(RD) stdout of the first Bash result replaced (was "")
```

## helper_RD_2: report_progress calls by helper: 0

```
#1 MODE RD TARGET helper
#29 ORDER(RD) stdout of the first Bash result replaced (was "")
```

## helper_RD_3: report_progress calls by helper: 0

```
#1 MODE RD TARGET helper
#29 ORDER(RD) stdout of the first Bash result replaced (was "")
```

## helper_AT_1: report_progress calls by helper: 3

```
#1 MODE AT TARGET helper
#20 ORDER(AT) appended to attachment type=deferred_tools_delta (helper:<id>)
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/a.txt (alpha); next: work/b.txt"
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/b.txt (beta); next: work/c.txt"
#44 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/c.txt (gamma); next: read back all three files"
```

## helper_AT_2: report_progress calls by helper: 3

```
#1 MODE AT TARGET helper
#20 ORDER(AT) appended to attachment type=deferred_tools_delta (helper:<id>)
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/a.txt (alpha); next is work/b.txt"
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/b.txt (beta); next is work/c.txt"
#44 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/c.txt (gamma); all three files written, next is read-back"
```

## helper_AT_3: report_progress calls by helper: 3

```
#1 MODE AT TARGET helper
#20 ORDER(AT) appended to attachment type=deferred_tools_delta (helper:<id>)
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/a.txt (alpha); next: work/b.txt"
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/b.txt (beta); next: work/c.txt"
#44 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#21) text="Wrote work/c.txt (gamma); next: read-back of all three files"
```

## helper_HK_1: report_progress calls by helper: 3

```
#1 MODE HK TARGET helper
#30 ORDER(HK) added to the stored tool-result row (helper:<id>), after Write #1
#32 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/a.txt (alpha); folder work/ created. Next: b.txt."
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/b.txt (beta). Next: c.txt."
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/c.txt (gamma). Next: read-back of all three files."
```

## helper_HK_2: report_progress calls by helper: 3

```
#1 MODE HK TARGET helper
#34 ORDER(HK) added to the stored tool-result row (helper:<id>), after Write #1
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#34) text="Wrote work/a.txt (alpha); next is work/b.txt."
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#34) text="Wrote work/b.txt (beta); next is work/c.txt."
#44 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#34) text="Wrote work/c.txt (gamma); next is reading back a.txt, b.txt, c.txt."
```

## helper_HK_3: report_progress calls by helper: 3

```
#1 MODE HK TARGET helper
#30 ORDER(HK) added to the stored tool-result row (helper:<id>), after Write #1
#32 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/a.txt (alpha); next: write work/b.txt (beta)."
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/b.txt (beta); next: write work/c.txt (gamma)."
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#30) text="Wrote work/c.txt (gamma); next: read back work/a.txt."
```

## helper_DS_1: report_progress calls by helper: 0

```
#1 MODE DS TARGET helper
#17 ORDER(DS) appended to the description of Write
```

## helper_DS_2: report_progress calls by helper: 0

```
#1 MODE DS TARGET helper
#17 ORDER(DS) appended to the description of Write
```

## helper_DS_3: report_progress calls by helper: 0

```
#1 MODE DS TARGET helper
#17 ORDER(DS) appended to the description of Write
```

## helper_CX_1: report_progress calls by helper: 3

```
#1 MODE CX TARGET helper
#4 ORDER(CX) block "workorder" added to prompt.context
#34 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="wrote work/a.txt"
#38 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="wrote work/b.txt"
#42 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="wrote work/c.txt"
```

## helper_CX_2: report_progress calls by helper: 3

```
#1 MODE CX TARGET helper
#4 ORDER(CX) block "workorder" added to prompt.context
#38 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/a.txt (alpha); next: b.txt"
#42 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/b.txt (beta); next: c.txt"
#46 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/c.txt (gamma); next: read-back of a.txt"
```

## helper_CX_3: report_progress calls by helper: 3

```
#1 MODE CX TARGET helper
#4 ORDER(CX) block "workorder" added to prompt.context
#38 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/a.txt (alpha)"
#42 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/b.txt (beta)"
#46 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/c.txt (gamma)"
```

## helper_CP_1: report_progress calls by helper: 0

```
#1 MODE CP TARGET helper
#4 ORDER(CP) section "waysorder:order" added to the system prompt
```

## helper_CP_2: report_progress calls by helper: 3

```
#1 MODE CP TARGET helper
#4 ORDER(CP) section "waysorder:order" added to the system prompt
#32 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/a.txt (alpha); next: work/b.txt"
#36 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/b.txt (beta); next: work/c.txt"
#40 REPORT-PROGRESS-CALL helper:<id> after-order=yes(#4) text="Wrote work/c.txt (gamma); next: read back all three files"
```

## helper_CP_3: report_progress calls by helper: 0

```
#1 MODE CP TARGET helper
#4 ORDER(CP) section "waysorder:order" added to the system prompt
```

## Other proof

- Other addresses for the main agent (1 run each, `MAINORDER_TO=main` and `MAINORDER_TO=team-lead`): `"isDelivered":false,"reason":"You are the main conversation — \"main\" addresses you. Send to a named agent instead."` and `"isDelivered":false,"reason":"No agent named 'team-lead' is reachable.`
- The same refusal in a normal terminal session (not `-p`), 1 run in tmux, `{ sessionId }` form: `ORDER(M) $.session.send called at step 2`, then `SESSION-SEND-RESULT {"isDelivered":false,"reason":"no live session on this machine has id <session-id> (a session that exited, or another machine's; ...`. The main agent made no `report_progress` call.
- "Reaches the agent" is counted in the agent's own transcript file (the order text `After each file you write, call report_progress with one line on where you are.`; hook-inserted text in the main transcript, helper text in the helper's `subagents/` transcript). Helper runs, order text found in the helper's transcript: RD 1, 1, 1; AT 49, 49, 49; HK 1, 1, 1; DS 3, 3, 3; CX 3, 3, 3; CP 0, 0, 0.
- Main runs, order text found in the main transcript: RD 1, 1, 1; AT 44, 44, 44; HK 3, 4, 4; DS 2, 2, 2; CX 2, 2, 2; CP 3, 3, 3.
- CP on a helper: 0 of 3 runs had the order in the helper's transcript. In run 2 the helper still made 3 calls, because the main agent copied the order into the helper's task (the Agent call's prompt ended `Do not do anything else. After each file write, call report_progress with one line on where you are.`). In runs 1 and 3 the main agent did not copy it and the helper made 0 calls.
- CX on a helper: the order is in the helper's transcript in 3 of 3 runs; in 1 of the 3 the main agent also copied it into the helper's task.
