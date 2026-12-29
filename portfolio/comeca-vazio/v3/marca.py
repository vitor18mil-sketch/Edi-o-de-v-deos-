# assinatura: logo oficial com as cores exatas, acesa por cima da ultima cena (sem correcao de cor)
import cv2,numpy as np,os
S=s0=24.48+3*.48667;L=cv2.imread('v/logo-com-nome-fundo-escuro.png',-1).astype('f4')/255;A=cv2.imread('v/arroba.png',-1).astype('f4')/255
E=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2
c=lambda x:min(1,max(0,x))
os.makedirs('v/mq',exist_ok=True)
def poe(q,I,x,y,w,rev,lumi):
    h=int(w*I.shape[0]/I.shape[1]);J=I.copy();J[...,:3]*=J[...,3:];J=cv2.resize(J,(int(w),h),interpolation=3);X=np.linspace(0,1,int(w))[None,:]+np.linspace(0,.12,h)[:,None];p=rev*1.4-.14
    r=np.clip((p-X)/.14,0,1)[...,None];b=np.exp(-((p-.05-X)/.07)**2)[...,None]*(1-c((rev-.8)/.2));a=J[...,3:]*r;cor=J[...,:3]*r+J[...,3:]*b*np.array([1,.8,.92])*.55*r
    H,W=q.shape[:2];G=np.zeros((H,W,1),'f4');C=np.zeros((H,W,3),'f4');yy,xx=int(y-h/2),int(x-w/2);G[yy:yy+h,xx:xx+int(w)]=a;C[yy:yy+h,xx:xx+int(w)]=cor
    so=cv2.GaussianBlur(cv2.resize(G,(270,480)),(0,0),9);so=cv2.resize(so,(W,H))[...,None];gl=cv2.GaussianBlur(cv2.resize(C,(270,480)),(0,0),7);gl=cv2.resize(gl,(W,H))
    q=q*(1-np.clip(so*1.1,0,.6));q=q+gl*lumi*(1-q);return q*(1-G)+C
for n in range(777,876):
    q=cv2.imread(f'v/q/{n:04d}.jpg')
    if q is None:continue
    t=n/30-s0;q=q.astype('f4')/255
    if t>0:q=poe(q,L,540,905,820+50*(1-(1-c(t/2.6))**3),E(c(t/.55)),.35+.5*np.exp(-max(0,t-.4)*4))
    if t>.12:q=poe(q,A,540,1022,640,E(c((t-.12)/.5)),.15)
    cv2.imwrite(f'v/mq/{n:04d}.jpg',np.clip(q*255+.5,0,255).astype('u1'),[1,97])
