# finalização: reflexo bege -> lilás, borrão na queda, ampliação, nitidez e grão fino
import cv2,numpy as np,os,sys
from concurrent.futures import ThreadPoolExecutor as T
cv2.setNumThreads(1);E,S='fim','pos';os.makedirs(S,exist_ok=True);L=lambda q:cv2.imread(f'{E}/{q:04d}.png').astype(np.float32)/255
MAN=np.float32([[534,147,535,20,24],[536,146,538,23,29],[540,145,528,26,30],[544,133,525,34,32],[548,121,523,40,33],[552,117,519,44,38],[556,117,517,44,38],[560,116,515,44,39],[564,116,513,43,39],[569,117,510,43,40]])
def tapa(a,q):# apaga o reflexo solto que parecia mancha: fundo = superfície lisa ajustada só na pintura em volta
    x,y,rx,ry=[float(np.interp(q,MAN[:,0],MAN[:,i])) for i in(1,2,3,4)];x0,y0,x1,y1=int(x-60),int(y-42),int(x+85),int(y+75);r=a[y0:y1,x0:x1];Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);e=((X-x)/rx)**2+((Y-y)/ry)**2;u,v=(X-x)/60,(Y-y)/60
    l=r.mean(2);ok=(e>1.05)&(l>.20)&(l<.40)&(r[...,0]-r[...,1]>.28);ok=cv2.erode(ok.astype(np.uint8),np.ones((5,5)))>0;P=np.stack([np.ones_like(u),u,v,u*u,u*v,v*v],-1)
    for _ in range(3):c=np.linalg.lstsq(P[ok],r[ok],rcond=None)[0];f=P@c;ok&=np.abs(r-f).mean(2)<.03
    m=np.clip((1.45-e)/.45,0,1);m=(m*m*(3-2*m)*np.clip((q-549.5)/3,0,1)).astype(np.float32)[...,None];a=a.copy();a[y0:y1,x0:x1]=r*(1-m)+np.minimum(r,f.astype(np.float32)+.004)*m;return a
def um(q):
    a=L(q)
    if 550<=q<570:a=tapa(a,q)
    if 270<=q<315:# primeiro plano do tapete, fora de foco: tira a tremida do ruído
        fr=[L(k) for k in range(max(270,q-4),min(314,q+4)+1)];b=cv2.GaussianBlur(sum(fr)/len(fr),(0,0),13);h=a.shape[0];m=np.clip((np.arange(h)/h-.63)/.13,0,1);m=(m*m*(3-2*m)).astype(np.float32)[:,None,None];a=a*(1-m)+b*m
    if 518<=q<570:# lateral limpa: tira o calor do reflexo
        h,w=a.shape[:2];rg=np.zeros((h,w),np.float32);rg[int(.19*h):int(.47*h),int(.54*w):]=1;rg=cv2.GaussianBlur(rg,(0,0),22);m=(cv2.GaussianBlur(np.clip((a[...,2]-a[...,0])/.10+1.7,0,1),(0,0),9)*rg)[...,None];y=a.mean(2,keepdims=True);a=a*(1-m)+(y*np.float32([1.30,.80,.96]))*m
    if q<10:# queda: borrão pelo movimento real entre quadros
        b=cv2.imread(f'{E}/{q+1:04d}.png');g=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY);f=cv2.DISOpticalFlow_create(2).calc(g(cv2.imread(f'{E}/{q:04d}.png')),g(b),None);f=cv2.GaussianBlur(np.clip(f,-60,60),(0,0),9);h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));a=sum(cv2.remap(a,X+f[...,0]*k,Y+f[...,1]*k,1,borderMode=cv2.BORDER_REPLICATE) for k in map(float,np.linspace(-.25,.25,9)))/9
    a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4);d=a-cv2.GaussianBlur(a,(0,0),1.6);d*=np.clip(np.abs(d)/.006,0,1);a=a+.55*np.clip(d,-.12,.12)
    n=np.random.default_rng(q).normal(0,1,(1920,1080,1)).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),.7)[...,None];a=a+n*.011*(1-.5*a.mean(2,keepdims=True))
    cv2.imwrite(f'{S}/{q:04d}.jpg',np.clip(a*255+.5,0,255).astype(np.uint8),[1,97])
qs=[int(x) for x in sys.argv[1:]] or [q for q in range(660) if not os.path.exists(f'{S}/{q:04d}.jpg')]
with T(4) as t:list(t.map(um,qs))
print(len(qs))
