#!/bin/sh
# Makes 70 backdated commits over the last 60 days by three authors, so the demo has a history to draw.
# Day numbers come from a fixed formula, so every run gives the same picture.
i=0
while [ $i -lt 70 ]; do
  d=$(( (i * 37 + (i * i) % 23) % 60 ))
  a=$(( i % 3 ))
  [ $(( i % 7 )) -lt 3 ] && d=$(( d % 12 ))
  name=$(printf 'ann\nbo\ncy\n' | sed -n "$((a + 1))p")
  when=$(date -d "$d days ago 12:00" '+%Y-%m-%dT%H:%M:%S')
  GIT_AUTHOR_EMAIL=demo GIT_COMMITTER_EMAIL=demo GIT_AUTHOR_NAME=$name GIT_COMMITTER_NAME=$name GIT_AUTHOR_DATE=$when GIT_COMMITTER_DATE=$when \
    git commit --allow-empty -q -m "change $i"
  i=$((i + 1))
done
