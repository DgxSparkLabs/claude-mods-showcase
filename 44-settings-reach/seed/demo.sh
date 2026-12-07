#!/bin/bash
# Runs every testable setting live and prints the table row by row. FEATURE = the demo folder (set by record.py).
# SR_CRED_DIR = a folder holding a copy of a logged-in .credentials.json (see the README, "Try it").
OUT="${SR_OUT:-$(mktemp -d)/results.json}"
clear
python3 "$FEATURE/verify.py" --live --jobs 3 --out "$OUT"
echo; echo "DEMO-DONE"; sleep 14
