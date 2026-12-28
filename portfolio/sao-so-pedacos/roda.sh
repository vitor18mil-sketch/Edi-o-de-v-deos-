export OMP_NUM_THREADS=1
for k in 0 1 2 3; do (for j in 0 1; do i=$((k+j*4)); ../pf/v/bin/python filme.py r $((789*i/8)) $((789*(i+1)/8)) seg/$i.mp4; done) & done; wait
ffmpeg -y -v error -f concat -safe 0 -i lista.txt -i fim.wav -vf "setpts=N/30/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -fps_mode passthrough -c:v libx264 -preset medium -crf 16 -maxrate 30M -bufsize 40M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart entrega/sao_so_pedacos.mp4
../pf/v/bin/python conf.py; echo PRONTO
