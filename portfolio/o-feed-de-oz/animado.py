# teste: tornado -> tunel -> casa pousa e o mundo ganha cor.  t=0 e a virada da musica.
# animado.py PASTA ini fim passo [sub]  (quadros a 30 fps, quadro 0 = t -2,6)
from mundo import *
import feed,sys,os
from scipy.interpolate import PchipInterpolator as Pch
FPS=30;T0=-2.6;DUR=5.2;CA_=np.array([-2.3,1.3,0.]);ss=lambda a,b,t:sm((t-a)/(b-a))
r=np.random.default_rng(4);U=r.random;CI=CZ(1.)
def J(L):return [np.concatenate([np.asarray(l[i]) for l in L]) for i in range(len(L[0]))]
def ks(n):return r.choice([COR,BAL,AVI],n,p=[.36,.36,.28])
def cz(c):return (c@np.array([.10,.62,.28]))[...,None]*CI                       # versao cinza de uma cor
# ================= A: o ciclone visto de fora
def funil(h):return .26+.10*h+.0165*np.abs(h)**2.05
def eixo(h,t=0):return np.stack([.55*np.sin(h*.52+.4+.5*t)*np.clip(h/4,0,1.3),.3*np.cos(h*.4+.4*t),h],-1)
n=60000;_d=1.2*(30/1.2)**U(n);_x=r.uniform(-.55,.55,n)*_d*1.15;_al=U(n);GA=dict(P=np.stack([_x,-10.6+_d,rel(_x,_d)-.02+_al*.16*np.clip(_d/4,.3,1.4)],-1),b=.20+.34*_al*(.35+.65*(np.sin(_x*5.2+.8*np.sin((_d-10.6)*.4))>-.1))+.75*np.exp(-((_x-.1)**2+(_d-10.6)**2)/9),k=.6+.7*U(n),T=.030+.0085*_d,K=ks(n),R=r.integers(0,24,n),al=_al)
m,pf=340,230;FA=dict(h0=U(m)**.75*9.8-.9,c=r.uniform(.5,1.7,m),a=U(m)*TAU,g=U(m),j=r.normal(0,.035,(m,pf)),j2=r.normal(0,.018,(m,pf)),k=.7+.6*U((m,pf)),K=ks(m*pf),R=r.integers(0,4,m*pf))
n=9000;SA=dict(h=9*U(n),a=U(n)*TAU,q=1.2+1.3*U(n)**2.2,k=.4+.8*U(n),T=.05+.07*U(n)**3,K=ks(n),R=r.integers(0,24,n))
n=30000;NA=dict(X=r.uniform(-15,15,n),Y=r.uniform(-3,16,n),z=r.normal(0,.12,n),k=.6+.7*U(n),K=ks(n),R=r.integers(0,24,n))
n=16000;BA=dict(a=U(n)*TAU,d=.3+2.6*U(n)**1.5,z=U(n)**1.6,k=.4+.8*U(n),K=ks(n),R=r.integers(0,24,n))
n=900;HA=dict(h=.4+8.4*U(n),a=r.normal(0,.35,n)+1.2,q=1.12+.25*U(n),k=.6+.9*U(n),T=.06+.12*U(n)**2.5,R=r.integers(-4,5,n))
CART=[]
for j,(h,a,mm,e) in enumerate([(1.5,-2.35,2.3,1.0),(2.1,-.55,2.5,.95),(3.35,-2.75,2.1,1.15),(3.0,-.15,2.3,1.05),(5.35,-2.45,1.6,1.3),(6.5,-.75,1.35,1.3),(7.5,-2.2,1.12,1.25),(1.0,.4,3.2,.9),(4.9,.3,1.75,1.1),(2.4,2.4,2.4,1.),(5.8,1.7,1.5,1.2)]):
    nx=84;p=cv2.resize(feed.post(j*3+1),(nx,int(nx*1.38)),interpolation=cv2.INTER_AREA);hh,w=p.shape[:2];y,x=np.mgrid[0:hh,0:w];u=((x+.5)/w-.5);v=(.5-(y+.5)/hh)*1.38;CART.append((h,a,mm,e,np.stack([u.ravel(),(.05*4*u*u+.03*np.sin(v*4+j)).ravel(),v.ravel()],-1)*e,p.reshape(-1,3)**.8*2.6,U(u.size),U(u.size)<.7))
