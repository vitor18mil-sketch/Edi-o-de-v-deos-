# roda.sh passo : show primeiro, depois o resto
for i in 0 1 2 3; do (NT=1 ../pf/v/bin/python cena3.py filme q $i 4 52.1 82.6 $1; NT=1 ../pf/v/bin/python cena3.py filme q $i 4 0 52.1 $1) > q$i.log 2>&1 & done; wait; echo fim > fim.txt
