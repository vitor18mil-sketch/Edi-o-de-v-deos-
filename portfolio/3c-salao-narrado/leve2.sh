# versão de WhatsApp (~5 MB): duas passadas a partir do MP4 final
set -e; cd "$(dirname "$0")"; N=entrega2/salao_comercial_v2_36s; V="-vf scale=720:-2:flags=lanczos,hqdn3d=1.5:1.5:4:4 -c:v libx264 -profile:v high -preset slow -b:v 950k -maxrate 1.8M -bufsize 3M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
ffmpeg -v error -y -i $N.mp4 $V -pass 1 -passlogfile p9 -an -f null /dev/null
ffmpeg -v error -y -i $N.mp4 $V -pass 2 -passlogfile p9 -c:a aac -ar 48000 -b:a 128k -movflags +faststart ${N}_leve.mp4; rm -f p9-0.log p9-0.log.mbtree
stat -c '%s bytes' ${N}_leve.mp4; ffmpeg -hide_banner -nostats -i ${N}_leve.mp4 -af ebur128=peak=true:framelog=quiet -vn -f null - 2>&1 | grep -oE "    I: .*|Peak:.*"
