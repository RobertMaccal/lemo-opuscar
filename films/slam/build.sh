#!/bin/sh
# One command: picture, sound, film, subtitles, covers.   sh films/slam/build.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd); LIB=${LIB:-$(cd "$HERE/../.." && pwd)}; export LIB
cd "$LIB"; PY="$LIB/.venv/bin/python"; O="$HERE/out"
"$PY" "$HERE/mix.py"
node core/render/video.mjs "$HERE" --fps 24 --workers ${WORKERS:-4} --size 1080x1920 --out "$O/video.mp4"
"$PY" "$HERE/master.py"
node "$HERE/tools_srt.mjs"; "$PY" core/render/srt.py "$O/cues.json" "$HERE/slam.srt"
node core/render/still.mjs "$HERE" 0 --q thumb=1 --size 1080x1920 --prefix v --out "$O"; cp "$O"/v0.jpg "$HERE/thumbnail-vertical.jpg"
node core/render/still.mjs "$HERE" 0 --q thumb=1 --size 1920x1080 --prefix h --out "$O"; cp "$O"/h0.jpg "$HERE/thumbnail-wide.jpg"
