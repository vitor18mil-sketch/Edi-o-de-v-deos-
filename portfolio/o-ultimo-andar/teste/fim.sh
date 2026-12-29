P=../pf/v/bin/python; mkdir -p o
$P comp.py r 0 118 o/a.mp4 & $P comp.py r 118 230 o/b.mp4 & $P comp.py r 230 342 o/c.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\nfile 'c.mp4'\n" > o/l.txt
ffmpeg -y -v error -f concat -safe 0 -i o/l.txt -i t1.wav -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart o/teste.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of csv=p=0 o/teste.mp4; echo PRONTO
