#!/bin/bash
# Mixa o som, renderiza os 8 trechos e junta tudo em FATIO.mp4 (os quadros 3D já vêm prontos em r3/)
cd "$(dirname "$0")"; [ -f r3/pull_000.jpg ] || bash baixar_videos.sh || exit 1
python3 mix.py || exit 1
seq 0 7 | xargs -P "${NUCLEOS:-4}" -I{} sh -c 'python3 out.py {} > seg{}.log 2>&1' || { echo "FALHOU: veja os seg*.log"; exit 1; }
for i in 0 1 2 3 4 5 6 7; do echo "file 'seg/$i.mkv'"; done > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i au/mix.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 15 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -movflags +faststart -shortest FATIO.mp4 && ls -la FATIO.mp4
