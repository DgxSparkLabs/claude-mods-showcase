#!/bin/sh
# Usage: MAINORDER_MODE=Z|C|A|P|Q|Q2|S|M|M2 sh run-main-order.sh -> one headless run, MAIN agent only (no helper), fresh scratch folder.
# Prints the answer, the mod log, how many report_progress calls the main agent made, and whether the first came after the order.
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export MAINORDER_LOG="$W/mainorder.log"; export MAINORDER_MODE="${MAINORDER_MODE:-Z}"
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/main-order-mod" "Do this yourself. Do not use the Agent tool. Use the Write tool to write each file and the Read tool to read each back. One tool call per step, never combining steps: create the folder work/, write work/a.txt containing 'alpha' in one call, write work/b.txt containing 'beta' in a separate call, write work/c.txt containing 'gamma' in a separate call, then read each file back in its own call, and report the three contents. After that, give me one sentence." < /dev/null > "$W/answer.txt" 2>&1
echo "== scratch: $W"; echo "== answer"; cat "$W/answer.txt"; echo "== mod log"; cat "$MAINORDER_LOG"
echo "== report_progress calls by main: $(grep -c 'REPORT-PROGRESS-CALL' "$MAINORDER_LOG")"
echo "== first call after the order: $(grep -m1 'REPORT-PROGRESS-CALL' "$MAINORDER_LOG" | grep -o 'after-order=[^ ]*' || echo none)"
echo "== writes by main: $(grep -c 'CALL main tool=Write' "$MAINORDER_LOG")"
echo "== order text found in the main transcript (count): $(grep -rlF 'After each file you write, call report_progress' ~/.claude/projects/*"$(echo "$W" | tr '/.' '--')"* 2>/dev/null | while read -r f; do grep -cF 'After each file you write, call report_progress' "$f"; done | tr '\n' ' ')"
