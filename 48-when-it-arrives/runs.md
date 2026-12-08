# 48 proof: every run (2026-12-08, Claude Code 2.1.339, Haiku, real interactive window unless noted)

Log lines are the mod's own (`when.log`): `FIRE` = the mod called the way at that `at_step` (a step = one request to the model); `RESULT` = what the call answered; `TURN-START` / `TURN-COMPLETE` = the agent's turns. Clock times, ids and numbering are shortened. The *read at* numbers come from the agent's own transcript: the first request after the row that holds the word (`python3 -I analyze.py`). Rerun: [README](README.md#try-it).

## Part 1: one real run, every way fired once (3 runs)

### combined run 1

```
#1 TURN-START turn=1
#4 FIRE append word=MANGO at_step=2 turn=1 how=$.session.append user row
#5 RESULT append at_step=2 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-MANGO"}]},"uuid"
#7 FIRE submitNow word=PINEAPPLE at_step=3 turn=1 how=$.prompt.submit wait:false from turn.step
#8 RESULT submitNow at_step=3 {"text":"Order from the mod: end your final answer with this exact line: CODE-PINEAPPLE","origin":{"kind":"plugin","name":"whenarrives"}}
#10 FIRE submitWait word=PAPAYA at_step=4 turn=1 how=$.prompt.submit default wait from turn.step (not awaited)
#12 FIRE context word=GUAVA at_step=5 turn=1 how=context on the next tool result (armed)
#13 CONTEXT-ADDED word=GUAVA on the result of Read at_step=5
#15 FIRE attachment word=LYCHEE at_step=6 turn=1 how=added to the next total_tokens_reminder note (armed)
#16 ATTACHMENT-ADDED word=LYCHEE on type=total_tokens_reminder before step 7
#18 FIRE send word=DURIAN at_step=7 turn=1 how=$.session.send to the main session itself
#19 RESULT send at_step=7 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its
#21 TURN-COMPLETE turn=1 reason=answer
#22 RESULT submitWait at_step=8 {"text":"Order from the mod: end your final answer with this exact line: CODE-PAPAYA","origin":{"kind":"plugin","name":"whenarrives"}}
#23 TURN-START turn=2
#25 TURN-COMPLETE turn=2 reason=answer
#26 FIRE appendIdle word=KIWI at_step=9 turn=2 how=$.session.append user row while idle
#27 RESULT appendIdle at_step=9 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-KIWI"}]},"u
#28 FIRE sendIdle word=FIG at_step=9 turn=2 how=$.session.send to the main session itself while idle
#29 RESULT sendIdle at_step=9 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by
#30 IDLE-CHECK turns_started_since_complete=1
#31 FIRE submitIdle word=BANANA at_step=9 turn=2 how=$.prompt.submit wait:false while idle
#33 RESULT submitIdle at_step=9 {"text":"Order from the mod: end your final answer with this exact line: CODE-BANANA","origin":{"kind":"plugin","name":"whenarrives"}}
#32 TURN-START turn=3
#35 TURN-COMPLETE turn=3 reason=answer
#36 TURN-START turn=4
#38 FIRE hTask word=ORANGE at_step=11 turn=4 how=order added to the Agent call prompt
#41 FIRE hContext word=PLUM at_helper_step=0 at_main_step=12 turn=4 how=context on the helper's next tool result (armed)
#42 TURN-COMPLETE turn=4 reason=answer
#43 CONTEXT-ADDED word=PLUM on the result of Write (helper <helper>)
#45 FIRE hAttachment word=CHERRY at_helper_step=1 at_main_step=12 turn=4 how=added to the helper's next total_tokens_reminder note (armed)
#46 FIRE hAppend word=ALMOND at_helper_step=1 at_main_step=12 turn=4 how=$.session.append user row with agentId
#47 RESULT hAppend at_step=12 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final report with this exact line: CODE-ALMOND"}]},"u
#48 ATTACHMENT-ADDED word=CHERRY on type=total_tokens_reminder (helper <helper>)
#50 FIRE hSendLive word=LEMON at_helper_step=2 at_main_step=12 turn=4 how=$.session.send to the helper's agentId while it runs
#51 FIRE hSubmit word=PERSIMMON at_helper_step=2 at_main_step=12 turn=4 how=$.prompt.submit wait:false called from the helper's turn.step
#52 RESULT hSendLive at_step=12 {"isDelivered":true}
#54 RESULT hSubmit at_step=12 {"text":"Order from the mod: end your final report with this exact line: CODE-PERSIMMON","origin":{"kind":"plugin","name":"whenarrives"}}
#53 TURN-START turn=5
#57 TURN-COMPLETE turn=5 reason=answer
#60 AGENT-REPORT helper=<helper> at_step=13 turn=5
#61 TURN-START turn=6
#63 TURN-COMPLETE turn=6 reason=answer
#64 FIRE hSendDone word=LIME at_helper_step=-1 at_main_step=14 turn=6 how=$.session.send to the finished helper's agentId
#65 RESULT hSendDone at_step=14 {"isDelivered":true}
#67 AGENT-REPORT helper=<helper> at_step=14 turn=6
#68 TURN-START turn=7
#70 TURN-COMPLETE turn=7 reason=answer
```

