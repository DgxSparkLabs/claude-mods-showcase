#!/bin/sh
# Usage: sh gallery/spots-a/record_item.sh <Name>   (records gallery/spots-a/scripts/<Name>.json to docs/gallery/<Name>.svg)
set -e
R=$(cd "$(dirname "$0")/../.." && pwd)
N=$1
T=$(mktemp -d /tmp/gal-XXXXXX)
ln -s "$R/gallery/spots-a/mod" "$T/mod"
cp -r "$R/gallery/spots-a/seed" "$T/seed"
cp "$R/gallery/spots-a/scripts/$N.json" "$T/script.json"
python3 "$R/runner/record.py" "$T"
cp "$T/recording.svg" "$R/docs/gallery/$N.svg"
ls -l "$R/docs/gallery/$N.svg"
