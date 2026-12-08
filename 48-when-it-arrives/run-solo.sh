#!/bin/sh
# Usage: sh run-solo.sh NAME N OUTDIR  -> one headless run (claude -p) where ONLY the way NAME fires, so no other order is in the way.
# Saves OUTDIR/when.log, OUTDIR/main.jsonl and OUTDIR/subagents/ for summarize.py. NAME: append submitNow context attachment hTask hContext hAttachment hAppend hSendLive
F="$(cd "$(dirname "$0")" && pwd)"; NAME="$1"; OUT="$3"; mkdir -p "$OUT"
case "$NAME" in h*) K=helper; [ "$NAME" = hSendLive ] && K=helper_live ;; *) K=main ;; esac
PROMPT="$(python3 -I -c "import json,sys;print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$F/solo-prompts.json" "$K")"
W="$(mktemp -d)"; cd "$W" || exit 1
export WHEN_LOG="$OUT/when.log" WHEN_ONLY="$NAME"; : > "$WHEN_LOG"
SID="$(python3 -I -c 'import uuid;print(uuid.uuid4())')"
claude -p --model haiku --dangerously-skip-permissions --session-id "$SID" --plugin-dir "$F/mod" "$PROMPT" < /dev/null > "$OUT/answer.txt" 2>&1
P="$HOME/.claude/projects/$(echo "$W" | tr '/.' '--')"
cp "$P/$SID.jsonl" "$OUT/main.jsonl"
[ -d "$P/$SID/subagents" ] && mkdir -p "$OUT/subagents" && cp "$P/$SID"/subagents/*.jsonl "$OUT/subagents/"
echo "saved $OUT"
