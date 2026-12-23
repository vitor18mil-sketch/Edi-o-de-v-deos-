# onde ficam, na tela, as bordas da massa gasta e da nova (para a medida acompanhar a câmera)
from bancada import *
import json
from bpy_extras.object_utils import world_to_camera_view as wv
c=cena('p2');s=bpy.context.scene;s.render.resolution_x,s.render.resolution_y=864,1536;O=[]
G_={o.name:o for o in bpy.data.objects if o.type=='EMPTY'}
for f in range(113):
    camera(c,'p2',f/112);bpy.context.view_layer.update();l=[]
    for n,e in(('v',.055),('n',.235)):
        for y in(0,e):
            a=AM+.20;q=wv(s,c,G_[n].matrix_world@V((1.87*cos(a),y,1.87*sin(a))));l.append((q.x*1080,(1-q.y)*1920))
        for r in(-.42,.42):q=wv(s,c,G_[n].matrix_world@V((1.6*cos(AM+r),e/2,1.6*sin(AM+r))));l.append((q.x*1080,(1-q.y)*1920))
    O.append(l)
json.dump(O,open('pontos.json','w'));print(O[0],O[112])
