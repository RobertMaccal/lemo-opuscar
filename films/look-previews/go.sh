#!/bin/sh
# go.sh pct samples [looks] [shots]: independent renders, 4 at once, one thread each
cd "$(dirname "$0")"; for l in ${3:-A B C}; do for s in ${4:-port wide}; do echo $l $s; done; done | xargs -P4 -L1 sh -c '.venv/bin/python scene.py $0 $1 '"$1 $2"' 1 > out/log_$0_$1.txt 2>&1 || tail -5 out/log_$0_$1.txt'
