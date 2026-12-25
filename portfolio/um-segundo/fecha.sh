set -e
P=$1
$P faz.py
ffmpeg -v error -y -framerate 30 -i g/%04d.png -i mixA.wav -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=out_color_matrix=bt709:out_range=tv" -c:a aac -b:a 256k -shortest -movflags +faststart entrega/um_segundo_teste_1080.mp4 &
ffmpeg -v error -y -framerate 30 -i g/%04d.png -i mixA.wav -c:v libx264 -preset slow -crf 23 -maxrate 9M -bufsize 12M -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart entrega/um_segundo_teste_whatsapp.mp4 &
wait
