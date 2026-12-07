#!/bin/bash
# Same task twice. Only the mod changes. FEATURE = the demo folder (set by record.py).
S=$PWD
Q="Use the Agent tool to delegate this to ONE helper agent: write work/a.txt containing 'alpha', work/b.txt containing 'beta' and work/c.txt containing 'gamma', one file per call, then report. After the helper reports, give me one sentence."
T=$(mktemp -d)
run() { mkdir -p $T/$1 && cd $T/$1 && git init -q && claude -p --model haiku --dangerously-skip-permissions "${@:2}" "$Q" > $T/$1.out 2>&1; cd $S; }
hold() { for i in $(seq $1 -1 1); do printf "\r[%s in %2ds] " "$2" $i; sleep 1; done; }
clear
echo "The task: a main agent hands a 3-file job to one helper agent."
echo "We run it twice. Only the mod changes."
echo; echo "=== RUN 1: plain Claude Code, no mod ==="; echo "(running...)"
export HINTER_LOG=$T/plain.log; : > $HINTER_LOG
run r1
echo; echo "Main agent told you:"; awk -v RS= "END{print}" $T/r1.out | sed "s%/tmp/[^ ]*/r1/%./%g" | fold -s -w 96
echo; echo "Helper progress reports:"; echo "  none. The progress log has $(wc -l < $HINTER_LOG) lines."
hold 12 "RUN 2 starts"
clear
echo "=== RUN 2: with the mod ==="; echo "(running...)"
export HINTER_LOG=$T/mod.log HINTER_MODE=G; : > $HINTER_LOG
run r2 --plugin-dir "$FEATURE/mod"
echo; python3 $S/show.py $HINTER_LOG
echo; echo "Main agent told you:"; awk -v RS= "END{print}" $T/r2.out | sed "s%/tmp/[^ ]*/r2/%./%g" | fold -s -w 96
echo; echo "DEMO-DONE"; hold 22 "recording ends"
