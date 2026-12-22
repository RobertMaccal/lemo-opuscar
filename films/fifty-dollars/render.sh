#!/bin/sh
# render.sh : clean frames (out/base), then captions (cap.py -> out/fr), four at a time
cd "$(dirname "$0")"; mkdir -p out/base out/fr; rm -f out/base/*.jpg out/fr/*.jpg
seq 0 47 | NOCAP=1 OUT=out/base xargs -P${JOBS:-4} -I{} sh -c '.venv/bin/python comp.py {} 48 && echo part {}'
sh cap.sh
