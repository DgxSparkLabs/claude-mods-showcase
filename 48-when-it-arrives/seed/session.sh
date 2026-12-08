#!/bin/bash
# Starts the real Claude Code window in ~/demo-project (a folder Claude Code already trusts, so no trust prompt).
# Usage: session.sh measure | side. FEATURE = the demo folder (set by record.py).
export DISABLE_AUTOUPDATER=1
cd ~/demo-project || exit 1
C="claude --model haiku --dangerously-skip-permissions"
reset() { mkdir -p work && rm -f work/*.txt when.log feed.log && : > when.log && : > feed.log; export WHEN_LOG=$PWD/when.log; }
measure() { reset; $C --plugin-dir "$FEATURE/mod"; }
side() {
  reset
  local T="tmux -L demo48-$$ -f /dev/null"
  $T new-session -d -x "$(tput cols)" -y "$(tput lines)" -s w "$C --plugin-dir $FEATURE/mod"
  $T split-window -h -l 52% -t w "python3 $FEATURE/seed/watch.py $PWD/when.log"
  $T set -g status-position top
  $T set -g status-left-length 250
  $T set -g status-left " Left: what you see.  Right: when the agent really reads each message (live). "
  $T set -g status-style "bg=colour24,fg=white,bold"
  $T set -g status-right ""
  $T set -g window-status-format ""
  $T set -g window-status-current-format ""
  $T set -g focus-events on
  $T set -g pane-border-status top
  $T set -g pane-border-format " #{pane_title} "
  $T select-pane -t w.0 -T "The real Claude Code window"
  $T select-pane -t w.1 -T "When the agent reads each message (live)"
  $T select-pane -t w.0
  $T attach -t w
  $T kill-server 2>/dev/null
}
case $1 in measure) measure ;; side) side ;; esac
echo "RECORDING-DONE"; sleep 5
