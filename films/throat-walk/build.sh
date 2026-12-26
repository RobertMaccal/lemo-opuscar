#!/bin/sh
# needs: python with bpy numpy scipy scikit-image soundfile soxr pillow; ffmpeg; `sh tools/fetch.sh instruments vsco2ce` run once in the library root
set -e; cd "$(dirname "$0")"; mkdir -p work frames; PY=${PY:-python3}
$PY model.py; $PY scene.py; $PY render.py frames 70 12 1-280; $PY sound.py; sh finish.sh
