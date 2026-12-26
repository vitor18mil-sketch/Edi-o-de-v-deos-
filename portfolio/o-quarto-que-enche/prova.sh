# prova.sh PYTHON PASTA ESCALA AMOSTRAS  quadros...   (precisa de PH=pasta dos moveis)
D="$(cd "$(dirname "$0")"; pwd)"; P=$1; O=$2; E=$3; A=$4; shift 4; rm -rf $O/b
for q in $@; do (timeout ${LIM:-110} $P -u $D/quarto.py $q $O/r/000$q $E $A 2>&1 | grep -E "Error|line [0-9]|PRONTO" | grep -v CUEW) & done; wait
$P $D/../teste-aquario/acaba.py $O/r $O/b
$P -c "
import cv2,numpy as np,glob;cv2.imwrite('$O/m.png',cv2.resize(np.hstack([cv2.imread(f) for f in sorted(glob.glob('$O/b/*.png'))]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))"
