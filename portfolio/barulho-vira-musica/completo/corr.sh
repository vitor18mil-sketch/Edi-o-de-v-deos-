# refaz so as faixas corrigidas; pula o que ja existe
cd /tmp/claude-0/s/699197924864/scratchpad/bm; export OMP_NUM_THREADS=2; PY=../pf/v/bin/python; mkdir -p cx
K(){ MODO=$2 BANDA=$3 taskset -c $1 $PY corrige.py cx/$4 100 $5 $6 $7 >/dev/null 2>>t/cx_$8.log; }
q(){ seq $1 $2 $3 | tr "\n" " "; }
( K 0,1 letras .60,.85 le 24 H "$(q 466 1 571)" a; K 0,1 final .17,.39 bx 36 N "$(q 597 1 675)" a; K 0,1 fundo .62,.83 bx 36 H "$(q 466 1 571)" a; K 0,1 fundo .62,.83 bx 36 R "$(q 571 -1 466)" a ) &
( K 2,3 fundo .62,.83 bx 36 S "$(q 466 1 571)" b; K 2,3 fundo .62,.83 bx 36 E "$(q 466 1 571)" b; K 2,3 fundo .62,.83 bx 36 R "$(q 466 1 571)" b; K 2,3 final .17,.39 bx 36 N "$(q 675 -1 597)" b ) &
wait
