# Prepara a pasta: Blender (bpy), bibliotecas, corpo CC0 do MakeHuman e as 3 poses.
set -e; cd "$(dirname "$0")"; python3 -m venv v; v/bin/pip -q install bpy==5.3.1 opencv-python-headless pillow OpenEXR
mkdir -p mh; B=https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data
curl -sfo mh/base.obj $B/3dobjs/base.obj
for f in rigs/default.mhskel rigs/default_weights.mhw targets/macrodetails/caucasian-male-young.target targets/macrodetails/universal-male-young-averagemuscle-averageweight.target targets/macrodetails/height/male-young-averagemuscle-averageweight-maxheight.target; do curl -sfo "mh/makehuman_data_$(echo $f | tr / _)" $B/$f; done
v/bin/python figura.py p1.blend '{"maoR":[0.33,0.40,1.74],"cabeca":[-4,-8]}'
v/bin/python figura.py p2.blend '{"maoR":[0.66,0.34,1.66],"cabeca":[4,-14],"tronco":-8}'
v/bin/python figura.py p3.blend '{"maoR":[0.52,0.16,1.08],"cotR":[0.5,-1,-0.3],"cabeca":[6,6],"tronco":4}'
# depois: bash faz.sh QUADRO ESCALA AMOSTRAS   (final: bash faz.sh 2 100 28)
