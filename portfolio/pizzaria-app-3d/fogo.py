# pizza no forno: foto real com o fogo se mexendo (fluxo para cima só nas chamas), cintilação e avanço
import cv2,numpy as np,os
a=cv2.imread('f/forno.jpg').astype('f4');H0,W0=a.shape[:2];s=1080/2250;b=cv2.resize(a,None,fx=s*1.12,fy=s*1.12,interpolation=cv2.INTER_AREA);h,w=b.shape[:2]
yy,xx=np.mgrid[0:h,0:w].astype('f4');k=1.12
# chamas: laranja e claras, na faixa do fundo do forno
hs=cv2.cvtColor(b/255,cv2.COLOR_BGR2HSV);m=((hs[...,2]>.28)&(hs[...,0]<48)&(hs[...,1]>.45)).astype('f4');fx=np.clip((yy-h*.17)/(h*.03),0,1)*np.clip((h*.43-yy)/(h*.03),0,1);m=cv2.GaussianBlur(cv2.dilate(m*fx,np.ones((25,25))),(0,0),14);m=m*fx
rng=np.random.default_rng(3);def_=lambda n,sc:cv2.GaussianBlur(rng.standard_normal((n,w)).astype('f4'),(0,0),sc)
N1=def_(h*3,26);N1/=N1.std();N2=def_(h*3,11);N2/=N2.std();N3=def_(h*3,34);N3/=N3.std()
fundo=b.copy();os.makedirs('q/fogo',exist_ok=True)
for f in range(62):
    t=f/30;u=(yy+t*430)%(h*2.9);v=(yy+t*640)%(h*2.9);A=cv2.remap(N1,xx,u,1);B=cv2.remap(N2,xx,v,1);C=cv2.remap(N3,xx,u,1)
    r=cv2.remap(b,xx+(A*13+B*5)*m,yy+(C*22+B*6)*m,1,borderMode=cv2.BORDER_REPLICATE)
    r=b*(1-m[...,None])+r*m[...,None]*(1+.22*A[...,None]*m[...,None])
    fl=1+.05*np.sin(t*31)+.035*np.sin(t*47+1);r*=1+(fl-1)*np.clip((h*.62-yy)/(h*.3),0,1)[...,None]*1.2
    z=(1+.085*(t-.12*t*t))/k;M=np.float32([[z,0,540-w/2*z],[0,z,1060-h*.587*z]]);o=cv2.warpAffine(r,M,(1080,1920),flags=cv2.INTER_CUBIC,borderValue=0)
    x=(o/255).clip(0,1);l=x@np.float32([.11,.59,.3]);x=(l[...,None]+(x-l[...,None])*1.32).clip(0,1);g=np.exp(-(((np.arange(1920)-1010)/210.)**2))[:,None,None].astype('f4');fk=.5+.5*np.sin(t*23)*np.sin(t*9+1);x=x**.90*np.float32([.84,.96,1.08]);x=1-(1-x.clip(0,1))*(1-g*(l[...,None]**.8)*np.float32([.02,.13,.30])*(.45+.75*fk))
    y0=M[1,2];y1=y0+h*z;Y=np.arange(1920);fd=np.clip((Y-y0)/160,0,1)*np.clip((y1-Y)/330,0,1);x*=fd[:,None,None]
    cv2.imwrite(f'q/fogo/{f:03d}.jpg',(x*255).clip(0,255).astype('u1'),[1,95])