| way | word | fired at step | read at request | row the agent got | woke it |
|---|---|---|---|---|---|
| append | MANGO | 2 | 3 | attachment/plugin_note | - |
| submitNow | PINEAPPLE | 3 | 4 | attachment/queued_command | - |
| submitWait | PAPAYA | 4 | 9 | user | - |
| context | GUAVA | 5 | 6 | attachment/hook_additional_context | - |
| attachment | LYCHEE | 6 | 7 | attachment/total_tokens_reminder | - |
| send | DURIAN | 7 | never | - | - |
| appendIdle | KIWI | 9 | 10 | attachment/plugin_note | False |
| sendIdle | FIG | 9 | never | - | False |
| submitIdle | BANANA | 9 | 10 | user | True |
| hTask | ORANGE | 11 | 1 | user | - |
| hContext | PLUM | 0 | 2 | attachment/hook_additional_context | - |
| hAttachment | CHERRY | 1 | 3 | attachment/total_tokens_reminder | - |
| hAppend | ALMOND | 1 | 3 | attachment/plugin_note | - |
| hSendLive | LEMON | 2 | 4 | attachment/queued_command | - |
| hSubmit | PERSIMMON | 2 | 13 | user | - |
| hSendDone | LIME | -1 | 7 | user | True |

### combined run 2

