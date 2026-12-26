# tudo.sh PYTHON PASTA : 144 quadros + acabamento + mp4 em loop (2 voltas)
cd "$(dirname "$0")"; P=$1; O=$2
$P -u cena.py $O/a 80 4 0 144 1 2>&1 | grep -E "Error|^Q" | grep -v CUEW
for k in 0 1 2 3; do $P acaba.py $O/a $O/b $k 4 & done; wait
ffmpeg -v error -y -stream_loop 1 -framerate 24 -i $O/b/%04d.png -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -movflags +faststart $O/teste-aquario.mp4 && echo PRONTO
