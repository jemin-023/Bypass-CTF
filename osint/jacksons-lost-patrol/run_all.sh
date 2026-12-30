#!/bin/sh
# Usage: run_all.sh <Jacksons_Lost_Patrol1.png> <empty work dir>
# Needs: python3 with pillow, numpy, python-sat, z3-solver
set -e
S=$(cd "$(dirname "$0")" && pwd); IMG=$(realpath "$1"); mkdir -p "$2"; cp "$S"/*.py "$2"/; cd "$2"
python3 -I solve.py "$IMG" out
python3 -I a.py; python3 -I c.py; python3 -I b.py; python3 -I s00.py
for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16; do python3 -I s$i.py > log$i.txt; echo "stage $i done"; done
cat r17.html; echo
