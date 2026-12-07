# 45 Subagent hint: "The mod gives the helper a line of input"

[← All demos](../README.md#demos)

A mod reaches helper agents (sub-agents). It sees each step of a helper, tagged with the helper's id, and can add one line of input to the helper's context mid-task. The helper can act on it by itself. The line is a hint, not an order.

Try it: `sh 45-subagent-hint/run.sh`. Results of 3 real runs and a control: [RESULTS.md](RESULTS.md).

Hooks and calls used: `session.start` with `$.tool.register` (the tool `report_progress`), `turn.step` and `tool.call` (log with `agentId`), `$.session.append({ agentId })` (the input line), `tool.run`.
