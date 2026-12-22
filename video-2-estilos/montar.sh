#!/bin/bash
# renderiza tudo (ou só os trechos pedidos em TR) e monta. uso: montar.sh pasta-temporaria audio.wav saida.mp4
set -e; T=$1; mkdir -p $T; cd "$(dirname "$0")"
ALL="0-2 2-4 4-6 6-8 8-10 10-12 12-14 14-16 16-18 18-20 20-22 22-23.5 23.5-25 25-26.5 26.5-28 28-30 30-32 32-34 34-36 36-38 38-40"
printf '%s\n' ${TR-$ALL} | xargs -r -P 4 -I{} bash -c 'IFS=- read a b <<< {}; node render.js video $a $b 60 '$T'/$a.mp4 && echo ok $a'
[ -n "$2" ] || exit 0
for x in $ALL; do echo "file '$T/${x%-*}.mp4'"; done > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -loop 1 -framerate 60 -t 34 -i assets/marca-dagua.png -i "$2" -filter_complex "[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,trim=0:33.9[m];[0][m]overlay=eof_action=pass:format=yuv420:enable=gte(t\,4)[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -profile:v high -r 60 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$3"
echo PRONTO
