cd /tmp/claude-0/s/699197924864/scratchpad/cor; D=$1;E=$2;A=$3;shift 3; mkdir -p $D
r(){ taskset -c $1 ../pf/v/bin/python cena.py $D $E $A $2 $3 2>&1 | grep -i "error\|line\|Traceback\|^\[(" ; }
( for t in $@;do r 0,1 $t 0;done )& ( for t in $@;do r 2,3 $t 1;done )& wait
../pf/v/bin/python -c "
import cv2,numpy as np,sys
D='$D';o=[]
for t in '$*'.split():
    for k in '01':
        i=cv2.imread(f'{D}/{t}{k}.png')
        if i is not None:o.append(cv2.resize(i,(324,576),interpolation=cv2.INTER_AREA))
n=8;cv2.imwrite(D+'/f.png',np.hstack(o[:n]))"
