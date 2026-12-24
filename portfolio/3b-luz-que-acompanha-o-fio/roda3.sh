for r in "0 60" "60 120" "120 180" "180 240" "240 300" "300 360" "360 410" "410 450"; do echo $r; done | xargs -P 4 -L 1 ../pf/v/bin/python v3.py f3 p > roda3.log 2>&1; echo fim >> roda3.log
