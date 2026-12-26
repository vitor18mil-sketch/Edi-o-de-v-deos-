# prova.sh PYTHON PASTA ESCALA AMOSTRAS  1 3 t12 t30 ...   (PH=pasta dos moveis; tNN = quadro NN da travessia)
D="$(cd "$(dirname "$0")"; pwd)"; P=$1; O=$2; E=$3; A=$4; shift 4; rm -rf $O; mkdir -p $O/r
for q in $@; do case $q in f*) f=${q#f}; X="4 $O/r $E $A $f $((f+1)) 1";; t*) f=${q#t}; X="2 $O/r $E $A $f $((f+1)) 1";; *) X="$q $O/r/900$q $E $A";; esac
(timeout ${LIM:-110} $P -u $D/quarto.py $X 2>&1 | grep -E "Error|line [0-9]|PRONTO|^Q|toca" | grep -v CUEW) & done; wait
$P $D/../teste-aquario/acaba.py $O/r $O/b
$P -c "
import cv2,numpy as np,glob;cv2.imwrite('$O/m.png',cv2.resize(np.hstack([cv2.imread(f) for f in sorted(glob.glob('$O/b/*.png'))]),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))"
