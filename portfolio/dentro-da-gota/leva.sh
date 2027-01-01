# leva.sh escala amostras sufixo
P=../pf/v/bin/python; (TH=2 $P anima.py carro $1 $2 1 0 qc$3 >lc.log 2>&1; TH=2 $P anima.py luz $1 $2 2 1 ql$3 >ll2.log 2>&1)& (TH=2 $P anima.py luz $1 $2 2 0 ql$3 >ll1.log 2>&1; TH=2 $P anima.py luz $1 $2 2 1 ql$3 >ll3.log 2>&1)& wait
