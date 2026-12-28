# teste.sh PYTHON PASTA MUSICA.mp3 : 5,2 s do tornado virando cor. Retoma de onde parou.
D="$(cd "$(dirname "$0")"; pwd)"; for k in 0 1 2 3; do $1 $D/animado.py $2 $k 156 4 6 & done; wait
[ $(ls $2/????.png | wc -l) = 156 ] || { echo FALTAM; exit 1; }
ffmpeg -v error -y -framerate 30 -i $2/%04d.png -ss 8.72 -t 5.2 -i $3 -af "afade=t=in:d=0.08,afade=t=out:st=4.9:d=0.3" -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart $2/teste.mp4 && echo MP4
