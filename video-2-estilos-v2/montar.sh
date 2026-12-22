O=../vitor-5-estilos-v2-27s.mp4
for x in 0 1 2 3 4 5 6 7 8 9 9.5 10 11 12 13 14 15.5 17 18.5 20 21 22 23 23.7 24 24.5 25.5; do echo "file seg/$x.mp4"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i som/final.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -profile:v high -r 60 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest $O
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of compact $O; ls -la $O
