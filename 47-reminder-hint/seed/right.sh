#!/bin/bash
# Right-hand pane: shows each line the mod writes to the feed file, as it is written.
clear
printf '\033[2mNothing handed over yet. Type the task on the left.\033[0m\n'
until [ -s "$1" ]; do sleep 0.2; done
clear
tail -n +1 -f "$1"