def _casa(cor,**k):N=Nuvem(5);casa(N,cor=cor,passo=.048,t=.056,**k);return N.tudo()
CAS0=_casa(0.,luzj=3.2,bri=1.65);CAS1=_casa(1.,luzj=1.7,bri=1.55)
CAM_A=Pch([-3,-2.6,-1.9,-1.45,-1.15,-.90],[(-.34,-10.9,1.10),(-.30,-10.6,1.15),(-.42,-9.6,1.42),(-.80,-6.4,2.7),(-1.0,-2.6,4.2),(-.75,.5,4.95)]);ALV_A=Pch([-3,-2.6,-1.9,-1.45,-1.15,-.90],[(.15,0,4.55),(.15,0,4.55),(.12,0,4.6),(-.05,.6,4.9),(-.35,3.,5.1),(-.5,8,5.2)])
def cenaA(t):
    N=Nuvem(1);tt=t+2.6;ac=1+.55*ss(-1.9,-1.0,t);an=lambda h:tt*ac*(2.3/(.55+.16*np.clip(h,0,9)));g=GA;P=g['P'].copy();v=np.sin(P[:,0]*1.3+P[:,1]*.8-tt*5)*g['al'];P[:,0]+=.05*v;N.poe(P,(g['b']*g['k']*(1+.35*v))[:,None]*CZ(.62),g['T'],g['K'],g['R'],1,.85)
    g=FA;u=np.linspace(0,1,pf)[None];s=(g['h0']+.9+tt*1.15)%10.7-.9;h=s[:,None]+g['c'][:,None]*u;a=g['a'][:,None]+2.6*g['c'][:,None]*u*(1.5/(.55+.16*np.clip(h,0,9)))+an(s)[:,None];gr=g['g'][:,None];fx=.5+.5*np.sin(a-h*1.55-tt*2);h=h+g['j'];ra=funil(np.clip(h,0,20))*(1+.20*(gr-.5)*2+.05*np.sin(u*7+gr*9))*(1+.07*(fx-.5))+g['j2'];k=((h>0)&(h<10)).ravel()
    P=(eixo(h,tt)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1)).reshape(-1,3);l=np.clip(-.86*np.cos(a)-.42*np.sin(a),0,1);vi=(ss(-.9,.1,s)*(1-ss(9.0,9.8,s)))[:,None];c=((.15+2.3*l**1.4+2.2*.3*np.clip(np.cos(a),0,1)**6)*(.30+1.1*gr**2.2)*(.35+.65*fx)*np.sin(np.pi*np.clip(u*.96+.02,0,1))**.5*vi).ravel()*g['k'].ravel();N.poe(P[k],(c[:,None]*CZ(1.05))[k],(.040+.0062*h.ravel())[k],g['K'][k],((a.ravel()/TAU*24).astype(int)+g['R'])[k],np.broadcast_to(vi,h.shape).ravel()[k],.50)
    g=SA;a=g['a']+an(g['h'])*.8;ra=funil(g['h'])*g['q']+.1;N.poe(eixo(g['h'],tt)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1),((.20+.75*np.clip(-np.cos(a),0,1))*g['k'])[:,None]*CZ(.9),g['T'],g['K'],g['R']+(tt*14).__int__(),1,.2)
    g=NA;X,Y=g['X'],g['Y'];d=np.hypot(X-.4,Y);w=np.sin(d*1.9-np.arctan2(Y,X)*2+tt*2.2);N.poe(np.stack([X,Y,9.3+.9*np.sin(X*.7+Y*.3)+.5*w-2.2*np.exp(-(d/3.2)**2)+g['z']],-1),((.16+.42*np.clip(w,0,1))*g['k'])[:,None]*CZ(.8),.15,g['K'],g['R'],1,.7)
    g=BA;a=g['a']+tt*2.6*ac/(.5+g['d']*.5);d=g['d'];N.poe(np.stack([d*np.cos(a),d*np.sin(a),(.10+1.0*np.exp(-((d-.9)/.6)**2))*g['z']],-1),((.35+.5*np.clip(-np.cos(a),0,1))*g['k'])[:,None]*CZ(.8),.05,g['K'],g['R'],.9,.5)
    g=HA;h=(g['h']+tt*1.4)%8.8;a=g['a']+h*1.175+tt*ac*2.2;ra=funil(h)*g['q'];N.poe(eixo(h,tt)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1),np.array([.14,.09,1.0])*g['k'][:,None],g['T'],COR,g['R'],np.clip(h/.5,0,1)*np.clip((8.8-h)/.6,0,1),.6)
    for j,(h,a,mm,e,Q,q,s1,s2) in enumerate(CART):
        a=a+tt*ac*(.95/(.7+.1*h));h=h+.25*tt+.1*math.sin(tt*2+j);ra=float(funil(np.array(h)))*mm+.45;c=eixo(np.array(h),tt)+np.array([ra*math.cos(a),ra*math.sin(a),0]);G=gira(.38*math.sin(j*2.1+.4+tt*1.3),.42*math.sin(j*1.7+1+tt),.55*math.sin(j*3.+.8+tt*1.5));P=Q@G.T;v=np.clip(P@np.array([-math.sin(a)*-1,math.cos(a)*-1,.35])/e+.02+.10*tt+.3*s1,0,1)**3*1.6*s2*s1;P=P+np.array([math.sin(a),-math.cos(a),.45])*v[:,None]*1.5;N.poe(P+c,q,e*.0165,PTO,0,1,.75)
    P,C,T,K,R,A,B=CAS0;G=.80*gira(.30+.10*math.sin(tt*1.7),-.42+.12*math.sin(tt*1.3+1),.55+.30*math.sin(tt*.9));N.poe(P@G.T+np.array([.62+.10*math.sin(tt*1.5),-.30*math.cos(1.74)-float(funil(np.array(4.35)))-.85,4.0+.12*math.sin(tt*2.1)]),C,T*.80,K,R,A,B)
    cam=Cam(CAM_A(t),ALV_A(t),.62+.10*ss(-1.7,-1.,t),rol=-.05-.16*ss(-1.7,-.95,t));return N,cam
