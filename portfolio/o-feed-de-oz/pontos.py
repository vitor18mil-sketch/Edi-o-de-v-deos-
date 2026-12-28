# motor de pontos: tudo e feito dos simbolos do feed (coracao, balao, aviaozinho). Pintor de tras para a frente.
import numpy as np,cv2,math
from numba import njit
W,H=1080,1920;TAU=2*math.pi
COR,BAL,AVI,PTO=0,1,2,3
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# ---------- atlas: 4 simbolos x 24 giros x tamanhos
NR=24;TAM=np.unique(np.round(1.6*1.12**np.arange(0,43)).astype(int));TAM=TAM[TAM>=2]
def _mestre(k,n=256):
    y,x=np.mgrid[0:n,0:n].astype(np.float32);x=(x-n/2+.5)/(n/2);y=(y-n/2+.5)/(n/2);a=np.zeros((n,n),np.uint8);p=lambda L:np.int32([[((u+1)/2*n),((v+1)/2*n)] for u,v in L])
    if k==COR:
        t=np.linspace(0,TAU,200);cv2.fillPoly(a,[p(zip(.052*16*np.sin(t)**3,-.052*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))-.02))],255)
    elif k==BAL:
        a[((x/.80)**2+((y+.06)/.72)**2)<1]=255;cv2.fillPoly(a,[p([(-.62,.18),(-.70,.86),(-.02,.56)])],255)
        for u in(-.36,0,.36):cv2.circle(a,tuple(p([(u,-.06)])[0].tolist()),int(.105*n/2),0,-1)
    elif k==AVI:
        cv2.fillPoly(a,[p([(.88,-.80),(-.86,-.12),(-.22,.14)])],255);cv2.fillPoly(a,[p([(.88,-.80),(-.10,.24),(.26,.86)])],255)
    else:a[(x*x+y*y)<.62]=255
    return a
M_=[_mestre(k) for k in range(4)];DES,OFF=[],np.zeros((4,NR,len(TAM)),np.int64);_o=0
for k in range(4):
    for r in range(NR):
        g=cv2.warpAffine(M_[k],cv2.getRotationMatrix2D((127.5,127.5),-r*360/NR,.92),(256,256),flags=cv2.INTER_AREA)
        for i,s in enumerate(TAM):q=cv2.resize(g,(int(s),int(s)),interpolation=cv2.INTER_AREA).astype(np.float32)/255;OFF[k,r,i]=_o;DES.append(q.ravel());_o+=s*s
ATL=np.concatenate(DES)
@njit(cache=True,fastmath=True)
def _pinta(I,Z,X,Y,D,S,C,A,K,R,B,ordem,ATL,OFF,TAM,NR):
    h,w=I.shape[:2]
    for j in ordem:
        s=S[j]
        if s<.35:continue
        i=np.searchsorted(TAM,s)
        if i>=len(TAM):i=len(TAM)-1
        if i>0 and s-TAM[i-1]<TAM[i]-s:i-=1
        t=TAM[i];f=min(1.,(s/t)**2) if s<t else 1.
        x0=int(round(X[j]-t/2));y0=int(round(Y[j]-t/2))
        if x0>=w or y0>=h or x0+t<=0 or y0+t<=0:continue
        if B[j]>0:                                   # fundo escuro atras do simbolo: esconde o que esta depois dele
            r=t*.72;cx=X[j];cy=Y[j]
            for y in range(max(0,int(cy-r)),min(h,int(cy+r)+1)):
                for x in range(max(0,int(cx-r)),min(w,int(cx+r)+1)):
                    d=((x-cx)**2+(y-cy)**2)/(r*r)
                    if d<1:
                        b=B[j]*(1-d*d)*A[j]
                        for c in range(3):I[y,x,c]*=1-b*(1-C[j,c]*.10)
        o=OFF[K[j],R[j]%NR,i]
        for y in range(max(0,y0),min(h,y0+t)):
            for x in range(max(0,x0),min(w,x0+t)):
                m=ATL[o+(y-y0)*t+x-x0]*A[j]*f
                if m>.004:
                    for c in range(3):I[y,x,c]=I[y,x,c]*(1-min(m,1.))+C[j,c]*m
                    if m>.3 and D[j]<Z[y,x]:Z[y,x]=D[j]
