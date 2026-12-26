#!/bin/sh
# frames + mix -> throat-walk.mp4 (grade, vignette, grain, black tail) and poster.jpg
set -e
ffmpeg -v error -y -framerate 24 -i frames/%04d.png -i work/mix.wav -filter_complex "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0,eq=contrast=1.08:gamma=1.28:saturation=0.94,noise=alls=3:allf=t,fade=t=out:st=11.36:d=0.03,tpad=stop_duration=2:color=black,format=yuv420p[v];[1:a]loudnorm=I=-14:TP=-1.2:LRA=14,volume=-1.7dB,aresample=48000[a]" -map "[v]" -map "[a]" -t 12.9 -r 24 -c:v libx264 -preset slow -crf 19 -maxrate 24M -bufsize 48M -c:a aac -b:a 256k -movflags +faststart throat-walk.mp4
ffmpeg -v error -y -ss ${POSTER:-1.05} -i throat-walk.mp4 -frames:v 1 -q:v 2 poster.jpg
