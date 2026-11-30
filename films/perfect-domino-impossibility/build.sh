#!/bin/sh
# One command, from source to the finished film. Deterministic: the same code gives the same frames and samples.
set -e
cd "$(dirname "$0")"
node tools/precompute.mjs          # layout → physics (2 passes) → time-warp → camera → data/
node tools/audio.mjs               # event-scheduled foley + score → output/audio.wav (−14 LUFS)
node src/export.js video           # renderFrame(0…1349) in headless Chromium → output/video.mp4
node src/export.js mux             # → output/perfect_domino_impossibility.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,duration,nb_frames -of compact output/perfect_domino_impossibility.mp4
