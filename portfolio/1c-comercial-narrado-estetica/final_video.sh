# monta o vídeo final: f/*.jpg + final.wav
set -e; cd "$(dirname "$0")"; N=estetica_comercial_narrado_37s
[ $(ls f/*.jpg|wc -l) = 1115 ]
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -framerate 30 -i f/%04d.jpg -i final.wav -filter_complex "[0]scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,split[x][y];[y]scale=720:-2:flags=lanczos[z]" \
 -map "[x]" -map 1:a -c:v libx264 -profile:v high -preset medium -b:v 14M -minrate 12M -maxrate 16M -bufsize 20M $C -c:a aac -aac_coder fast -ar 48000 -b:a 320k -t 37.1667 -movflags +faststart entrega/$N.mp4 \
 -map "[z]" -map 1:a -c:v libx264 -profile:v high -preset medium -crf 23 -maxrate 4M -bufsize 8M $C -c:a aac -aac_coder fast -ar 48000 -b:a 160k -t 37.1667 -movflags +faststart entrega/${N}_whatsapp.mp4
