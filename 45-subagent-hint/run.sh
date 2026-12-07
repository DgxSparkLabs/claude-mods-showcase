#!/bin/sh
# Usage: sh run.sh N   -> one headless run in a fresh scratch folder; prints the mod log and the transcript proof.
D="$(cd "$(dirname "$0")" && pwd)"; W="$(mktemp -d)"; cd "$W" || exit 1
export HINTER_LOG="$W/hinter.log"
claude -p --model haiku --dangerously-skip-permissions --plugin-dir "$D/mod" "Use the Agent tool to delegate this to ONE helper agent. The helper must do it with one tool call per step, never combining steps: create the folder work/, write work/a.txt containing 'alpha' in one call, write work/b.txt containing 'beta' in a separate call, write work/c.txt containing 'gamma' in a separate call, then read each file back in its own call, and report the three contents. After the helper reports, give me one sentence." > "$W/answer.txt" 2>&1
echo "== scratch: $W"; echo "== answer"; cat "$W/answer.txt"; echo "== mod log"; cat "$HINTER_LOG"
echo "== hint text found in transcripts of this run (count per file)"
grep -rlF "Input from the mod: if you reach a milestone" ~/.claude/projects/*"$(echo "$W" | tr '/.' '--')"* 2>/dev/null | while read -r f; do echo "$f: $(grep -cF 'Input from the mod: if you reach a milestone' "$f")"; done
