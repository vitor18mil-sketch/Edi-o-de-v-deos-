# explosoes de cor: moldes de pontos dobrados por redemoinhos, abertos no tempo da musica
import numpy as np,cv2
from numba import njit,prange
from nz import *
from mot import rampa,hx,ss,W,H,TAU
@njit(parallel=True,fastmath=True,cache=True)
def rolo(P,s,o,sd):
    n=len(P);R=np.empty((n,3),np.float32);e=.02
    for i in prange(n):
        x=P[i,0]*s+sd*3.17;y=P[i,1]*s-sd*1.73;z=P[i,2]*s+sd*.61
        ax=0.;ay=0.;az=0.
        dcy=(fbm(x+31,y+e,z,o)-fbm(x+31,y-e,z,o));dcz=(fbm(x+31,y,z+e,o)-fbm(x+31,y,z-e,o));dcx=(fbm(x+31+e,y,z,o)-fbm(x+31-e,y,z,o))
        dbx=(fbm(x+e,y+57,z,o)-fbm(x-e,y+57,z,o));dbz=(fbm(x,y+57,z+e,o)-fbm(x,y+57,z-e,o))
        dax=(fbm(x+e,y,z+83,o)-fbm(x-e,y,z+83,o));day=(fbm(x,y+e,z+83,o)-fbm(x,y-e,z+83,o));daz=(fbm(x,y,z+83+e,o)-fbm(x,y,z+83-e,o))
        dby=(fbm(x,y+57+e,z,o)-fbm(x,y+57-e,z,o))
        R[i,0]=(dcy-dbz)/(2*e);R[i,1]=(daz-dcx)/(2*e);R[i,2]=(dbx-day)/(2*e)
    return R
@njit(parallel=True,fastmath=True,cache=True)
def ruido(P,s,o,sd):
    n=len(P);R=np.empty(n,np.float32)
    for i in prange(n):R[i]=fbm(P[i,0]*s+sd,P[i,1]*s-sd,P[i,2]*s+2*sd,o)
    return R
class Molde:
    """nuvem de 1 unidade de raio que se dobra enquanto abre"""
    def __init__(m,n,sd,casca=.62,achata=1.):
        r=np.random.default_rng(sd);un=lambda k:(lambda v:v/np.linalg.norm(v,axis=1)[:,None])(r.normal(size=(k,3)))
        nj=520;J=un(nj);JL=np.clip(r.gamma(5,.17,nj),.35,1.5);n1,n2=int(n*.50),int(n*.36);n3=n-n1-n2                      # jatos, cascas finas, poeira
        j=r.choice(nj,n1,p=JL**2/np.sum(JL**2));u=r.random(n1)**.62;gr=(.010+.030*u+.055*np.exp(-((u-.93)/.09)**2));P1=J[j]*(u*JL[j])[:,None]+r.normal(size=(n1,3))*gr[:,None]
        d=un(n2);q=r.choice([.62,.80,.97],n2,p=[.22,.33,.45]);lo=1+.75*ruido(d.astype('f4'),1.5,4,sd+.5);P2=d*(q*lo*(1+.004*r.normal(size=n2)))[:,None]
        P3=un(n3)*(r.random(n3)**.5*.95)[:,None];P=(np.concatenate([P1,P2,P3])*np.array([1,1,achata])).astype('f4');q=np.linalg.norm(P,axis=1);d=P/(q[:,None]+1e-6);m.p=P;m.d=[]
        x=P.copy()
        for k,(s,a) in enumerate(((1.2,.42),(2.9,.24),(7.,.105),(17.,.040))):
            v=rolo(x,s,2,sd+k*7)*np.float32(a);m.d.append(v);x=x+v
        m.fim=x;f=ruido(x,1.8,4,sd+3);g=ruido(P,5.5,3,sd+9);m.w=(np.exp(3.2*f+1.6*g)*r.gamma(1.6,.6,n)*np.concatenate([np.full(n1,1.),np.full(n2,1.),np.full(n3,.55)])).astype('f4');m.w/=m.w.mean()
        h=ruido((d*(.75+.25*q[:,None])).astype('f4'),1.25,2,sd+20);m.h=np.clip(.5+h*1.55+r.normal(0,.02,n)+.16*(q-.7),0,1).astype('f4');m.r=r.random(n).astype('f4');m.q=q.astype('f4');m.dir=d.astype('f4')
        k=2600;m.fa=r.normal(size=(k,3));m.fa/=np.linalg.norm(m.fa,axis=1)[:,None];m.fv=r.uniform(.75,1.55,k);m.fh=r.random(k)
