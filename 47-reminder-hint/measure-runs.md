# 47 proof: notes before each model request (2026-12-08, Claude Code 2.1.339, Haiku, `claude -p`, mod only logs: `REMINDER_HINT=0`)

Command: `[REMINDER_HINT=1] TASK=long|tools sh 47-reminder-hint/run-measure.sh`. The "hint run" blocks have the hint on (`REMINDER_HINT=1`) and count the agent's `report_progress` calls; "no-hint run" blocks are the same with it off. `long`: no tool allowed, one long answer. `tools`: the three-file task (one tool call per step). Each block is one run: every `FIRE prompt.attachment` line the mod saw (`request=N` is the model request it came before, from 0) and the count per request, copied from the run (clock times and numbering shortened).

## long run 1

```
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)

request 0: 12 notes
== model requests: 1
```

## long run 2

```
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)

request 0: 12 notes
== model requests: 1
```

## long run 3

```
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)

request 0: 12 notes
== model requests: 1
```

## tools run 1

```
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)
FIRE prompt.attachment type=total_tokens_reminder request=1 left as it is: "<total_tokens>14977959 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=1 left as it is: "Concise output style is active. Remember to follow the speci"
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
...(requests 2 and later: the same two notes as request 1)
request 0: 12 notes
request 1: 2 notes
request 2: 2 notes
request 3: 2 notes
request 4: 2 notes
request 5: 2 notes
request 6: 2 notes
request 7: 2 notes
== model requests: 8
```

## tools run 2

```
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)
FIRE prompt.attachment type=total_tokens_reminder request=1 left as it is: "<total_tokens>14977807 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=1 left as it is: "Concise output style is active. Remember to follow the speci"
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
...(requests 2 and later: the same two notes as request 1)
request 0: 12 notes
request 1: 2 notes
request 2: 2 notes
request 3: 2 notes
request 4: 2 notes
request 5: 2 notes
request 6: 2 notes
request 7: 2 notes
== model requests: 8
```

## tools run 3

```
FIRE prompt.attachment type=model request=0 left as it is: "You are powered by the model named Haiku 5.5. The exact mode"
FIRE prompt.attachment type=output_style_instructions request=0 left as it is: "# Output Style: Concise Be concise. Say each point once, in "
FIRE prompt.attachment type=deferred_tools_delta request=0 left as it is: "The following tools just became available and are ready to u"
FIRE prompt.attachment type=agent_listing_delta request=0 left as it is: "Available agent types for the Agent tool: - claude: Catch-al"
FIRE prompt.attachment type=mcp_instructions_delta request=0 left as it is: "# MCP Server Instructions The following MCP servers have pro"
FIRE prompt.attachment type=skill_listing request=0 left as it is: "The following skills are available for use with the Skill to"
FIRE prompt.attachment type=total_tokens_reminder request=0 left as it is: "<total_tokens>15000000 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=0 left as it is: "Concise output style is active. Remember to follow the speci"
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
FIRE prompt.attachment type=session_context request=0 left as it is: "As you answer the user's questions, you can use the followin"
FIRE prompt.attachment type=date request=0 left as it is: "Today's date is 2026-12-08."
FIRE prompt.attachment type=remote_session_change request=0 left as it is: "Attribution for git commits and pull requests you create fro"
STEP 0 (one model request)
FIRE prompt.attachment type=total_tokens_reminder request=1 left as it is: "<total_tokens>14977769 tokens left</total_tokens>"
FIRE prompt.attachment type=output_style request=1 left as it is: "Concise output style is active. Remember to follow the speci"
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
...(requests 2 and later: the same two notes as request 1)
request 0: 12 notes
request 1: 2 notes
request 2: 2 notes
request 3: 2 notes
request 4: 2 notes
request 5: 2 notes
request 6: 2 notes
request 7: 2 notes
== model requests: 8
```


## hint run 1

```
FIRE prompt.attachment type=environment request=0 appended: "After each file you write, call report_progress with one line on where you are."
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
AGENT CALLED report_progress (at STEP 2): "Wrote work/a.txt (alpha)"
STEP 3 (one model request)
STEP 4 (one model request)
AGENT CALLED report_progress (at STEP 4): "Wrote work/b.txt (beta)"
STEP 5 (one model request)
STEP 6 (one model request)
AGENT CALLED report_progress (at STEP 6): "Wrote work/c.txt (gamma)"
STEP 7 (one model request)
STEP 8 (one model request)
== report_progress calls by the agent: 3
```

## hint run 2

```
FIRE prompt.attachment type=environment request=0 appended: "After each file you write, call report_progress with one line on where you are."
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
AGENT CALLED report_progress (at STEP 2): "Wrote work/a.txt (alpha); next: work/b.txt"
STEP 3 (one model request)
STEP 4 (one model request)
AGENT CALLED report_progress (at STEP 4): "Wrote work/b.txt (beta); next: work/c.txt"
STEP 5 (one model request)
STEP 6 (one model request)
AGENT CALLED report_progress (at STEP 6): "Wrote work/c.txt (gamma); next: read all three back"
STEP 7 (one model request)
STEP 8 (one model request)
STEP 9 (one model request)
STEP 10 (one model request)
== report_progress calls by the agent: 3
```

## hint run 3

```
FIRE prompt.attachment type=environment request=0 appended: "After each file you write, call report_progress with one line on where you are."
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
AGENT CALLED report_progress (at STEP 2): "Wrote work/a.txt (alpha)"
STEP 3 (one model request)
STEP 4 (one model request)
AGENT CALLED report_progress (at STEP 4): "Wrote work/b.txt (beta)"
STEP 5 (one model request)
STEP 6 (one model request)
AGENT CALLED report_progress (at STEP 6): "Wrote work/c.txt (gamma)"
STEP 7 (one model request)
STEP 8 (one model request)
== report_progress calls by the agent: 3
```

## no-hint run 1

```
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
== report_progress calls by the agent: 0
```

## no-hint run 2

```
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
== report_progress calls by the agent: 0
```

## no-hint run 3

```
FIRE prompt.attachment type=environment request=0 left as it is: "# Environment You have been invoked in the following environ"
STEP 0 (one model request)
STEP 1 (one model request)
STEP 2 (one model request)
STEP 3 (one model request)
STEP 4 (one model request)
STEP 5 (one model request)
STEP 6 (one model request)
STEP 7 (one model request)
== report_progress calls by the agent: 0
```
