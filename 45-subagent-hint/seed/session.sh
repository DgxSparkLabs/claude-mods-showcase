#!/bin/bash
# Starts the real Claude Code window in ~/demo-project (a folder Claude Code already trusts, so no trust prompt).
# Usage: session.sh plain | mod | both. FEATURE = the demo folder (set by record.py).
export DISABLE_AUTOUPDATER=1
cd ~/demo-project && mkdir -p work && rm -f work/*.txt hinter.log
C="claude --model haiku --dangerously-skip-permissions"
banner() { clear; echo "=== $1 ==="; sleep 3; }
plain() { banner "RUN 1: plain Claude Code, no mod"; $C; }
mod() { banner "RUN 2: Claude Code with the mod"; rm -f work/*.txt; HINTER_MODE=G HINTER_LOG=$PWD/hinter.log $C --plugin-dir "$FEATURE/mod"; }
case $1 in plain) plain ;; mod) mod ;; both) plain; mod ;; esac
echo "RECORDING-DONE"; sleep 5
