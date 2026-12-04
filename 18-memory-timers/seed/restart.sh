#!/bin/sh
# Hidden helper of the recording: after the old Claude Code exits, starts a fresh one in the same tmux window.
W=$(tmux display -p '#S')
D=$(ps -eo args | grep -o -- '--plugin-dir [^ ]*18-memory-timers/mod' | head -1 | cut -d' ' -f2)
tmux set-option -w -t "=$W:0" remain-on-exit on
while [ "$(tmux display -p -t "=$W:0" '#{pane_dead}')" != 1 ]; do sleep 0.5; done
tmux respawn-pane -k -t "=$W:0" "DISABLE_AUTOUPDATER=1 claude --model haiku --plugin-dir $D"
