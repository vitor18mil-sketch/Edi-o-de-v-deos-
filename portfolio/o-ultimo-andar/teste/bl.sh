P=../pf/v/bin/python
$P cab.py bloco 60 24 b/k_ $(seq 0 44) 2>&1 | grep --line-buffered ^B
$P conv.py K; echo FIM
