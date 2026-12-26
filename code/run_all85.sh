#!/bin/sh
# Usage: run_all85.sh WID NW   -- resumable; skips finished chunks
WID=$1; NW=$2
for t in "L85a 1" "L85a 0" "L85b 0" "L85b 2" "L85b 1"; do
  set -- $t
  python3 /mnt/project-files/zero-sum-c6-4/code/chunks.py work $1 $2 $WID $NW 50
done
