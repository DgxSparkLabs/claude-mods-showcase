#!/bin/sh
# A slow check. It prints the time it really ran, so a repeat from the store is easy to tell apart.
sleep 1
echo "checks: 3 passed, 0 failed"
echo "ran at $(date +%H:%M:%S)"
