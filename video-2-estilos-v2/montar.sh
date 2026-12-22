# junta os trechos: 30 fps, ~15 Mbps, granulado leve contra faixas no degradê
O=${1:-../vitor-5-estilos-24s.mp4}
for x in 0 1 2 3 3.6 4.2 5 6 7 8 8.4 9 10 11 12.5 14 15.5 17 18 19 20 20.8 21.4 22.5; do echo "file seg/$x.mp4"; done > l.txt
V="-c:v libx264 -preset medium -b:v 15M -minrate 12M -maxrate 16M -bufsize 16M -nal-hrd vbr -pix_fmt yuv420p -profile:v high -r 30 -g 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709"
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i som/final.wav -map 0:v -map 1:a -vf "noise=c0s=3:c0f=t" $V -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest $O
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height,bit_rate,r_frame_rate -of compact $O; ls -la $O
