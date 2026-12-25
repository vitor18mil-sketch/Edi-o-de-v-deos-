C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv"
A="-c:a aac -b:a 256k -shortest -movflags +faststart"
ffmpeg -v error -y -framerate 30 -i g/%04d.png -i som.wav -c:v libx264 -preset veryfast -crf 16 -maxrate 34M -bufsize 50M $C $A entrega/um_segundo_v2_1080.mp4 &
ffmpeg -v error -y -framerate 30 -i g/%04d.png -i som.wav -c:v libx264 -preset medium -b:v 5000k -maxrate 9M -bufsize 12M $C $A entrega/um_segundo_v2_leve.mp4 & wait
