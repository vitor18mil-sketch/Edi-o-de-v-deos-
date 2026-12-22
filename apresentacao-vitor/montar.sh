#!/bin/bash
# renderiza tudo e monta o vídeo final. uso: montar.sh pasta-temporaria audio-ou-video-com-o-audio saida.mp4
set -e; T=$1; mkdir -p $T; cd "$(dirname "$0")"
r(){ printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'IFS=- read a b <<< {}; node render.js video $a $b 60 '$T'/$a.mp4 && echo ok $a'; }
A="0-3 3-6 6-9 9-12 12-15.5 15.5-19 19-21 21-23 23-24 24-25 25-26 26-27"; B="27-28.4 28.4-29.8 29.8-31.5 31.5-37"
l(){ for x in $@; do echo "file '$T/${x%-*}.mp4'"; done; }
r $A; l $A > $T/a.txt; rm -rf pre; mkdir pre
ffmpeg -v error -f concat -safe 0 -i $T/a.txt -vf fps=30,scale=360:640:flags=area -q:v 3 pre/%04d.jpg
r $B; l $A $B > $T/l.txt
# marca d'água entra por cima até o fecho; áudio copiado sem recodificar
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -loop 1 -framerate 60 -t 31 -i assets/marca-dagua.png -i "$2" -filter_complex "[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p,fade=out:st=30.35:d=0.25:alpha=1[m];[0][m]overlay=eof_action=pass:format=yuv420[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -profile:v high -r 60 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$3"
echo PRONTO
