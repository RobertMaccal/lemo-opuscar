#!/bin/sh
# plates.sh <scale%> <samples> set...   four at a time, one thread each
cd "$(dirname "$0")"; p=$1 s=$2; shift 2; [ $# = 0 ] && set -- site street fair cinema arcade diner homen homes wall table
echo $* | tr ' ' '\n' | xargs -P4 -I{} sh -c 'a=$(date +%s); .venv/bin/python sets.py {} '$p' '$s' 1 > out/{}.log 2>&1 && grep -q DONE out/{}.log && echo ok {} $(( $(date +%s)-a ))s || { echo FAIL {}; tail -4 out/{}.log; }'
