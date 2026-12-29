P=../pf/v/bin/python; B=($1); for k in 0 1 2 3; do $P filme3.py r ${B[$k]} ${B[$((k+1))]} sh_$2$k.mp4 & done; wait
