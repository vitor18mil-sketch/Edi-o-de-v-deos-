#!/bin/bash
# uso: ./montar.sh pasta_sons   -> saida/estetica.mp4
set -e; cd "$(dirname "$0")"; mkdir -p saida; C=(0 135 270 400 555); ids=()
for i in 0 1 2 3; do node render.js video ${C[$i]} ${C[$((i+1))]} saida/p$i.mp4 & ids+=($!); done
python3 som.py "$1" saida/som.wav; for p in "${ids[@]}"; do wait $p; done
printf "file 'p%s.mp4'\n" 0 1 2 3 > saida/l.txt
ffmpeg -v error -y -f concat -safe 0 -i saida/l.txt -i saida/som.wav -vf "noise=alls=4:allf=t,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -c:v libx264 -preset fast -crf 18 -maxrate 22M -bufsize 36M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 18.5 saida/estetica.mp4
