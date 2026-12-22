#!/bin/sh
# four independent workers, each takes every 4th frame of both shots
cd "$(dirname "$0")"; for i in 0 1 2 3; do (for s in port wide; do ANIM="$i,4" .venv/bin/python scene.py A $s 50 10 1 > out/anim_${s}_$i.txt 2>&1 || echo fail $s $i; done) & done; wait; ls out/fr/port_*.png | wc -l; ls out/fr/wide_*.png | wc -l