# ================= B: o tunel e o mundo de Oz
def est(y):return 1.25*np.sin(y*.21+.55)*np.exp(-((y-6)/26)**2)-.62
Y0=-11.0;W_=[]                                                                     # partes do mundo: P, cor, T, K, R, A, B, tipo
def mundo(P,C,T,K=None,R=None,A=1.,B=.95,tipo=0,hz=0.):
    P=np.asarray(P,float);n=len(P);f=lambda v:np.broadcast_to(np.asarray(v,float),(n,)).copy();W_.append((P,np.broadcast_to(C,(n,3)).copy(),f(T),ks(n) if K is None else np.broadcast_to(K,(n,)).copy(),r.integers(-1,2,n) if R is None else np.broadcast_to(R,(n,)).copy(),f(A),f(B),f(tipo),f(hz)))
n=2600;ES=(np.stack([r.uniform(-34,34,n),np.full(n,52.),r.uniform(2,64,n)],-1),U(n),.16+.34*U(n)**5,U(n)*TAU)
cy=36.;LJ=np.array([-.72,-.62,.30])
TOR=[(-.2,1.5,12.8,2),(-2.7,1.15,9.4,1),(2.35,1.2,10.6,0),(-4.8,1.0,6.8,2),(4.7,1.05,7.6,1),(-6.6,.85,5.2,0),(6.6,.9,5.0,0),(1.05,.75,8.4,0),(-1.55,.75,7.4,0),(-8.5,.8,3.6,1),(8.4,.8,3.6,1),(3.6,.7,5.9,2),(-3.7,.7,5.0,0),(0.6,.95,4.6,1),(-2.0,.8,3.9,1),(5.6,.7,3.6,0),(-5.7,.7,3.4,1)]
def cil(x0,y0_,R_,z0,h,cor,jan=True,afina=.0):
    na=int(TAU*R_/.112);nz=max(2,int(h/.112));a,z=[q.ravel() for q in np.meshgrid((np.arange(na)+.5)/na*TAU,(np.arange(nz)+.5)/nz*h,indexing='ij')];n=len(a);a=a+r.normal(0,.01,n);ro=R_*(1-afina*z/h);P=np.stack([x0+ro*np.cos(a),y0_+ro*np.sin(a),z0+z],-1);k=np.sin(a)<.25;l=.22+.95*np.clip(np.cos(a)*LJ[0]+np.sin(a)*LJ[1],0,1);nv=.78+.22*np.cos(a*12);an=(z<.10)|(z>h-.12)
    c=(l*nv*(.8+.4*U(n)))[:,None]*cor;c=np.where(an[:,None],cor*1.35*(l[:,None]*.6+.55),c);T=np.full(n,.122)
    if jan:
        ja=np.abs(((a/TAU*9)%1)-.5)<.13;jz=np.abs((z/.95)%1-.5)<.20;j=ja&jz&(z>.4)&(z<h-.4)&(np.sin(np.floor(a/TAU*9)*7.7+np.floor(z/.95)*3.1+x0)>-.35);c=np.where(j[:,None],np.array([.80,2.1,1.75]),c)
    mundo(P[k],c[k],T[k],B=.95)
