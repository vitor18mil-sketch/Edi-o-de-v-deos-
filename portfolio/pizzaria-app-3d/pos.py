# amplia o render físico e devolve o detalhe fino das letras a partir da textura original
import cv2,numpy as np,json,sys,os
from scipy.interpolate import griddata
W,H=1080,1920;yy,xx=np.mgrid[0:H,0:W].astype('f4')
def lp(a,s=2.0):return cv2.GaussianBlur(cv2.resize(cv2.resize(a,(605,1075),interpolation=3),(W,H),interpolation=2),(0,0),s)
def detalhe(T,M):return (T-lp(T))*M[...,None]
def veloc(d,e,k):
    if e is None:return 0
    a,b=np.array(d[k]),np.array(e[k]);return float(np.abs(a-b).max())
def ler(f):
    p=f'pl/{f:04d}.json';return json.load(open(p)) if os.path.exists(p) else None
def faz(f):
    a=cv2.imread(f'pl/{f:04d}.png');d=ler(f);r=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f4')
    if 'tela' in d:
        n=ler(f+1) or ler(f-1);v=veloc(d,n,'tela') if n else 0;g=max(0,1-v/9)
        if g>0:
            u=cv2.imread(f'ui/{f:04d}.png');u=cv2.resize(u,(780,1676),interpolation=3) if np.ptp(np.array(d['tela'])[:,0])<900 else u;h,w=u.shape[:2];Mx=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(d['tela']));T=cv2.warpPerspective(u,Mx,(W,H),flags=cv2.INTER_AREA).astype('f4');M=cv2.warpPerspective(np.full((h,w),255,'u1'),Mx,(W,H)).astype('f4')/255;M=cv2.erode(M,np.ones((9,9)))
            for p in d['pratos']:cv2.fillConvexPoly(M,cv2.convexHull(np.int32(np.clip(p,-5000,5000))),0)
            r+=detalhe(T,cv2.GaussianBlur(M,(0,0),2))*.95*g
    elif 'papel' in d:
        n=ler(f+1) or ler(f-1);v=float(np.median(np.abs(np.array(d['papel'])-np.array(n['papel'])).max(1))) if n else 0;g=max(0,1-v/14)
        if g>0:
            P=np.array(d['papel']);NX,NY=12,150;uv=np.array([(i/NX,1-j/NY) for j in range(NY+1) for i in range(NX+1)]);k=P[:,1]>250;vis=(P[:,1]<1950)&k;st=1 if f/30>=22.56 else 0;X=cv2.imread(f'tx/papel{st}.png');X=cv2.resize(X,(800,1400),interpolation=3)
            # só o trecho já fora da impressora
            y0=[];s=slice(None);gx=griddata(P[vis],uv[vis],(xx[::4,::4],yy[::4,::4]),method='linear').astype('f4');ok=np.isfinite(gx[...,0]).astype('f4');gx=np.nan_to_num(gx);gu=cv2.resize(gx,(W,H),interpolation=1);M=(cv2.resize(ok,(W,H),interpolation=1)>.99).astype('f4');M=cv2.erode(M,np.ones((13,13)));T=cv2.remap(X,gu[...,0]*799,gu[...,1]*1399,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('f4')
            # fenda: nada acima da linha em que o papel aparece
            if d.get('car'):cv2.fillConvexPoly(M,cv2.convexHull(np.int32(np.clip(d['car'],-5000,5000))),0)
            Tl=lp(T);som=np.clip(cv2.GaussianBlur(r,(0,0),14)/np.maximum(cv2.GaussianBlur(Tl,(0,0),14),8),0,1.2);M*=(cv2.GaussianBlur(np.abs(r-Tl*som).mean(2),(0,0),5)<38);r+=(T-Tl)*som*cv2.GaussianBlur(M,(0,0),2)[...,None]*.95*g
    os.makedirs('plf',exist_ok=True);cv2.imwrite(f'plf/{f:04d}.jpg',np.clip(r,0,255).astype('u1'),[1,96])
def cauda(q=693,fim=727):
    # comanda parada: avanço suave sobre o último quadro
    b=cv2.imread(f'plf/{q:04d}.jpg')
    for f in range(q+1,fim+1):
        u=(f-q)/30;z=1+.022*u*u/(u+.35);M=np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]);cv2.imwrite(f'plf/{f:04d}.jpg',cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),[1,96])
if __name__=='__main__':
    if sys.argv[1]=='cauda':cauda();sys.exit()
    for x in sys.argv[1:]:
        a=[int(v) for v in x.split('-')]
        for f in range(a[0],a[-1]+1):
            if os.path.exists(f'pl/{f:04d}.png'):faz(f)
