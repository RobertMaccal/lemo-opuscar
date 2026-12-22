#!/bin/sh
# two-pass loudness, then mux
cd "$(dirname "$0")"; T="I=-14:TP=-1.5:LRA=11"
m=$(ffmpeg -hide_banner -i out/mix.wav -af loudnorm=$T:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'); g(){ echo "$m" | sed -n "s/.*\"$1\" : \"\(.*\)\".*/\1/p"; }
ffmpeg -v error -y -framerate 30 -i out/fr/%05d.jpg -i out/mix.wav -af "loudnorm=$T:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:v libx264 -preset slow -crf 19 -maxrate 11M -bufsize 22M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest ${1:-out/fifty.mp4} && ls -la ${1:-out/fifty.mp4}