def ponta(x0,y0_,R_,z0,tp,cor):
    n=int(R_*R_*1250);u=U(n)**(.62 if tp!=1 else 1);u=1-u if tp!=1 else u;a=U(n)*TAU
    if tp==1:rr=R_*1.16*np.sin(np.pi*np.clip(u*.88+.12,0,1))**.7*(1-.25*u);al=R_*2.3
    else:rr=R_*1.28*(1-u)**1.12;al=R_*3.5
    P=np.stack([x0+rr*np.cos(a),y0_+rr*np.sin(a),z0+u*al],-1);k=np.sin(a)<.3;l=.32+.95*np.clip(np.cos(a)*LJ[0]+np.sin(a)*LJ[1]+.15,0,1);g=.8+.25*np.sin(u*30+a*(3 if tp!=1 else 0));mundo(P[k],((l*g*(.85+.4*U(n)))[:,None]*cor*1.25)[k],.125,B=.95);mundo([[x0,y0_-.1,z0+al*1.03]],[[1.7,2.4,1.7]],.36,COR,0,1,0)
for j,(x0,R_,h,tp) in enumerate(TOR):
    dy=(-1.6 if h<5 and abs(x0)<6 else (j%3)*1.1);cor=[np.array([.46,1.12,.16]),np.array([.80,1.20,.16]),np.array([.30,1.25,.46])][j%3]*1.65
    if tp==2:cil(x0,cy+dy,R_*1.12,0,h*.45,cor);cil(x0,cy+dy,R_*.86,h*.45,h*.32,cor);cil(x0,cy+dy,R_*.60,h*.77,h*.23,cor);ponta(x0,cy+dy,R_*.62,h,0,cor)
    else:cil(x0,cy+dy,R_,0,h,cor,afina=.12);ponta(x0,cy+dy,R_*.90,h,tp,cor)
