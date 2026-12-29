mkdir -p velho; for f in 0 $(seq 156 182) $(seq 216 246) $(seq 296 639); do rm -f q/$(printf %04d $f).jpg; done
AL="0 $(seq -s' ' 312 321) $(seq -s' ' 337 343) $(seq -s' ' 353 357) $(seq -s' ' 398 414)"
set -- $AL; A1="${@:1:13}"; A2="${@:14:14}"; A3="${@:28}"
r(){ node roda.js q 1 40 $1; for x in $2; do CONT=1 node roda.js q 1 12 $x; done; }
(node roda.js q 1 40 $A1; for o in 156-183 216-247 296-640; do CONT=1 node roda.js q 1 12 $((${o%-*}+0))-${o#*-}/3; done) &
(node roda.js q 1 40 $A2; for o in 156-183 216-247 296-640; do CONT=1 node roda.js q 1 12 $((${o%-*}+1))-${o#*-}/3; done) &
(node roda.js q 1 40 $A3; for o in 156-183 216-247 296-640; do CONT=1 node roda.js q 1 12 $((${o%-*}+2))-${o#*-}/3; done) &
wait; ls q | wc -l; bash m.sh
