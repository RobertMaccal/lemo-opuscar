#!/bin/sh
# needs python with bpy numpy scipy scikit-image soundfile soxr pillow; ffmpeg; `sh tools/fetch.sh instruments vsco2ce` once in the library root
set -e; cd "$(dirname "$0")"; mkdir -p work frames; PY=${PY:-python3}
$PY model.py; $PY gut.py; $PY scene.py; $PY render.py frames 66 7 1-780; $PY sound.py; $PY finish.py