n=11000;a=r.uniform(-12,12,n);mundo(np.stack([a,np.full(n,cy-3.),1.5*U(n)*(1+.12*(np.sin(a*4)>0))],-1),((.6+.5*(np.sin(a*3)>0))*(.6+.5*U(n)))[:,None]*np.array([.34,.95,.16]),.13)
for dd,hh,c in((30,1.5,(.30,.34,.06)),(24,.9,(.22,.40,.06))):n=26000;X=r.uniform(-20,20,n);z=(hh*(.55+.45*np.sin(X*.33+dd))+.25*np.sin(X*.9+dd))*np.clip(np.abs(X-est(dd))/6,.05,1);u=U(n);mundo(np.stack([X,np.full(n,dd-.6)-u*2,z*(1-u*.9)],-1),((.35+.75*(1-u)**2)*(.6+.7*U(n)))[:,None]*np.array(c),.115)
def prof(n,d0,e=1.):return d0*((-Y0+32)/d0)**(U(n)**e)
n=150000;d=prof(n,1.3);X=r.uniform(-.56,.56,n)*(d+1.5)*1.12;Y=Y0+d;k=np.abs(X-est(Y))>.70;al=U(n);mundo(np.stack([X,Y,rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1)-.03+.10*al],-1)[k],((.30+.7*U(n))[:,None]*np.array([.07,.32,.09])*(1.0+.5*np.exp(-d/9))[:,None])[k],(.020+.0085*d)[k],None,r.integers(0,24,n)[k],1,.9)
n=230000;d=prof(n,1.3);v=r.uniform(-1,1,n);Y=Y0+d;X=est(Y)+v*.68;fi=np.floor(Y/.26);tj=((v+1)*2.6+.5*(fi%2));ar=(np.abs(Y/.26-fi-.5)>.40)|(np.abs(tj%1-.5)>.43);co=.70+.42*np.abs(np.sin(fi*12.9+np.floor(tj)*78.2));c=np.where(ar[:,None],np.array([.02,.16,.30]),np.array([.06,.70,1.12])*co[:,None])*(.75+.4*U(n))[:,None]*(.72+.5*np.exp(-((v+.3)/.7)**2))[:,None]*1.75;mundo(np.stack([X,Y,0*X+.01],-1),c*.74*(1+np.clip(d-8,0,20)/14)[:,None],.0150+.0052*d,None,None,1,.05)
n=60000;Y=r.uniform(-21,-9.4,n);X=r.uniform(-7,7,n);k=np.abs(X-est(Y))>.70;al=U(n);mundo(np.stack([X,Y,rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1)-.03+.10*al],-1)[k],((.30+.7*U(n))[:,None]*np.array([.09,.42,.12]))[k],.060,None,r.integers(0,24,n)[k],1,.9)      # chao da saida do tunel
n=60000;v=r.uniform(-1,1,n);Y=r.uniform(-21,-9.6,n);X=est(Y)+v*.68;fi=np.floor(Y/.26);tj=((v+1)*2.6+.5*(fi%2));ar=(np.abs(Y/.26-fi-.5)>.40)|(np.abs(tj%1-.5)>.43);co=.70+.42*np.abs(np.sin(fi*12.9+np.floor(tj)*78.2));mundo(np.stack([X,Y,0*X+.005],-1),np.where(ar[:,None],np.array([.02,.16,.30]),np.array([.06,.70,1.12])*co[:,None])*(.75+.4*U(n))[:,None]*1.2,.030,None,None,1,.05)
n=900;Y=r.uniform(-20,-9,n);X=r.uniform(-6,6,n);k=np.abs(X-est(Y))>.9;X,Y=X[k],Y[k];n=len(X);hh=.24+.22*U(n);z=rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1);mundo(np.stack([X,Y,z+hh],-1),(.7+.6*U(n))[:,None]*np.array([.12,.10,1.25]),.18,COR,r.integers(-2,3,n),1,.95,2,hh)
n=7600;d=2.2*(41/2.2)**(U(n)**.80);X=r.uniform(-.56,.56,n)*(d+1.2)*1.12;Y=Y0+d;k=(np.abs(X-est(Y))>.88)&(np.hypot(X-CA_[0],Y-CA_[1])>1.75);X,Y,d=X[k],Y[k],d[k];n=len(X);hh=.24+.22*U(n);z=rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1);lu=.75+.6*U(n);PZ=z
for u in(.2,.5,.8):mundo(np.stack([X,Y,z+hh*u],-1),np.array([.08,.42,.13])*(.5+.6*u),.032+.0035*d,PTO,0,1,.5,1,hh*u)
mundo(np.stack([X,Y-.01,z+hh],-1),lu[:,None]*np.array([.12,.10,1.25])*(.62+.38*np.clip(d/7,0,1))[:,None],.16+.05*U(n)+.0036*d,COR,r.integers(-2,3,n),1,.95,2,hh);mundo(np.stack([X,Y-.03,z+hh+.02],-1),np.array([.10,.55,1.2]),.040,PTO,0,1,0,3,hh)
WP,WC,WT,WK,WR,WA,WB,WI,WH=J(W_);WG=cz(WC)*.50+.012;WD=np.hypot(WP[:,0]-CA_[0],WP[:,1]-CA_[1]);WU=U(len(WP));WF=np.sin(WP[:,0]*1.1+WP[:,1]*.7)
# tunel: fios em volta do caminho da camera
YB=Pch([-1.1,-.9,-.55,-.25,0,.45,1.2,2.6,3],[-47,-41,-26.5,-15.2,-10.9,-9.3,-7.7,-3.6,-2.0]);cxT=lambda y:.9*np.sin(y*.13+.6)*ss(-9,-20,y)-.05;czT=lambda y:1.72+1.5*np.sin(y*.10+2)*ss(-10,-24,y)
m,pt=300,170;TU=dict(y=-52+42*U(m),c=r.uniform(2,6,m),a=U(m)*TAU,g=U(m),j=r.normal(0,1,(m,pt)),k=.7+.6*U((m,pt)),K=ks(m*pt),R=r.integers(0,4,m*pt))
n=1500;TH=dict(y=-50+42*U(n),a=U(n)*TAU,q=.55+.45*U(n),k=.7+.8*U(n),T=.05+.10*U(n)**2,R=r.integers(-4,5,n))
CAMB_V=Pch([-1.1,-.4,0,.6,1.6,3],[(0,0,.0),(0,0,.0),(0,0,-.05),(0,0,.06),(0,0,.16),(0,0,.2)])
QX=Pch([-1.1,-.75,-.42,-.18,0],[.55,.35,-.35,-1.55,CA_[0]]);QZ=Pch([-1.1,-.75,-.42,-.18,-.07,0],[1.35,1.75,2.2,2.05,1.0,.02]);QD=Pch([-1.1,-.75,-.42,-.18,0],[5.2,5.2,6.6,9.8,CA_[1]+10.9])
n=5200;PO=dict(a=U(n)*TAU,v=.6+2.6*U(n)**1.4,z=U(n)**1.5,k=.5+.8*U(n),T=.030+.05*U(n)**3,K=ks(n),R=r.integers(0,24,n))
n=900;AR=dict(P=np.stack([r.uniform(-7,7,n),r.uniform(-8,12,n),.4+4.6*U(n)],-1),a=U(n)*TAU,k=.5+.8*U(n),T=.022+.045*U(n)**3,q=U(n)<.55,R=r.integers(0,24,n))
def onda(t):return np.where(t<=0,-1.,1.2+58*np.clip(t,0,9)**1.75*1.5)
def cenaB(t):
    N=Nuvem(1);y=float(YB(t));sh=.055*math.exp(-max(t,0)/.16)*(t>=0);cp=np.array([float(cxT(np.array(y)))-.30*float(ss(.4,2.6,t))+sh*math.sin(t*95),y,float(czT(np.array(y)))-.38*ss(.3,2.6,t)+sh*math.cos(t*83)]);la=y+7;f0=ss(-.55,-.05,t);alv=np.array([float(cxT(np.array(la))),la,float(czT(np.array(la)))])*(1-f0)+np.array([-.05,8+max(y+9,0)*.5,2.75])*f0+CAMB_V(t);cam=Cam(cp,alv,.72-.06*ss(-.3,.6,t),rol=-.21*(1-ss(-.95,-.15,t))+.02*math.sin(t*1.3)*ss(.2,1,t))
    # mundo: cinza, e a cor corre a partir da casa
    raio=float(onda(t));kc=np.clip((raio-WD)/(1.2+.10*WD),0,1);kc=kc*kc*(3-2*kc);fr=np.exp(-((raio-WD)/(1.0+.10*WD))**2)*(t>0);C=WG*(1-kc[:,None])+WC*kc[:,None]+fr[:,None]*(WC*.7+.10);P=WP.copy();T=WT.copy();P[:,2]+=fr*(.10+.16*WU)*np.clip(1.4-WD/30,.1,1)
    fl=WI>0;ab=np.clip((raio-WD)/(2.6+.22*WD),0,1);bl=np.where(ab<1,1+1.9*(ab-1)**3+.9*(ab-1)**2*1.0,1);cr=np.where(fl,.42+.58*bl,1);P[:,2]=np.where(fl,P[:,2]-WH*(1-cr),P[:,2]);T=np.where(WI==2,T*(.34+.66*bl),np.where(WI==3,T*bl,T));P[:,0]+=np.where(fl,.030*np.sin(t*2.6+WF*3)*WH/.3+fr*.10*np.sign(WP[:,0]-CA_[0]),0);N.poe(P,C,T,WK,WR,WA,WB)
    kce=float(np.clip((raio-20)/45,0,1));P,q,T,f=ES;kk=ss(.15,.75,t);N.poe(P,(q**5*1.5+.10)[:,None]*(np.array([1.,.92,.80])*(.35+.65*kk))*(.8+.35*np.sin(t*4+f))[:,None],T,COR,0,1,0)
    # casa
    if t<0:h=np.array([float(QX(t)),y+float(QD(t)),float(QZ(t))]);w=1-ss(-1.0,-.02,t);G=gira(.05+w*2.0,.10-w*1.25,.62+w*2.6);sq=1.
    else:h=CA_+[0,0,.02];G=gira(.05,.10,.62);sq=1-.16*math.exp(-t/.10)*math.cos(t*22)
    P0,C0,T_,K_,R_,A_,B_=CAS0;C1=CAS1[1];kh=ss(0,.16,t)*np.ones(1);P=(P0*[1/sq**.5,1/sq**.5,sq])@(G*.86).T+h;N.poe(P,C0*.8*(1-kh)+C1*kh+(math.exp(-max(t,0)/.12)*.25 if t>=0 else 0),T_*.86,K_,R_,A_,B_)
    if t>=0:                                                                       # po do pouso
        g=PO;e=1-np.exp(-t*3.2);d=.8+g['v']*e*1.5;q=math.exp(-t/.55);N.poe(np.stack([CA_[0]+d*np.cos(g['a']),CA_[1]+d*np.sin(g['a'])*.9,.05+g['z']*(1.5*e*math.exp(-t*.9))*np.exp(-(g['v']-1.2)**2/3)],-1),(g['k']*1.1)[:,None]*(CZ(.8)*(1-ss(.05,.5,t))+np.array([.25,.65,1.1])*ss(.05,.5,t)),g['T'],g['K'],g['R']+int(t*12),q,.35*q)
        g=AR;k=ss(.15,1.1,t);P=g['P']+np.stack([.35*np.sin(t*.9+g['a']),.25*np.cos(t*.7+g['a']),.22*t+.12*np.sin(t*1.4+g['a']*2)],-1);N.poe(P,np.where(g['q'][:,None],np.array([.14,.12,1.1]),np.array([.45,.95,1.2]))*g['k'][:,None],g['T'],COR,g['R']+(np.sin(t*2+g['a'])*3).astype(int),k*.9,0)
    # tunel
    if t<.25:
        g=TU;u=np.linspace(0,1,pt)[None];Yt=(g['y'][:,None]+g['c'][:,None]*u);gr=g['g'][:,None];a=g['a'][:,None]+1.5*g['c'][:,None]*u*.55+(t+1)*4.2+.25*np.sin(Yt*.5);ab_=ss(-19,-9.5,Yt);ra=(1.75+.55*(gr-.5)+.10*np.sin(a*3+Yt))*(1+3.2*ab_**2+2.2*ss(-.35,.1,t)*ss(-24,-12,Yt))+.05*g['j'];P=np.stack([cxT(Yt)+ra*np.cos(a),Yt,czT(Yt)+ra*np.sin(a)],-1).reshape(-1,3)
        l=.42+2.3*np.clip(.5-.5*np.cos(a-.6),0,1)**2.0;c=(l*(.25+1.2*gr**2)*(.6+.7*np.exp(-((Yt+13)/9)**2)*1.6)*np.sin(np.pi*np.clip(u*.96+.02,0,1))**.5).ravel()*g['k'].ravel();vi=((1-ab_)**1.2*(1-ss(-.15,.2,t))).ravel();N.poe(P,c[:,None]*CZ(1.),.075,g['K'],(a.ravel()/TAU*24).astype(int)+g['R'],vi,.75*vi)
        g=TH;Yt=g['y'];a=g['a']+Yt*.8+(t+1)*4.6;ra=1.75*g['q'];N.poe(np.stack([cxT(Yt)+ra*np.cos(a),Yt,czT(Yt)+ra*np.sin(a)],-1),np.array([.14,.09,1.05])*g['k'][:,None],g['T'],COR,g['R'],(1-ss(-16,-10,Yt)),.5)
    return N,cam
