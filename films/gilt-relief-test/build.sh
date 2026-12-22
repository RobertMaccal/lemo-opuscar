#!/bin/sh
# One command: voice, picture, score, master. Needs the core and voice tiers and `sh tools/fetch.sh instruments vsco2ce`.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$(cd "$HERE/../.." && pwd)}; export LIB; cd "$LIB"
[ -x "$HERE/.venv/bin/python" ] || { .venv/bin/python -m venv --system-site-packages "$HERE/.venv"; "$HERE/.venv/bin/pip" install -q numba opencv-python-headless numpy pillow scipy soundfile soxr; }
[ -f "$HERE/audio/dur.json" ] && [ -f "$HERE/audio/l1.wav" ] || .venv/bin/python core/tts/tts.py "$HERE/lines.json" "$HERE/audio"
sh "$HERE/render.sh" 1.5
.venv/bin/python "$HERE/mix.py"
sh "$HERE/master.sh"
