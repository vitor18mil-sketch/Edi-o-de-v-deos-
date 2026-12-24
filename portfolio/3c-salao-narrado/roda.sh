mkdir -p f; for a in $(seq 0 30 1080); do echo $a $((a+30)); done | xargs -P 4 -L 1 ../pf/v/bin/python s3c.py f p > roda.log 2>&1; echo fim >> roda.log
