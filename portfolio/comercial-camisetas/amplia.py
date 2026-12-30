import sys,cv2,numpy as np
from estampa import esr
U='fotos/'
D=dict(nk='azul',di='cinza_azul',ad='grafite',hb='preta',ve='verde')
k=sys.argv[1]
if k in D:
    a=cv2.imread(U+D[k]+'-image.jpg');F=esr(a)*.8+cv2.resize(a,None,fx=4,fy=4,interpolation=2).astype('f4')*.2;cv2.imwrite(k+'_x4.png',F.clip(0,255).astype('u1'))
else:   # recortes reais
    f,(x0,y0,x1,y1)=dict(rdi=('real_cinza_azul',(770,880,950,1090)),rad=('real_grafite',(300,430,850,1330)),rhb=('real_preta',(380,790,840,940)))[k];cv2.imwrite(k+'_x4.png',esr(cv2.imread(U+f+'-image.jpg')[y0:y1,x0:x1]).clip(0,255).astype('u1'))
