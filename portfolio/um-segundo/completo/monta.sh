# monta.sh: som A (principal) e som C (segunda opcao), 1080 e leve
E1="-c:v libx264 -preset veryfast -crf 16 -maxrate 34M -bufsize 50M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -v error -y -framerate 30 -i g/%04d.png $E1 -movflags +faststart entrega/v.mp4 &
ffmpeg -v error -y -framerate 30 -i g/%04d.png -c:v libx264 -preset medium -b:v 5200k -maxrate 9M -bufsize 12M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv entrega/l.mp4 & wait
J="-map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart"
ffmpeg -v error -y -i entrega/v.mp4 -i remA.wav $J entrega/um_segundo_musica1_1080.mp4
ffmpeg -v error -y -i entrega/l.mp4 -i remA.wav $J entrega/um_segundo_musica1_leve.mp4
ffmpeg -v error -y -i entrega/v.mp4 -i remC.wav $J entrega/um_segundo_musica2_1080.mp4
ffmpeg -v error -y -i entrega/l.mp4 -i remC.wav $J entrega/um_segundo_musica2_leve.mp4
