#!/bin/sh
# Usage: run.sh Name  -> records scripts/Name.json into docs/gallery/Name/ (recording.svg, before.svg, after.svg)
set -e
H=$(cd "$(dirname "$0")/../.." && pwd); G=$H/gallery/spots-b; N=$1
F=$(mktemp -d /tmp/gal-XXXXXX)
ln -s "$G/mod" "$F/mod"; if [ -d "$G/seed-$N" ]; then S=$G/seed-$N; else S=$G/seed; fi; ln -s "$S" "$F/seed"; cp "$G/scripts/$N.json" "$F/script.json"
python3 "$H/runner/record.py" "$F" --cols 100 --rows 28 --fps 4 | tail -30
python3 "$H/tools/gallery_stills.py" "$F/recording.svg" "$H/docs/gallery/$N" "$N" --script "$G/scripts/$N.json"; ls -l "$H/docs/gallery/$N"
