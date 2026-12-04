#!/bin/sh
# Usage: sh gallery/spots-a/record_item.sh <Name>   (records gallery/spots-a/scripts/<Name>.json to docs/gallery/<Name>/: recording.svg, before.svg, after.svg)
set -e
R=$(cd "$(dirname "$0")/../.." && pwd)
N=$1
T=$(mktemp -d /tmp/gal-XXXXXX)
ln -s "$R/gallery/spots-a/mod" "$T/mod"
cp -r "$R/gallery/spots-a/seed" "$T/seed"
cp "$R/gallery/spots-a/scripts/$N.json" "$T/script.json"
python3 "$R/runner/record.py" "$T"
python3 "$R/tools/gallery_stills.py" "$T/recording.svg" "$R/docs/gallery/$N" "$N" --script "$R/gallery/spots-a/scripts/$N.json"
ls -l "$R/docs/gallery/$N"
