# render final em qualidade cheia; pula o que já existe, pode ser relançado
cd /tmp/claude-0/s/699197924864/scratchpad/bm; export OMP_NUM_THREADS=2; PY=../pf/v/bin/python
V(){ taskset -c $1 $PY filme.py fim 100 36 $2 $3 >/dev/null 2>>t/fim_$4.log; }
I(){ taskset -c $1 $PY intro.py fim/B 100 36 $(seq 0 83) >/dev/null 2>>t/fim_$2.log; }
( taskset -c 0,1 $PY abertura.py fim/A 100 36 $(seq 0 47) >/dev/null 2>>t/fim_a.log; V 0,1 N "$(seq 564 675 | tr "\n" " ")" a; V 0,1 H "$(seq 84 567 | tr "\n" " ")" a; V 0,1 E "$(seq 324 567 | tr "\n" " ")" a; V 0,1 S "$(seq 568 -1 224 | tr "\n" " ")" a ) &
( I 2,3 b; V 2,3 R "$(seq 176 567 | tr "\n" " ")" b; V 2,3 S "$(seq 224 568 | tr "\n" " ")" b; V 2,3 E "$(seq 567 -1 324 | tr "\n" " ")" b ) &
wait
