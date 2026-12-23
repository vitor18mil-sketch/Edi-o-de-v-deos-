#!/bin/bash
# junta os planos e o som: ./fechar.sh pasta_sons
set -e; cd "$(dirname "$0")"; python3 som.py "$1" saida/som.wav
ffmpeg -v error -y -f concat -safe 0 -i saida/l.txt -i saida/som.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000" -c:v libx264 -preset veryfast -crf 16 -maxrate 24M -bufsize 40M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 22.6 saida/estetica-v3.mp4
