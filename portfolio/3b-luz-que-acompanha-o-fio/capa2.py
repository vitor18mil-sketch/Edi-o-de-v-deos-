from real import *
im=moca(258,201.0,None,1,1.,zm=1.02);im=pontos(im,260);im=halo(np.clip(im,0,None),.15);m_=im.max(2,keepdims=True);im=im*(np.where(m_>.86,.86+.14*np.tanh((m_-.86)/.30),m_)/np.maximum(m_,1e-4)*.5+np.minimum(1,1/np.maximum(m_,1e-4))*.5);im=im*(1-.72*sm_(Yg,.42,.64)[...,None]);im=im*(1-.28*np.clip(((Xg-.5)**2*2.2+(Yg-.48)**2*1.5),0,1)[...,None])
im=pal(im,'Luz fio',196,W/2,1066,99,al='c');im=pal(im,'a fio.',196,W/2,1262,99,c='#F0BE82',it=1,al='c')
import monta_logo as m;im=m.marca(im,99);im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.78)
cv2.imwrite('entrega2/capa_salao_animado.png',np.uint8(np.clip(grao(im,1),0,1)*255+.5))
