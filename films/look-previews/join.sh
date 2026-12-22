#!/bin/sh
# frames + glow, vignette, fine grain + sound -> A_motion-test.mp4
cd "$(dirname "$0")"
ffmpeg -v error -y -framerate 24 -i out/fr/port_%03d.png -framerate 24 -i out/fr/wide_%03d.png -i out/sound.wav -filter_complex "[0][1]concat=n=2:v=1,format=gbrp,scale=1080:1920:flags=lanczos,split[a][b];[b]lutrgb=r='max(val-158,0)*1.5':g='max(val-158,0)*1.5':b='max(val-158,0)*1.5',gblur=sigma=26[g];[a][g]blend=all_mode=screen:all_opacity=0.8,unsharp=5:5:0.5,vignette=PI/9,noise=alls=3:allf=t,format=yuv420p[v];[2]loudnorm=I=-18:TP=-1.5,aresample=48000[s]" -map "[v]" -map "[s]" -t 7 -c:v libx264 -crf 22 -preset medium -c:a aac -b:a 192k -movflags +faststart previews/A_motion-test.mp4