def abre(a,tau):return (1-np.exp(-np.maximum(a,0)/tau))
class Explosao:
    def __init__(e,t0,c,R,molde,cores,tau=.75,vida=2.2,giro=0.,forca=1.,quente='fff0c8',acha=1.,eixo=0.):
        e.t0=t0;e.c=np.asarray(c,float);e.R=R;e.m=molde;e.tau=tau;e.vida=vida;e.forca=forca;e.giro=giro;e.cor=None;e.pal=cores;e.q=hx(quente);e.acha=acha;e.eixo=eixo
        n=len(cores);e.ps=np.linspace(0,1,n)
    def brilho(e,t):
        a=t-e.t0
        if a<0:return 0.
        return e.forca*(np.exp(-a/.16)*1.0+.30*np.exp(-a/(e.vida*.55)))
    def pontos(e,t,o=None):
        a=t-e.t0
        if a<=0 or a>e.vida*3.4:return None
        m=e.m
        if e.cor is None:e.cor=rampa(m.h,e.pal,e.ps)
        def pos(a):
            r=abre(a,e.tau)+.055*a;g=np.clip(a/1.3,0,1)**.6;x=m.p*(1+.10*g)+m.d[0]*(.35+.75*g)+m.d[1]*(.25+.95*g)+m.d[2]*(.10+1.1*g)+m.d[3]*(1.3*g)
            x=x*np.float32(e.R*r);x[:,2]*=e.acha
            if e.giro:
                w=(e.giro*a/(1+.9*m.q)).astype('f4');c,s=np.cos(w),np.sin(w);x[:,0],x[:,1]=x[:,0]*c-x[:,1]*s,x[:,0]*s+x[:,1]*c
            return x
        x=pos(a)
        if a<.9:x=x+(pos(max(0,a-1/45.))-x)*m.r[:,None]                 # rastro do movimento
        k=np.exp(-a/.22);C=e.cor*np.float32(1-k*.85)+e.q*np.float32(k*.85)
        am=np.exp(-a/e.vida)*(1-np.exp(-a/.03));some=np.clip(1.35-a/(e.vida*2.6)*(.6+.8*m.r),0,1);w=m.w*np.float32(am*(1+2.2*k)*e.forca*(.55+1.0*abre(a,e.tau)**1.3))*some
        if o is not None:                                                # a metade da frente manda na cor
            v=np.asarray(o)-e.c;v=(v/np.linalg.norm(v)).astype('f4');f=(x@v)/np.float32(e.R*max(abre(a,e.tau),.05));w=w*np.clip(.62+.62*f,.10,1.5)
        return (x+e.c).astype('f4'),C.astype('f4'),w.astype('f4')
    def faiscas(e,t):
        a=t-e.t0
        if a<=0 or a>1.7:return None
        m=e.m;S=40;u=np.linspace(0,1,S);aa=np.maximum(a-u*.10*(1+a),0)[None]           # traço
        r=e.R*(1.0*abre(aa,e.tau*.62)*m.fv[:,None]+.06*aa);P=m.fa[:,None]*r[...,None];P[...,2]-=.0;C=rampa(m.fh,e.pal,e.ps)[:,None]*.55+.45*hx('ffffff')
        w=(1-u)[None]**1.5*np.exp(-a/.5)*(m.fh[:,None]*.9+.3)*e.forca*(.6+.4*np.sin(a*40+m.fh[:,None]*90))
        return (P.reshape(-1,3)+e.c).astype('f4'),np.repeat(C,S,1).reshape(-1,3).astype('f4'),np.broadcast_to(w,(len(m.fa),S)).reshape(-1).astype('f4')
@njit(parallel=True,fastmath=True,cache=True)
def splat2(P,o,M,f,C,w,k,Z,B,b4,T,zg):
    """pontos nitidos em B; os de perto viram gas em b4 (1/4)"""
    H,W=Z.shape;n=len(P);q=n//T+1;h4,w4=b4.shape[1:3]
    for t in prange(T):
        for i in range(t*q,min(n,(t+1)*q)):
            if w[i]<=1e-5:continue
            a=P[i,0]-o[0];b=P[i,1]-o[1];c=P[i,2]-o[2];z=M[2,0]*a+M[2,1]*b+M[2,2]*c
            if z<.35:continue
            X=W/2+f*(M[0,0]*a+M[0,1]*b+M[0,2]*c)/z;Y=H/2+f*(M[1,0]*a+M[1,1]*b+M[1,2]*c)/z
            if not(X>=0 and Y>=0 and X<W-1 and Y<H-1):continue
            x=int(X);y=int(Y)
            if z>Z[y,x]:continue
            v=w[i]*k/(z*z)*min(1.,(z-.35)/2.5);v=min(v,.6);g=1. if z<zg*.5 else(zg/z-1. if z<zg else 0.);g=max(.30,min(1.,g))
            u=X/4;l=Y/4;x4=min(w4-2,int(u));y4=min(h4-2,int(l));fx=u-x4;fy=l-y4;vg=v*g/16.
            for j in range(3):
                q_=C[i,j]*vg;b4[t,y4,x4,j]+=q_*(1-fx)*(1-fy);b4[t,y4,x4+1,j]+=q_*fx*(1-fy);b4[t,y4+1,x4,j]+=q_*(1-fx)*fy;b4[t,y4+1,x4+1,j]+=q_*fx*fy
            v*=1-g
            if v<=0:continue
            fx=X-x;fy=Y-y
            for j in range(3):
                q_=C[i,j]*v;B[t,y,x,j]+=q_*(1-fx)*(1-fy);B[t,y,x+1,j]+=q_*fx*(1-fy);B[t,y+1,x,j]+=q_*(1-fx)*fy;B[t,y+1,x+1,j]+=q_*fx*fy
def solta(L,c,Z,k=1.,zg=14.,T=2):
    B=np.zeros((T,H,W,3),'f4');b=np.zeros((T,H//4,W//4,3),'f4');u=False
    for P,C,w,kk in L:splat2(P,c.o.astype('f4'),c.M,np.float32(c.f),C,w,np.float32(k*kk),Z.astype('f4'),B,b,T,np.float32(zg));u=True
    if not u:return None
    g=b.sum(0);g=cv2.GaussianBlur(g,(0,0),1.6)*.72+cv2.GaussianBlur(g,(0,0),7)*.28;return B.sum(0)+cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
