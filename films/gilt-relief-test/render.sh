#!/bin/sh
# render.sh S : 4 independent parts at once, then join
cd "$(dirname "$0")"; mkdir -p out; for i in 0 1 2 3; do NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python film.py part $i 4 ${1:-1.5} & done; wait
printf "file 'p00.mp4'\nfile 'p01.mp4'\nfile 'p02.mp4'\nfile 'p03.mp4'\n" > out/list.txt; ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -c copy out/video.mp4; echo done
