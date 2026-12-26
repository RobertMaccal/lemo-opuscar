#!/bin/sh
# needs python with bpy numpy scipy scikit-image soundfile soxr pillow; ffmpeg; `sh tools/fetch.sh instruments vsco2ce` once in the library root;
# and Blender's CC0 human base meshes: BUNDLE=/path/to/human_base_meshes_bundle.blend
set -e; cd "$(dirname "$0")"; mkdir -p work frames frames2; PY=${PY:-python3}
$PY model.py; $PY gut.py; $PY gut2.py; $PY -I human_export.py "$BUNDLE" work/human.npz
$PY scene.py; $PY scene2.py; $PY human.py
$PY render.py frames 66 7 1-728; BLEND=journey2.blend $PY render.py frames2 62 6 712-1752; BLEND=human.blend $PY render.py frames2 66 10 1753-2088
# the mouth, resculpted (frames 1-322, 72 of them lead-in)
mkdir -p frames0; $PY mouth.py; $PY face.py; $PY mouth_scene.py; BLEND=mouth.blend $PY render.py frames0 75 12 1-322
$PY sound.py; $PY intro.py; $PY finish.py
