# monta o vídeo final: pos/*.jpg + txt_f1/*.png + som/final.wav
set -e; cd "$(dirname "$0")"; N=estetica_animado_22s
[ $(ls pos/*.jpg|wc -l) = 660 ] && [ $(ls txt_f1/*.png|wc -l) = 660 ]
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -framerate 30 -i pos/%04d.jpg -framerate 30 -i txt_f1/%04d.png -i som/final.wav -filter_complex "[0]format=gbrp[a];[a][1]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,split[x][y];[y]scale=720:-2:flags=lanczos[z]" \
 -map "[x]" -map 2:a -c:v libx264 -profile:v high -preset slow -b:v 14M -minrate 12M -maxrate 16M -bufsize 20M $C -c:a aac -ar 48000 -b:a 256k -t 22 -movflags +faststart entrega/$N.mp4 \
 -map "[z]" -map 2:a -c:v libx264 -profile:v high -preset slow -crf 23 -maxrate 4M -bufsize 8M $C -c:a aac -ar 48000 -b:a 160k -t 22 -movflags +faststart entrega/${N}_whatsapp.mp4
ls -la entrega