class Cam:
    def __init__(s,pos,alvo,f,rol=0,W=W,H=H):
        s.p=np.array(pos,float);z=np.array(alvo,float)-s.p;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(z,x);c,q=math.cos(rol),math.sin(rol);s.x,s.y=x*c+y*q,y*c-x*q;s.z=z;s.f=f*H;s.W,s.H=W,H
    def ve(s,P):v=P-s.p;d=v@s.z;e=np.maximum(d,1e-3);return s.W/2+s.f*(v@s.x)/e,s.H/2+s.f*(v@s.y)/e,d
class Nuvem:
    # junta partes: posicao, cor (0 a 1+, BGR), tamanho no mundo, simbolo, giro, alfa, fundo
    def __init__(s,sem=1):s.L=[];s.r=np.random.default_rng(sem)
    def poe(s,P,C,T,K=None,R=None,A=1.,B=0.):
        P=np.asarray(P,float).reshape(-1,3);n=len(P);e=lambda v,k=():np.broadcast_to(np.asarray(v,float),(n,)+k).copy()
        K=s.r.choice([COR,BAL,AVI],n,p=[.36,.36,.28]) if K is None else np.broadcast_to(K,(n,)).copy();R=s.r.integers(-1,2,n) if R is None else np.broadcast_to(R,(n,)).copy()
        s.L.append((P,e(C,(3,)),e(T),K.astype(np.int64),R.astype(np.int64),e(A),e(B)))
    def tudo(s):return [np.concatenate([l[i] for l in s.L]) for i in range(7)]
def desenha(I,cam,N,nev=None,minpx=2.2,maxpx=190):
    P,C,T,K,R,A,B=N.tudo() if isinstance(N,Nuvem) else N;X,Y,D=cam.ve(P);v=(D>.05)&(X>-200)&(X<cam.W+200)&(Y>-200)&(Y<cam.H+200);P,C,T,K,R,A,B,X,Y,D=[q[v] for q in(P,C,T,K,R,A,B,X,Y,D)];S=cam.f*T/D
    if nev:c,a,b=nev;g=np.clip((D-a)/(b-a),0,1)[:,None];C=C*(1-g)+np.array(c)*g
    A=A*np.clip(S/minpx,0,1)**1.6*np.clip((maxpx*1.5-S)/(maxpx*.5),0,1);S=np.maximum(S,minpx);Z=np.full(I.shape[:2],1e9,np.float32)
    _pinta(I,Z,X,Y,D.astype(np.float32),S,C.astype(np.float32),A.astype(np.float32),K,R,B.astype(np.float32),np.argsort(-D),ATL,OFF,TAM.astype(np.int64),NR);return Z
# ---------- formas
def placa(o,u,v,passo,r,tr=.25):
    # grade de pontos num quadrilatero, com leve desarrumacao; devolve posicao e coordenadas 0..1
    o,u,v=[np.array(q,float) for q in(o,u,v)];n,m=max(2,int(np.linalg.norm(u)/passo)),max(2,int(np.linalg.norm(v)/passo));a,b=np.meshgrid((np.arange(n)+.5)/n,(np.arange(m)+.5)/m,indexing='ij');a=a+(b*m%2-.5)*0;a=a.ravel()+r.uniform(-tr,tr,n*m)/n;b=b.ravel()+r.uniform(-tr,tr,n*m)/m;return o+a[:,None]*u+b[:,None]*v,a,b
def luz(n,l=(-.55,-.62,.56),amb=.22):n=np.array(n,float);l=np.array(l);l=l/np.linalg.norm(l);return amb+(1-amb)*max(float(n@l),0)
def acaba(I,brilho=.5,grao=.012,sem=0,vin=.30,sat=1.05):
    h,w=I.shape[:2];L=np.clip(I-.35,0,3)
    def bl(a,q):d=max(1,int(q/4));return cv2.resize(cv2.GaussianBlur(cv2.resize(a,(w//d,h//d),interpolation=cv2.INTER_AREA),(0,0),q/d),(w,h),interpolation=cv2.INTER_LINEAR)
    I=I+brilho*(bl(L,7)*.55+bl(L,28)*.6+bl(L,95)*.6);I=np.where(I<.7,I,.7+.3*np.tanh((I-.7)/.3));Y=I@np.array([.07,.72,.21],np.float32);I=Y[...,None]+(I-Y[...,None])*sat
    y,x=np.mgrid[0:h,0:w].astype(np.float32);I=I*(1-vin*(((x/w-.5)/.62)**2+((y/h-.5)/.66)**2))[...,None].clip(.1,1);I=I+np.random.default_rng(sem).normal(0,grao,(h,w,1));return (np.clip(I,0,1)**(1/1.08)*255).round().astype(np.uint8)
