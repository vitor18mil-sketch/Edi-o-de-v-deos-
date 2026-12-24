for r in "72 140" "0 72" "140 208" "208 260" "260 310" "310 380" "380 450"; do echo $r; done | xargs -P 4 -L 1 ../pf/v/bin/python real.py f p > roda.log 2>&1; echo fim >> roda.log
