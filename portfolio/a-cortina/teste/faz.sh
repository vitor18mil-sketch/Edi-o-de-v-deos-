# faz.sh Q escala amostras
cd "$(dirname "$0")"; v/bin/python -u cena.py $1 $PWD/q$1 $2 $3 2>&1 | grep -E "Error:|line |ok"; v/bin/python -u pinta.py q$1 f$1.png 2>&1 | tail -3