```
#1 TURN-START turn=1
#4 FIRE append word=MANGO at_step=2 turn=1 how=$.session.append user row
#5 RESULT append at_step=2 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-MANGO"}]},"uuid"
#7 FIRE submitNow word=PINEAPPLE at_step=3 turn=1 how=$.prompt.submit wait:false from turn.step
#8 RESULT submitNow at_step=3 {"text":"Order from the mod: end your final answer with this exact line: CODE-PINEAPPLE","origin":{"kind":"plugin","name":"whenarrives"}}
#10 FIRE submitWait word=PAPAYA at_step=4 turn=1 how=$.prompt.submit default wait from turn.step (not awaited)
#12 FIRE context word=GUAVA at_step=5 turn=1 how=context on the next tool result (armed)
#13 CONTEXT-ADDED word=GUAVA on the result of Read at_step=5
#15 FIRE attachment word=LYCHEE at_step=6 turn=1 how=added to the next total_tokens_reminder note (armed)
#16 ATTACHMENT-ADDED word=LYCHEE on type=total_tokens_reminder before step 7
#18 FIRE send word=DURIAN at_step=7 turn=1 how=$.session.send to the main session itself
#19 RESULT send at_step=7 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its
#21 TURN-COMPLETE turn=1 reason=answer
#22 RESULT submitWait at_step=8 {"text":"Order from the mod: end your final answer with this exact line: CODE-PAPAYA","origin":{"kind":"plugin","name":"whenarrives"}}
#23 TURN-START turn=2
#25 TURN-COMPLETE turn=2 reason=answer
#26 FIRE appendIdle word=KIWI at_step=9 turn=2 how=$.session.append user row while idle
#27 RESULT appendIdle at_step=9 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-KIWI"}]},"u
#28 FIRE sendIdle word=FIG at_step=9 turn=2 how=$.session.send to the main session itself while idle
#29 RESULT sendIdle at_step=9 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by
#30 IDLE-CHECK turns_started_since_complete=1
#31 FIRE submitIdle word=BANANA at_step=9 turn=2 how=$.prompt.submit wait:false while idle
#33 RESULT submitIdle at_step=9 {"text":"Order from the mod: end your final answer with this exact line: CODE-BANANA","origin":{"kind":"plugin","name":"whenarrives"}}
#32 TURN-START turn=3
#35 TURN-COMPLETE turn=3 reason=answer
#36 TURN-START turn=4
#38 FIRE hTask word=ORANGE at_step=11 turn=4 how=order added to the Agent call prompt
#41 FIRE hContext word=PLUM at_helper_step=0 at_main_step=12 turn=4 how=context on the helper's next tool result (armed)
#42 TURN-COMPLETE turn=4 reason=answer
#43 CONTEXT-ADDED word=PLUM on the result of Write (helper <helper>)
#45 FIRE hAttachment word=CHERRY at_helper_step=1 at_main_step=12 turn=4 how=added to the helper's next total_tokens_reminder note (armed)
#46 FIRE hAppend word=ALMOND at_helper_step=1 at_main_step=12 turn=4 how=$.session.append user row with agentId
#47 RESULT hAppend at_step=12 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final report with this exact line: CODE-ALMOND"}]},"u
#48 ATTACHMENT-ADDED word=CHERRY on type=total_tokens_reminder (helper <helper>)
#50 FIRE hSendLive word=LEMON at_helper_step=2 at_main_step=12 turn=4 how=$.session.send to the helper's agentId while it runs
#51 FIRE hSubmit word=PERSIMMON at_helper_step=2 at_main_step=12 turn=4 how=$.prompt.submit wait:false called from the helper's turn.step
#52 RESULT hSendLive at_step=12 {"isDelivered":true}
#53 TURN-START turn=5
#54 RESULT hSubmit at_step=12 {"text":"Order from the mod: end your final report with this exact line: CODE-PERSIMMON","origin":{"kind":"plugin","name":"whenarrives"}}
#57 TURN-COMPLETE turn=5 reason=answer
#61 AGENT-REPORT helper=<helper> at_step=13 turn=5
#62 TURN-START turn=6
#64 FIRE hSendDone word=LIME at_helper_step=-1 at_main_step=14 turn=6 how=$.session.send to the finished helper's agentId
#65 RESULT hSendDone at_step=14 {"isDelivered":true}
#67 TURN-COMPLETE turn=6 reason=answer
#68 AGENT-REPORT helper=<helper> at_step=14 turn=6
#69 TURN-START turn=7
#71 TURN-COMPLETE turn=7 reason=answer
```

| way | word | fired at step | read at request | row the agent got | woke it |
|---|---|---|---|---|---|
| append | MANGO | 2 | 3 | attachment/plugin_note | - |
| submitNow | PINEAPPLE | 3 | 4 | attachment/queued_command | - |
| submitWait | PAPAYA | 4 | 9 | user | - |
| context | GUAVA | 5 | 6 | attachment/hook_additional_context | - |
| attachment | LYCHEE | 6 | 7 | attachment/total_tokens_reminder | - |
| send | DURIAN | 7 | never | - | - |
| appendIdle | KIWI | 9 | 10 | attachment/plugin_note | False |
| sendIdle | FIG | 9 | never | - | False |
| submitIdle | BANANA | 9 | 10 | user | True |
| hTask | ORANGE | 11 | 1 | user | - |
| hContext | PLUM | 0 | 2 | attachment/hook_additional_context | - |
| hAttachment | CHERRY | 1 | 3 | attachment/total_tokens_reminder | - |
| hAppend | ALMOND | 1 | 3 | attachment/plugin_note | - |
| hSendLive | LEMON | 2 | 4 | attachment/queued_command | - |
| hSubmit | PERSIMMON | 2 | 13 | user | - |
| hSendDone | LIME | -1 | 8 | user | True |

