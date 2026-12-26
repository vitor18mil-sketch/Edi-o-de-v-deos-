# render -> pintura: pinceladas (Kuwahara anisotropico) + traco de nanquim + papel.  pinta.py entrada saida
import sys,numpy as np,cv2,OpenEXR,time
e,s=sys.argv[1:3];I=cv2.imread(e+'.png').astype(np.float32)/255;H,W=I.shape[:2];k=W/1080
ch={k:v for p in OpenEXR.File(e+'.exr').parts for k,v in p.channels.items()}
def acha(p):
    for n,c in ch.items():
        if p in n:return c.pixels
    raise KeyError(p+str(list(ch)))
N=acha('Normal');N=N if N.ndim==3 else np.dstack([acha('Normal.'+q) for q in 'XYZ'])
Z=acha('Depth');Z=Z[...,0] if Z.ndim==3 else Z;O=acha('Object Index');O=np.round(O[...,0] if O.ndim==3 else O)
rm=lambda a,x,y,*p,**q:cv2.remap(a.astype(np.float32),x.astype(np.float32),y.astype(np.float32),*p,**q)
def ruido(e,s=0):
    r=np.random.default_rng(s);return cv2.resize(r.normal(0,1,(int(H/e/k)+2,int(W/e/k)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def kuwa(I,R,alfa=1.0,q=8.):
    g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY);gx=cv2.Sobel(g,5,1,0);gy=cv2.Sobel(g,5,0,1);b=lambda a:cv2.GaussianBlur(a,(0,0),3.2*k)
    E,F,G=b(gx*gx),b(gx*gy),b(gy*gy);d=np.sqrt((E-G)**2+4*F*F)+1e-9;th=.5*np.arctan2(2*F,E-G)+np.pi/2;A=np.clip(d/(E+G+1e-5),0,1);sx=1+A*alfa;sy=1/sx;c,sn=np.cos(th),np.sin(th)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);M=np.zeros((8,H,W,3),np.float32);M2=np.zeros((8,H,W),np.float32);SW=np.zeros(8,np.float32);J=np.dstack([I,(I**2).sum(2)])
    for r in np.linspace(R/4.5,R,5):
        for i in range(24):
            a=i/24*2*np.pi+r;u,v=r*np.cos(a),r*np.sin(a);U,V_=u*sx,v*sy;q_=rm(J,xx+(U*c-V_*sn).astype(np.float32),yy+(U*sn+V_*c).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);t=int((a%(2*np.pi))/(2*np.pi)*8)%8;w=np.exp(-(r/R)**2*1.2)
            M[t]+=w*q_[...,:3];M2[t]+=w*q_[...,3];SW[t]+=w
    M/=SW[:,None,None,None];M2/=SW[:,None,None];va=np.maximum(M2-(M**2).sum(3),0);w=1/(1+(255*np.sqrt(va)*.25)**q)+1e-9;return (M*w[...,None]).sum(0)/w.sum(0)[...,None],th
t=time.time();trigo=(O==5)
P,th=kuwa(I,8.5*k);Pn,_=kuwa(I,13*k,.6);mn=cv2.GaussianBlur((O==8).astype(np.float32),(0,0),2*k)[...,None];P=P*(1-mn)+Pn*mn;P2,_=kuwa(I,4.2*k);m=cv2.GaussianBlur(np.isin(O,(5,10,11,12,13)).astype(np.float32),(0,0),2*k)[...,None];P=P*(1-m*.75)+P2*m*.75
# textura de cerdas ao longo da forma
n=np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);L=np.zeros_like(n);thv=cv2.GaussianBlur(np.cos(2*th).astype(np.float32),(0,0),5*k),cv2.GaussianBlur(np.sin(2*th).astype(np.float32),(0,0),5*k);t2=.5*np.arctan2(thv[1],thv[0])
n=cv2.GaussianBlur(n,(0,0),.9*k)
for d in np.linspace(-16,16,17):L+=rm(n,xx+d*k*np.cos(t2),yy+d*k*np.sin(t2),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
L/=L.std();an=np.clip(np.hypot(*thv)*1.25-.15,0,1);an[np.isin(O,(0,8))]*=.25;P*=1+.036*(L*an)[...,None]+.02*ruido(60)[...,None]
# cor: sombras frias, luz quente, um pouco mais viva
Y=P.mean(2,keepdims=True);P=Y+(P-Y)*1.26;P+=(1-np.clip(Y*3,0,1))*np.array([.030,.012,.006]);P*=1+np.clip(Y-.55,0,1)*np.array([-.05,.0,.05])
so=cv2.GaussianBlur(((O==0)&(cv2.GaussianBlur(I.min(2),(0,0),2*k)>.90)).astype(np.float32),(0,0),1.2*k)[...,None];P=P*(1-so)+np.array([.66,.92,1.0])*so
# traco: borda de objeto, profundidade e dobra, com mao tremida e espessura que varia
lz=np.log(np.clip(Z,.1,900));f=lambda a:np.abs(cv2.Laplacian(a.astype(np.float32),5,ksize=3))
Nb=cv2.GaussianBlur(N.astype(np.float32),(0,0),.8*k);nn=sum(np.hypot(cv2.Sobel(Nb[...,i],5,1,0),cv2.Sobel(Nb[...,i],5,0,1)) for i in range(3))
O2=np.where((O==5)&(cv2.GaussianBlur((O==3).astype(np.float32),(0,0),14*k)>.05),3,O);O2=np.where(O==9,1,O2);b_id=(cv2.morphologyEx(O2.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>.5).astype(np.float32);lim={}
pes=np.ones((H,W),np.float32)*.55
for i,v in((8,.0),(9,0),(5,.55),(6,0),(7,.4),(0,0),(1,.42),(3,.34),(10,1),(11,1),(12,.8),(13,1)):pes[O==i]=v
pes=cv2.erode(pes,np.ones((3,3))) if False else pes
T=np.clip(b_id*.9,0,1)+np.clip((f(lz)-.02)*7,0,1)*.8+np.clip((nn-1.15)/2.2,0,1)*np.where(np.isin(O,(8,)),.55,.8)
T*=pes;bl=lambda a,q:cv2.GaussianBlur(a.astype(np.float32),(0,0),q*k);mixo=np.clip(np.minimum(bl(O==5,10),bl(O==3,10))*70,0,1);T*=1-.93*mixo;T*=1-cv2.dilate((O==9).astype(np.uint8),np.ones((9,9)));longe=np.clip(1-(Z-10)/45,.0,1);T*=np.where(O==8,1,np.where(O==0,1,longe));T=np.clip(T,0,1).astype(np.float32)
T=rm(T,xx+1.3*k*ruido(26,2),yy+1.3*k*ruido(26,3),cv2.INTER_LINEAR);T=cv2.GaussianBlur(T,(0,0),.75*k)*(.72+.38*np.clip(ruido(38,5)+.4,-.6,1));T=np.clip(T*1.35,0,.88)[...,None]
cor=P*.20+np.array([.05,.03,.045])*.6;P=P*(1-T)+cor*T
# brilho so na luz forte
g=np.clip(P-.80,0,1);B=cv2.GaussianBlur(g,(0,0),26*k)*.75+cv2.GaussianBlur(g,(0,0),80*k)*.8;P=1-(1-np.clip(P,0,1))*(1-np.clip(B*np.array([.55,.8,1.0]),0,1))
pp=cv2.GaussianBlur(np.random.default_rng(8).normal(0,1,(H,W)).astype(np.float32),(0,0),.8);pp/=pp.std();P+=pp[...,None]*.011;v=1-.16*(((xx/W-.5)/.62)**2+((yy/H-.5)/.72)**2);P*=v[...,None]
cv2.imwrite(s,(np.clip(P,0,1)*255).round().astype(np.uint8));print('pintado',round(time.time()-t,1))