def ceu(cam,c0,c1,hz,alt):y=(np.arange(H)[:,None]-hz)/H;g=np.exp(-np.abs(y)/alt*3)[...,None];return (np.array(c0)*(1-g)+np.array(c1)*g).repeat(W,1).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def pinta(t):
    if t<LIM:
        N,cam=cenaA(t);v=Cam(cam.p,cam.p+cam.z*[1,1,0],cam.f/H);hz=cam.ve(cam.p+np.array([[cam.z[0]*900,cam.z[1]*900,0.]]))[1][0];I=ceu(cam,(.085,.066,.056),(.52,.43,.38),float(np.clip(hz,-800,3000)),.80)*(1-.75*float(ss(-1.5,-1.0,t)));desenha(I,cam,N,nev=((.34,.28,.245),16,60),maxpx=230);return I
    N,cam=cenaB(t);hz=float(np.clip(cam.ve(cam.p+np.array([[0,900,0.]]))[1][0],-800,3000));k=ss(.06,.62,t);p=lambda a,b:np.array(a)*(1-k)+np.array(b)*k;I=ceu(cam,p((.050,.040,.034),(.20,.060,.030)),p((.24,.20,.175),(.46,.30,.10)),hz,.55);gx,gy,_=cam.ve(np.array([[0,cy,5.2]]));g=np.exp(-((xx-gx[0])/360)**2-((yy-gy[0])/330)**2);I+=g[...,None]*p((.13,.11,.10),(.26,.60,.14)).astype(np.float32)*(.8+.5*float(np.exp(-((t-.55)/.22)**2)));I*=float(.12+.88*ss(-.62,-.12,t));desenha(I,cam,N,nev=(tuple(p((.12,.10,.09),(.42,.42,.10))),16,66),maxpx=230);return I
