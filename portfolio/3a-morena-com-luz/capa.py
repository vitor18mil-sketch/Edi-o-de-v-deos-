from s3a import *
import s3a;_pal=s3a._pal
im=jan(claro(np.float32(q8('c',20))/255),0,0,1,1.05,.3,.3)*1.06;im=esc(im,.72,.40,.66);im=im*(1-.14*np.clip(((Xg-.5)**2*2+(Yg-.48)**2*1.4),0,1)[...,None])
im=_pal(im,'Morena',222,W/2,1010,99,None,'#FBF3E8',0,700,None,0,12,'c');im=_pal(im,'com luz.',222,W/2,1230,99,None,'#F0BE82',1,700,None,0,12,'c')
_c=os.getcwd();os.chdir('../sa');import monta_logo as m;im=m.marca(im,99);os.chdir(_c);im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.80)
os.makedirs('entrega',exist_ok=True);cv2.imwrite('entrega/capa_salao_real.png',np.uint8(np.clip(grao(im,1,.008),0,1)*255+.5))
