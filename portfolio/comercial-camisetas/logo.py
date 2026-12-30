# recorta a logo oficial do fundo creme, sem redesenhar: transparencia pela distancia ao fundo e cor original
import cv2,numpy as np
from estampa import esr
im=cv2.imread('fotos/perfil.jpg')
k=im.shape[1]/900;c=im[int(622*k):int(944*k),int(196*k):int(738*k)]
x=esr(c)*.75+cv2.resize(c,None,fx=4,fy=4,interpolation=2).astype('f4')*.25;x=cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).clip(0,255)
h,w=x.shape[:2];s=cv2.resize(x,(w//4,h//4),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1')
# o que esta fora do circulo do perfil nao conta
Y0,X0=np.mgrid[:h,:w].astype('f4');esc=2*k;cx,cy,r=(450-196)*esc,(794.5-622)*esc,296*esc;R=np.hypot(X0-cx,Y0-cy);fora=(R>r-7).astype('f4');fs=cv2.resize(fora,(w//4,h//4),interpolation=cv2.INTER_AREA)>0
g=s.astype('f4');lum=g.mean(2);n=((lum>cv2.dilate(lum*(~fs),np.ones((41,41)))-9)&~fs).astype('f4');n=cv2.erode(n,np.ones((3,3)))
f=cv2.GaussianBlur(g*n[...,None],(0,0),12)/np.maximum(cv2.GaussianBlur(n,(0,0),12),1e-4)[...,None];bg=cv2.resize(f,(w,h),interpolation=2)
q=x/np.maximum(bg,1)   # quanto a logo muda a cor do papel: vira tinta em qualquer superficie clara
viz=cv2.GaussianBlur(cv2.dilate(((1-q.min(2)>.10)&(fora<1)).astype('f4'),np.ones((25,25))),(0,0),6)*np.clip((r-7-R)/6,0,1);q=1+(q-1)*np.clip(viz,0,1)[...,None]
ys,xs=np.where((1-q.min(2))>.12);y0,y1,x0,x1=ys.min()-30,ys.max()+30,xs.min()-20,xs.max()+20;y0,x0=max(y0,0),max(x0,0)
q=q[y0:y1,x0:x1].clip(0,1.12).astype('f4');np.save('logo.npy',q);print(q.shape,fs.mean())
cc=x[y0:y1,x0:x1];cv2.imwrite('q.jpg',np.vstack([cc,(q*np.float32([219,226,239])).clip(0,255)]))
