# filme.sh PYTHON PASTA ESCALA AMOSTRAS FONTE.ttf SOM.wav : video inteiro. Retoma de onde parou (PH=pasta dos moveis)
D="$(cd "$(dirname "$0")"; pwd)"; P=$1; O=$2; rm -f $O/a/*_.png
$P -u $D/quarto.py 4 $O/a $3 $4 0 297 1 2>&1 | grep -E "Error|PRONTO" | grep -v CUEW
[ $(ls $O/a/????.png | wc -l) = 297 ] || { echo FALTAM QUADROS; exit 1; }
for k in 0 1 2 3; do $P $D/../teste-aquario/acaba.py $O/a $O/b $k 4 & done; wait
$P $D/../teste-aquario/acaba.py $O/a/seco $O/b/seco 0 1; $P $D/cruza.py $O/b/seco $O/b
$P $D/cartao/monta.py $O/b $5 $O/mudo.mp4
ffmpeg -v error -y -i $O/mudo.mp4 -i $6 -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $O/o-quarto-que-enche.mp4 && echo MP4
