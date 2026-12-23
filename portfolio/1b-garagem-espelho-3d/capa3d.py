# capa: a mesma câmera, carro sujo e carro limpo, sem ferramentas. REC=1 refaz só o miolo da roda
import sys,os;sys.argv=['x'];sys.path.insert(0,'3d');from filme import *
M=fora_();cam=pronto(1080,1920,40,.10);c=A.camera(.95);cam.location=c[0];r=bpy.context.scene.render
if os.environ.get('REC'):r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.22,.68,.30,.62
for nome,o in(('suja',1.2),('limpa',11.6)):
    for n in('pin','luva','toa'):some(M[n],True)
    grava();A.estado(M,o,cam);cam.location=c[0]
    filma(cam,*c,f'{os.getcwd()}/capa_{nome}.png')
