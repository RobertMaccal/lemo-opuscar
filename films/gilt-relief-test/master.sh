#!/bin/sh
# two-pass loudnorm to -14 LUFS; stands in for core/render/mux.sh, which needs ffmpeg 7
set -e; cd "$(dirname "$0")"
J=$(ffmpeg -hide_banner -i out/mix.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -v error -y -i out/video.mp4 -i out/mix.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=48000,apad" -t 29.5 -c:v libx264 -vf hqdn3d=1.5:1.5:3:3 -crf 26 -preset fast -maxrate 14M -bufsize 28M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart gilt-relief-preview.mp4
