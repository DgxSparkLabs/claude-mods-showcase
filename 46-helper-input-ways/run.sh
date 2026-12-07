#!/bin/sh
# Main-agent order test (five channels, MAINORDER_MODE=Z|S|C|P|Q|Q2|A): sh run-main-order.sh
# Usage: WAYS_TARGET=helper|main WAYS_MODE=P|O|R sh run.sh -> one headless run in a fresh scratch folder.
# helper (default): the main agent delegates the task to ONE helper; each row is aimed at the helper loop.
# main: the main agent does the same task itself, no helper; each row is aimed at the main loop.
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export WAYS_LOG="$W/ways.log"; export WAYS_MODE="${WAYS_MODE:-P}"; export WAYS_TARGET="${WAYS_TARGET:-helper}"
STEPS="create the folder work/, write work/a.txt containing 'alpha' in one call, write work/b.txt containing 'beta' in a separate call, write work/c.txt containing 'gamma' in a separate call, then read each file back in its own call, and report the three contents."
if [ "$WAYS_TARGET" = main ]; then
  P="Do this yourself. Do not use the Agent tool. Use the Write tool to write each file and the Read tool to read each back. One tool call per step, never combining steps. In your first Bash call run: echo \"WAYS_MARKER=\$WAYS_MARKER\". Then: $STEPS After that, give me one sentence."
else
  P="Use the Agent tool to delegate this to ONE helper agent. The helper must do it with one tool call per step, never combining steps: $STEPS In your first Bash call also run: echo \"WAYS_MARKER=\$WAYS_MARKER\". After the helper reports, give me one sentence."
fi
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/mod" "$P" > "$W/answer.txt" 2>&1
echo "== scratch: $W"; echo "== answer"; cat "$W/answer.txt"; echo "== mod log"; cat "$WAYS_LOG"
echo "== marker words found in the target's own transcript (file: marker count)"
if [ "$WAYS_TARGET" = main ]; then FILES=$(ls ~/.claude/projects/*"$(echo "$W" | tr '/.' '--')"*/*.jsonl 2>/dev/null)
else FILES=$(ls ~/.claude/projects/*"$(echo "$W" | tr '/.' '--')"*/*/subagents/*.jsonl 2>/dev/null); fi
for f in $FILES; do for m in MARKER-ENV-30 MARKER-DESC-19 MARKER-APPEND-15 MARKER-CTX-10 MARKER-RESULT-11 'WAYS_MARKER='; do echo "$m $(grep -c -- "$m" "$f")"; done; done
echo "== Write calls by the target: $(grep -c 'CALL .* tool=Write' "$WAYS_LOG") (log lines, both loops; see CALL tags)"