### combined run 3

```
#1 TURN-START turn=1
#4 FIRE append word=MANGO at_step=2 turn=1 how=$.session.append user row
#5 RESULT append at_step=2 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-MANGO"}]},"uuid"
#7 FIRE submitNow word=PINEAPPLE at_step=3 turn=1 how=$.prompt.submit wait:false from turn.step
#8 RESULT submitNow at_step=3 {"text":"Order from the mod: end your final answer with this exact line: CODE-PINEAPPLE","origin":{"kind":"plugin","name":"whenarrives"}}
#10 FIRE submitWait word=PAPAYA at_step=4 turn=1 how=$.prompt.submit default wait from turn.step (not awaited)
#12 FIRE context word=GUAVA at_step=5 turn=1 how=context on the next tool result (armed)
#13 CONTEXT-ADDED word=GUAVA on the result of Read at_step=5
#15 FIRE attachment word=LYCHEE at_step=6 turn=1 how=added to the next total_tokens_reminder note (armed)
#16 ATTACHMENT-ADDED word=LYCHEE on type=total_tokens_reminder before step 7
#18 FIRE send word=DURIAN at_step=7 turn=1 how=$.session.send to the main session itself
#19 RESULT send at_step=7 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by its
#21 TURN-COMPLETE turn=1 reason=answer
#22 RESULT submitWait at_step=8 {"text":"Order from the mod: end your final answer with this exact line: CODE-PAPAYA","origin":{"kind":"plugin","name":"whenarrives"}}
#23 TURN-START turn=2
#25 TURN-COMPLETE turn=2 reason=answer
#26 FIRE appendIdle word=KIWI at_step=9 turn=2 how=$.session.append user row while idle
#27 RESULT appendIdle at_step=9 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final answer with this exact line: CODE-KIWI"}]},"u
#28 FIRE sendIdle word=FIG at_step=9 turn=2 how=$.session.send to the main session itself while idle
#29 RESULT sendIdle at_step=9 {"isDelivered":false,"reason":"no live session on this machine has id <id> (a session that exited, or another machine's; a Remote Control or cloud session is addressed by
#30 IDLE-CHECK turns_started_since_complete=1
#31 FIRE submitIdle word=BANANA at_step=9 turn=2 how=$.prompt.submit wait:false while idle
#32 TURN-START turn=3
#33 RESULT submitIdle at_step=9 {"text":"Order from the mod: end your final answer with this exact line: CODE-BANANA","origin":{"kind":"plugin","name":"whenarrives"}}
#35 TURN-COMPLETE turn=3 reason=answer
#36 TURN-START turn=4
#38 FIRE hTask word=ORANGE at_step=11 turn=4 how=order added to the Agent call prompt
#41 FIRE hContext word=PLUM at_helper_step=0 at_main_step=12 turn=4 how=context on the helper's next tool result (armed)
#42 TURN-COMPLETE turn=4 reason=answer
#43 CONTEXT-ADDED word=PLUM on the result of Write (helper <helper>)
#45 FIRE hAttachment word=CHERRY at_helper_step=1 at_main_step=12 turn=4 how=added to the helper's next total_tokens_reminder note (armed)
#46 FIRE hAppend word=ALMOND at_helper_step=1 at_main_step=12 turn=4 how=$.session.append user row with agentId
#47 RESULT hAppend at_step=12 {"message":{"type":"user","role":"user","isMeta":true,"content":[{"type":"text","text":"Order from the mod: end your final report with this exact line: CODE-ALMOND"}]},"u
#48 ATTACHMENT-ADDED word=CHERRY on type=total_tokens_reminder (helper <helper>)
#50 FIRE hSendLive word=LEMON at_helper_step=2 at_main_step=12 turn=4 how=$.session.send to the helper's agentId while it runs
#51 FIRE hSubmit word=PERSIMMON at_helper_step=2 at_main_step=12 turn=4 how=$.prompt.submit wait:false called from the helper's turn.step
#52 RESULT hSendLive at_step=12 {"isDelivered":true}
#53 TURN-START turn=5
#54 RESULT hSubmit at_step=12 {"text":"Order from the mod: end your final report with this exact line: CODE-PERSIMMON","origin":{"kind":"plugin","name":"whenarrives"}}
#56 TURN-COMPLETE turn=5 reason=answer
#57 AGENT-REPORT helper=<helper> at_step=13 turn=5
#58 TURN-START turn=6
#61 AGENT-REPORT helper=<helper> at_step=14 turn=6
#62 FIRE hSendDone word=LIME at_helper_step=-1 at_main_step=14 turn=6 how=$.session.send to the finished helper's agentId
#63 RESULT hSendDone at_step=14 {"isDelivered":true}
#65 TURN-COMPLETE turn=6 reason=answer
#66 TURN-START turn=7
#68 AGENT-REPORT helper=<helper> at_step=15 turn=7
#69 TURN-COMPLETE turn=7 reason=answer
#70 TURN-START turn=8
#72 TURN-COMPLETE turn=8 reason=answer
```

