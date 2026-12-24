# exporta e confere: usa g/*.jpg + final2.wav
set -e; cd "$(dirname "$0")"; N=entrega2/salao_comercial_v2_36s; mkdir -p entrega2; [ $(ls g/*.jpg|wc -l) = 1095 ]
C="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -framerate 30 -i g/%04d.jpg -i final2.wav -filter_complex "[0]scale=in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p,split[x][y];[y]scale=720:-2:flags=lanczos[z]" \
 -map "[x]" -map 1:a -c:v libx264 -profile:v high -preset medium -b:v 14M -minrate 12M -maxrate 16M -bufsize 20M $C -c:a aac -aac_coder fast -ar 48000 -b:a 320k -t 36.5 -movflags +faststart $N.mp4 \
 -map "[z]" -map 1:a -c:v libx264 -profile:v high -preset medium -crf 23 -maxrate 2.6M -bufsize 5M $C -c:a aac -aac_coder fast -ar 48000 -b:a 160k -t 36.5 -movflags +faststart ${N}_leve.mp4
c(){ echo "== $1 $(ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets,width,height,bit_rate -of csv=p=0 $1) $(stat -c %s $1)" $(ffmpeg -hide_banner -nostats -i $1 -vf "scale=270:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-55dB:d=0.4" -af ebur128=peak=true:framelog=quiet,silencedetect=n=-50dB:d=0.15 -f null - 2>&1 | grep -oE "    I: .*|Peak:.*|(black|freeze|silence)_start.*"); }
c $N.mp4 & c ${N}_leve.mp4 & wait
