#!/bin/sh
# ECHO: one command from source to film. Deterministic.
set -e
cd "$(dirname "$0")"
node tools/audio.mjs        # event-scheduled score + foley → output/audio.wav (−14 LUFS)
node src/export.js video    # renderFrame(0…1139) in headless Chromium → output/video.mp4
node src/export.js mux      # → output/echo.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,duration,nb_frames -of compact output/echo.mp4
