#!/bin/sh
# stills.sh S outname t t t ... : 4 processes, tiled sheet
cd "$(dirname "$0")"; S=$1; O=$2; shift 2; rm -f out/f_*.jpg
printf '%s\n' "$@" | NUMBA_NUM_THREADS=1 xargs -P4 -n4 .venv/bin/python film.py still $S
../../.venv/bin/python ../../core/render/sheet.py out/$O.jpg $(ls out/f_*.jpg | sort) --cols 8 --w 330
