from s3c import *
im=base(893);im=brilho(im,1,98);im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,-215]]),(W,H),borderMode=1);im=esc(im,.86,.46,.64);im=im*(1-.14*np.clip(((Xg-.5)**2*2+(Yg-.48)**2*1.4),0,1)[...,None])
P=s3a._pal
im=P(im,'De volta',168,W/2,1118,99,None,'#FBF3E8',0,700,None,0,12,'c');im=P(im,'à sua luz.',168,W/2,1288,99,None,'#F0BE82',1,700,None,0,12,'c')
os.chdir('../sa');import monta_logo as m;im=m.marca(im,99);os.chdir(AQ);im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.80)
os.makedirs('entrega',exist_ok=True);cv2.imwrite('entrega/capa_salao_comercial.png',np.uint8(np.clip(grao(im,1,.008),0,1)*255+.5))
