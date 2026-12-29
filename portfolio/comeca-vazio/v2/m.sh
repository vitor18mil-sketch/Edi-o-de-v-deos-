E=/tmp/claude-0/s/699197924864/scratchpad/entrega-ponto; mkdir -p $E
ffmpeg -v error -y -framerate 30 -i q/%04d.jpg -i som.wav -c:v libx264 -preset slow -crf 17 -maxrate 18M -bufsize 30M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709:in_range=pc:out_range=tv" -c:a aac -b:a 256k -movflags +faststart -shortest $E/o-ponto-amarelo.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv $E/o-ponto-amarelo.mp4; ls -la $E
(ffmpeg -hide_banner -i $E/o-ponto-amarelo.mp4 -vf blackdetect=d=0.1:pic_th=.995,freezedetect=n=-60dB:d=0.4 -an -f null - 2>&1 | grep -E "black_|freeze_") &
(ffmpeg -hide_banner -i $E/o-ponto-amarelo.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | tail -14 | grep -E "I:|LRA:|Peak:") & wait
