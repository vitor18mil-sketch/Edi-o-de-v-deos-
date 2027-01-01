# uso: enc.sh pasta som saida
ffmpeg -v error -y -framerate 30 -i $1/%04d.png -i $2 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 18 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest $3.mp4
ffmpeg -v error -y -i $3.mp4 -vf scale=720:-2 -c:v libx264 -preset slow -b:v 2500k -maxrate 3200k -bufsize 5000k -c:a aac -b:a 128k -movflags +faststart $3-whatsapp.mp4
ls -la $3*.mp4
