from monta import *
im=tresd(283)
im=im*(1+.28*np.clip(1-im,0,1));im=halo(im,.3);im=im*(1-.55*sm_(Yg,.44,.70)[...,None]);im=im*(1-.28*np.clip(((Xg-.5)**2*2.2+(Yg-.48)**2*1.5),0,1)[...,None])
im=pal(im,'Luz fio',200,W/2,1058,99,al='c');im=pal(im,'a fio.',200,W/2,1258,99,c='#F0BE82',it=1,al='c')
import monta_logo as m;im=m.marca(im,99);im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.78)
os.makedirs('entrega',exist_ok=True);cv2.imwrite('entrega/capa_salao_animado.png',np.uint8(np.clip(grao(im,1),0,1)*255+.5))
