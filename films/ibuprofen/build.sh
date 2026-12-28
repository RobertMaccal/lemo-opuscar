#!/bin/sh
# needs ../gut-journey built first (its .blend files), python with bpy numpy scipy scikit-image soundfile pillow; ffmpeg; `sh tools/fetch.sh instruments vsco2ce` once in the library root
set -e; cd "$(dirname "$0")"; mkdir -p work; PY=${PY:-python3}
$PY -I hand_export.py "$BUNDLE" work/hand0.npz   # BUNDLE=/path/to/human_base_meshes_bundle.blend (Blender Studio, CC0)
$PY hand.py; $PY pinch.py; $PY throat.py; $PY vessels.py
$PY scene_a.py fa 66 8 1-528; $PY scene_b.py fb 66 7 505-1116; $PY scene_c.py fc 66 8 1091-1190; $PY scene_d1.py fd1 66 8 1166-1224; $PY scene_d2.py fd2 66 8 1212-1342
$PY scene_e.py fe 66 6 1326-1776; $PY scene_h.py fh 66 8 1976-2300; $PY scene_g.py fg 66 8 1753-1998 2280-2554
$PY check.py fa fb fc fd1 fd2 fe fg fh
$PY voice.py; $PY sound.py; $PY finish.py grade 1-2554; $PY finish.py film ibuprofen.mp4
$PY -c "import sys; sys.argv=['x']; import scene_a as m, kit; m.s.render.use_motion_blur=False; kit.render(m.s,'work/poster2',100,24,[150],m.cb)"; $PY poster.py work/poster2/0150.png 150
