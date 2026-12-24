# espera os quadros ampliados que faltam e renderiza em 4 processos
while :; do ok=1; for i in $(seq 1 17); do [ -s r/d/$(printf %04d $i).png ] || ok=0; done; [ $ok = 1 ] && break; sleep 3; done
sleep 2; pkill -f "amplia.py d 440 405"
for a in $(seq 0 30 630); do echo $a $((a+30)); done | xargs -P 4 -L 1 ../pf/v/bin/python s3a.py f p > roda.log 2>&1; echo fim >> roda.log
