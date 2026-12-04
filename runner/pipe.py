#!/usr/bin/env python3
"""Reads raw tmux pane output on stdin (tmux pipe-pane) and writes an asciicast v2 file with real timestamps.
Usage (started by record.py): python3 pipe.py OUT.cast COLS ROWS"""
import json, os, sys, time
out, cols, rows = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
t0 = time.time()
with open(out, 'w', buffering=1) as f:
    f.write(json.dumps({'version': 2, 'width': cols, 'height': rows, 'timestamp': int(t0)}) + '\n')
    while True:
        b = os.read(0, 65536)
        if not b: break
        f.write(json.dumps([round(time.time() - t0, 4), 'o', b.decode('utf-8', 'replace')]) + '\n')
