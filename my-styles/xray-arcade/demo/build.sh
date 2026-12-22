#!/bin/sh
# X-Ray Arcade: demo film "Titanium". One command rebuilds it (about 4 minutes on 4 CPU cores, no GPU needed):
#   sh my-styles/xray-arcade/demo/build.sh
# Everything goes to $OUT (default: my-styles/xray-arcade/out/), never into demo/. Needs only setup.sh deps (core).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../../.." && pwd)}            # the Lemo-Opuscar library (this repo)
OUT=${OUT:-$(cd "$HERE/.." && pwd)/out}; NAME=${NAME:-titanium}
export HERE LIB OUT NAME PYTHONDONTWRITEBYTECODE=1
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the library folder"; exit 1; }
mkdir -p "$OUT"; cd "$LIB"; PY="$LIB/.venv/bin/python"
"$PY" "$HERE/mix.py"                                 # score + foley from src/timeline.js -> $OUT/mix.wav
node core/render/video.mjs "$HERE" --fps 24 --workers ${WORKERS:-3} --size 1080x1920 --out "$OUT/video.mp4"
"$PY" "$HERE/master.py"                              # limiter, -14 LUFS, mux (works with ffmpeg 6 and 7)
node "$HERE/tools_srt.mjs"; "$PY" core/render/srt.py "$OUT/cues.json" "$OUT/$NAME.srt"
node core/render/still.mjs "$HERE" 0 --q thumb=1 --size 1080x1920 --prefix cover_vertical_ --out "$OUT"
node core/render/still.mjs "$HERE" 0 --q thumb=1 --size 1920x1080 --prefix cover_wide_ --out "$OUT"
