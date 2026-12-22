#!/bin/sh
# frames in four parallel parts, then picture + sound -> out/dbcooper.mp4 (about -14 LUFS)
cd "$(dirname "$0")"; rm -f out/fr/*.jpg
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do echo $i; done | xargs -P4 -I{} .venv/bin/python comp.py {} 12 || exit 1
sh join.sh