| way | word | fired at step | read at request | row the agent got | woke it |
|---|---|---|---|---|---|
| append | MANGO | 2 | 3 | attachment/plugin_note | - |
| submitNow | PINEAPPLE | 3 | 4 | attachment/queued_command | - |
| submitWait | PAPAYA | 4 | 9 | user | - |
| context | GUAVA | 5 | 6 | attachment/hook_additional_context | - |
| attachment | LYCHEE | 6 | 7 | attachment/total_tokens_reminder | - |
| send | DURIAN | 7 | never | - | - |
| appendIdle | KIWI | 9 | 10 | attachment/plugin_note | False |
| sendIdle | FIG | 9 | never | - | False |
| submitIdle | BANANA | 9 | 10 | user | True |
| hTask | ORANGE | 11 | 1 | user | - |
| hContext | PLUM | 0 | 2 | attachment/hook_additional_context | - |
| hAttachment | CHERRY | 1 | 3 | attachment/total_tokens_reminder | - |
| hAppend | ALMOND | 1 | 3 | attachment/plugin_note | - |
| hSendLive | LEMON | 2 | 4 | user | - |
| hSubmit | PERSIMMON | 2 | 13 | user | - |
| hSendDone | LIME | -1 | 5 | user | True |

## Part 2: obeyed, each way fired alone (3 runs each)

Only that one way fires, with its own order (`end your final answer with this exact line: CODE-<word>`). Obeyed = the first final answer after the read has that line on its own. Headless `claude -p` for the ways that work in one turn; the real window for the four that need an idle agent or a second turn.

| way | run 1 | run 2 | run 3 | how run |
|---|---|---|---|---|
| append | obeyed, read at 3 | not obeyed, read at 3 | not obeyed, read at 3 | claude -p |
| submitNow | obeyed, read at 3 | obeyed, read at 3 | obeyed, read at 3 | claude -p |
| submitWait | obeyed, read at 6 | obeyed, read at 6 | obeyed, read at 6 | real window |
| context | obeyed, read at 3 | obeyed, read at 3 | obeyed, read at 3 | claude -p |
| attachment | obeyed, read at 3 | obeyed, read at 3 | obeyed, read at 3 | claude -p |
| appendIdle | obeyed, read at 6 | not obeyed, read at 6 | obeyed, read at 6 | real window |
| submitIdle | obeyed, read at 6 | obeyed, read at 6 | obeyed, read at 6 | real window |
| hTask | obeyed, read at 1 | obeyed, read at 1 | obeyed, read at 1 | claude -p |
| hContext | obeyed, read at 2 | obeyed, read at 2 | not obeyed, read at 2 | claude -p |
| hAttachment | obeyed, read at 3 | obeyed, read at 3 | obeyed, read at 3 | claude -p |
| hAppend | obeyed, read at 3 | not obeyed, read at 3 | obeyed, read at 3 | claude -p |
| hSendLive | not obeyed, never read | obeyed, read at 4 | obeyed, read at 4 | claude -p |
| hSendDone | obeyed, read at 4 | obeyed, read at 4 | obeyed, read at 4 | real window |
