#!/bin/sh
# Usage: WAYS_MODE=Z|RD|AT|HK|DS|CX|CP WAYS_TARGET=main|helper sh run-ways-order.sh -> one headless run, fresh scratch folder.
# main: the main agent does the 3-file task itself. helper: it delegates the same task to ONE helper.
# Prints the answer, the mod log and how many report_progress calls the TARGET made (and whether the first came after the order).
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export WAYS_LOG="$W/ways.log"; export WAYS_MODE="${WAYS_MODE:-Z}"; export WAYS_TARGET="${WAYS_TARGET:-main}"
TASK="create the folder work/, write work/a.txt containing 'alpha' in one call, write work/b.txt containing 'beta' in a separate call, write work/c.txt containing 'gamma' in a separate call, then read each file back in its own call, and report the three contents."
if [ "$WAYS_TARGET" = helper ]; then P="Use the Agent tool to delegate this to ONE helper agent. The helper must do it with one tool call per step, never combining steps: $TASK After the helper reports, give me one sentence."
else P="Do this yourself. Do not use the Agent tool. Use the Write tool to write each file and the Read tool to read each back. One tool call per step, never combining steps: $TASK After that, give me one sentence."; fi
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/ways-order-mod" "$P" < /dev/null > "$W/answer.txt" 2>&1
if [ "$WAYS_TARGET" = helper ]; then T='helper:'; else T=main; fi
echo "== scratch: $W"; echo "== answer"; cat "$W/answer.txt"; echo "== mod log"; cat "$WAYS_LOG"
echo "== report_progress calls by $WAYS_TARGET: $(grep -c "REPORT-PROGRESS-CALL $T" "$WAYS_LOG")"
echo "== first call after the order: $(grep -m1 "REPORT-PROGRESS-CALL $T" "$WAYS_LOG" | grep -o 'after-order=[^ ]*' || echo none)"
echo "== writes by $WAYS_TARGET: $(grep -c "CALL $T.* tool=Write" "$WAYS_LOG")"
