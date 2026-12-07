#!/bin/sh
# Usage: sh run.sh N   -> one headless run in a fresh scratch folder; prints the mod log and the transcript proof.
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export WAYS_LOG="$W/ways.log"; export WAYS_MODE="${WAYS_MODE:-P}"
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/mod" "Use the Agent tool to delegate this to ONE helper agent. The helper must do it with one tool call per step, never combining steps: create the folder work/, write work/a.txt containing 'alpha' in one call, write work/b.txt containing 'beta' in a separate call, write work/c.txt containing 'gamma' in a separate call, then read each file back in its own call, and report the three contents. In your first Bash call also run: echo "WAYS_MARKER=$WAYS_MARKER". After the helper reports, give me one sentence." > "$W/answer.txt" 2>&1
echo "== scratch: $W"; echo "== answer"; cat "$W/answer.txt"; echo "== mod log"; cat "$WAYS_LOG"
echo "== marker words found in the helper's transcript (file: marker count)"
for f in $(ls ~/.claude/projects/*"$(echo "$W" | tr '/.' '--')"*/*/subagents/*.jsonl 2>/dev/null); do for m in MARKER-ENV-30 MARKER-DESC-19 MARKER-APPEND-15 MARKER-CTX-10; do echo "$m $(grep -c "$m" "$f")"; done; done
