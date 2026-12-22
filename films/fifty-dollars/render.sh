#!/bin/sh
# render.sh [parts] : frames in parallel parts (of 24) -> out/fr ; then join.sh
cd "$(dirname "$0")"; mkdir -p out/fr; [ $# = 0 ] && { rm -f out/fr/*.jpg; set -- 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23; }
echo $* | tr ' ' '\n' | xargs -P${JOBS:-4} -I{} sh -c '.venv/bin/python comp.py {} 24 && echo part {} done'
