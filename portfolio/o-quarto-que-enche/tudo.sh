# tudo.sh PYTHON PASTA ESCALA AMOSTRAS : travessia de 4 s (96 quadros) + acabamento + mp4   (PH=pasta dos moveis)
D="$(cd "$(dirname "$0")"; pwd)"; P=$1; O=$2
$P -u $D/quarto.py 2 $O/a $3 $4 0 ${5:-96} 1 2>&1 | grep -E "Error|^Q|PRONTO" | grep -v CUEW
for k in 0 1 2 3; do $P $D/../teste-aquario/acaba.py $O/a $O/b $k 4 & done; wait
ffmpeg -v error -y -framerate 24 -i $O/b/%04d.png -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart $O/travessia.mp4 && echo MP4
