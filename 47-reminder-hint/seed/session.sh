#!/bin/bash
# Starts the real Claude Code window in ~/demo-project (a folder Claude Code already trusts, so no trust prompt).
# Usage: session.sh plain | mod | log. FEATURE = the demo folder (set by record.py).
export DISABLE_AUTOUPDATER=1
cd ~/demo-project || exit 1
C="claude --model haiku --dangerously-skip-permissions"
banner() { clear; printf '%s\n' "$@" ""; sleep 6; }
plain() {
  mkdir -p work && rm -f work/*.txt reminder.log
  banner "WITHOUT the mod: plain Claude Code." "" "The task asks for three files. It never mentions progress reports." ""
  $C
}
mod() {
  mkdir -p work && rm -f work/*.txt reminder.log
  banner "WITH the mod." "" "Claude Code adds small notes of its own to what the agent reads (date, model, environment...)." "The mod adds ONE line to the end of one note, the 'environment' note (it tells the model which folder and system it runs on):" "  After each file you write, call report_progress with one line on where you are." "The task below never mentions progress reports. Watch whether the agent follows the note. (The grey tmux line below is from the recording terminal.)"
  REMINDER_LOG=$PWD/reminder.log $C --plugin-dir "$FEATURE/mod"
}
log() {
  banner "1. The mod's own log of this run, in time order (filtered: 2 of the 12 notes, plus the agent's calls)." "FIRE = Claude Code is about to give the agent a note. request=0 and STEP 0 = the first model request of the turn." ""
  grep -E "type=(environment|date)|AGENT CALLED|STEP 0" reminder.log | sort -t'#' -k2 -n | sed -E 's/^[0-9:]+ #[0-9]+ //' | cut -c1-150
  echo; echo "2. The same note, as Claude Code stored it in the conversation:"; echo
  python3 -I "$FEATURE/seed/show_note.py"
  echo; echo "RECORDING-DONE"; sleep 25; exit 0
}
case $1 in plain) plain ;; mod) mod ;; log) log ;; esac
echo "RECORDING-DONE"; sleep 5