LIM=-.93
def quadro(f,sub=6):
    global LIM
    t=T0+f/FPS;I=0;sub=sub if sub<6 or not 24<=f<78 else 22                          # rapido: mais amostras, para o borrao nao picotar
    for s in range(sub):
        q=t+(s+.5)/sub*.55/FPS;w=float(ss(-1.10,-.91,q));LIM=9 if w<=0 else -9;a=pinta(q)*(1-.62*float(ss(-1.30,-1.06,q)) if w<=0 else 1.)
        if 0<w<1:LIM=9;a=a*w+pinta(q)*(1-w)*.38                                          # a parede do tornado vira a parede do tunel
        I=I+a
    I=I/sub;b=float(ss(-.4,.5,t));fl=math.exp(-max(t,0)/.09)*(t>=-.5/FPS)*.045;return acaba(I.astype(np.float32)+fl*np.array([.8,.9,1.],np.float32),brilho=.5-.08*b,vin=.34-.08*b,sat=1.05+.05*b,sem=f)
if __name__=='__main__':
    O=sys.argv[1];os.makedirs(O,exist_ok=True);cv2.setNumThreads(1);a,b,p=map(int,sys.argv[2:5]);sub=int(sys.argv[5]) if len(sys.argv)>5 else 6
    for f in range(a,b,p):
        if not os.path.exists(f'{O}/{f:04d}.png'):cv2.imwrite(f'{O}/{f:04d}.png',quadro(f,sub))
