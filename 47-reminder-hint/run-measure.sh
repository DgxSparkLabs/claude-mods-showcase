#!/bin/sh
# Usage: TASK=long|tools sh run-measure.sh -> one headless run (claude -p), mod only logs (REMINDER_HINT=0). Prints the log and the number of notes (prompt.attachment fires) before each model request.
# long: one long answer, no tool call. tools: the three-file task, one tool call per step.
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export REMINDER_LOG="$W/reminder.log" REMINDER_HINT="${REMINDER_HINT:-0}"
if [ "${TASK:-long}" = long ]; then P="Do not use any tool. Write a numbered list of 40 short facts about the sea, one line each, then a two-sentence summary."
else P="Do this yourself. Do not use the Agent tool. One tool call per step: create folder work/, write work/a.txt containing 'alpha' with Write, then work/b.txt containing 'beta' with a separate Write, then work/c.txt containing 'gamma' with a separate Write, then Read each back, then one sentence."; fi
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/mod" "$P" < /dev/null > "$W/answer.txt" 2>&1
echo "== log"; cat "$REMINDER_LOG"
echo "== notes (prompt.attachment fires) before each model request"
awk '/FIRE prompt.attachment/{c++} /STEP/{print "request " $4 ": " c+0 " notes"; c=0}' "$REMINDER_LOG"
echo "== model requests: $(grep -c STEP "$REMINDER_LOG")"
echo "== report_progress calls by the agent: $(grep -c "AGENT CALLED" "$REMINDER_LOG")"
