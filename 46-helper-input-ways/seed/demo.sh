#!/bin/bash
# Same task twice. Only the mod changes. FEATURE = the demo folder (set by record.py).
S=$PWD
Q="Use the Agent tool to delegate this to ONE helper agent. The helper must use the Write tool for each file and then the Read tool to read each back, one tool call per step: write work/a.txt containing 'alpha', work/b.txt containing 'beta', work/c.txt containing 'gamma', read each back, and report the three contents. Wait for the helper to finish (do not run it in the background). After the helper reports, give me one sentence."
T=$(mktemp -d)
run() { mkdir -p $T/$1 && cd $T/$1 && git init -q && claude -p --model haiku --dangerously-skip-permissions "${@:2}" "$Q" > $T/$1.out 2>&1; cd $S; }
hold() { for i in $(seq $1 -1 1); do printf "\r[%s in %2ds] " "$2" $i; sleep 1; done; }
clear
echo "The task: a main agent hands a job to one helper agent."
echo "The helper writes a.txt (alpha), b.txt (beta), c.txt (gamma), reads each back and reports."
echo "We run it twice. Only the mod changes."
echo; echo "=== RUN 1: plain Claude Code, no mod ==="; echo "(running...)"
run r1
echo; python3 $S/show.py $T/r1.out $T/r1
hold 15 "RUN 2 starts"
clear
echo "=== RUN 2: with the mod ==="; echo "(running...)"
export WAYS_MODE=R WAYS_LOG=$T/mod.log; : > $WAYS_LOG
run r2 --plugin-dir "$FEATURE/mod"
echo; python3 $S/show.py $T/r2.out $T/r2 $WAYS_LOG
echo; echo "DEMO-DONE"; hold 25 "recording ends"
