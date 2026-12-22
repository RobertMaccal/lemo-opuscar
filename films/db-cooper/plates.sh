#!/bin/sh
# final plates, four at a time, one thread each; the ones the camera goes deep into are larger
cd "$(dirname "$0")"; printf 'nightjet 145 20\ncase 150 24\nwide 115 24\nmoney 125 24\nforest 110 16\nport 115 24\nriver 125 24\ntray 115 32\nsunsetjet 125 20\nduo 115 24\nfall 105 20\n' | xargs -P4 -L1 sh -c '.venv/bin/python sets.py $0 $1 $2 1 > out/$0.log 2>&1 && echo ok $0 || echo FAIL $0'
