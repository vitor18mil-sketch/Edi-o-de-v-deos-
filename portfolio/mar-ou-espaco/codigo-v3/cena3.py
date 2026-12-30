# "Mar ou espaço?": o mundo inteiro, a câmera e o tempo. Laço de 30 s.
import numpy as np,cv2,sys,os,time
from scipy.interpolate import CubicSpline
from scipy.interpolate import PchipInterpolator
from mot import *;import bicho;from cor import rolo,ruido;from vol import *
TT=82.6;TV=30.;FPS=30;BAR=1.8645;B0=54.14;BT=BAR/2
P3=np.array([0,280.,0]);PL=np.array([6,46.,2]);RP=7.
def e(a,b,t):t=np.clip((t-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)
def esf(el,az,d):el,az=np.radians([el,az]);return d*np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
K=[ # t, olho, alvo, giro, foco
 (0,esf(76,-72,7.3),(0,0,0),.10,1500),
 (2.6,esf(62,-80,7.2),(0,0,-.1),.16,1500),
 (4.8,esf(14,-88,7.4),(0,0,-.70),.10,1500),
 (6.8,(2.1,-5.4,.1),(.1,.4,.30),-.06,1450),
 (8.6,(3.3,.6,2.6),(4.2,16,3.0),-.14,1400),
 (10.6,(1.5,14.5,6.6),(6,42,2.2),-.05,1450),
 (12.6,(9.5,26.2,8.6),(7.5,44,2.2),.12,1400),
 (14.6,(21.5,40.5,8.8),(9.0,47,3.0),.10,1350),
 (16.5,(29.5,56,4.0),(1,47,-3.6),.02,1380),
 (18.4,(23,75,1.2),(-.5,60.5,-4.6),-.03,1420),
 (20.2,(13.2,90.5,2.6),(-.8,79.5,-.9),-.05,1420),
 (21.8,(7.6,98.6,3.8),(-.6,95.2,1.0),-.02,1400),
 (23.4,(6.2,100.5,7.4),(-.2,107,.4),.06,1430),
 (25.2,(4.0,106.0,11.5),(.4,117,-.8),.10,1470),
 (27.4,(1.6,113.6,10.8),(.1,119.7,-.1),.10,1500)]
ot_=PchipInterpolator([-2,0,1.8,3.8,9.2,14,18.7,23.5,29.9,35.4,40,44.8,48.5,50.5,54.2,58],[-.9,0,.95,1.95,4.95,7.4,9.7,12.4,15.5,18.0,19.7,21.7,23.1,23.7,24.8,25.8])
def ot(t):return float(ot_(np.clip(t,-2,58)))
K2=[(50.5,(5.4,100.4,8.6),(0,118,4.5),.05,1400),(52.4,(3.2,101.6,9.4),(.4,140,10.5),.02,1400),(54.14,(1.6,104.0,8.6),(.2,150,14.5),.0,1400),
 (56.0,(6.5,108,5.5),(.2,145,8.5),-.05,1360),(57.87,(23,133,-1.0),(0,156,-1.5),-.10,1330),(59.73,(29.5,154,1.0),(0,167,11.0),-.05,1330),(61.6,(27,169,4.0),(0,185,3.0),.05,1350),
 (63.47,(15,186,7.5),(0,216,12.5),.08,1400),(65.33,(5,199,9.5),(-1,232,17),.02,1420),(67.2,(-3.0,213,12),(-1,248,19.5),-.06,1420),(69.05,(-8.5,233,9),(-1,268,12),-.10,1380),
 (70.91,(-9.0,254,7.0),(1.5,281,10),-.06,1330),(72.78,(2.2,267.5,14),(4.5,290,16),.06,1320),(74.65,(7.0,271.5,26),(.3,283,13.5),.09,1330),(76.51,(3.4,274.3,36.5),(.2,280.8,8),.12,1360),(78.38,(1.2,276.6,30),(.05,280,1.5),.12,1430),(80.27,(1.0,277.7,16),(0,280,0),.11,1490)]
kt=[];kv=[]
DV={35.4:[-1,2,-3,0,0,0,.02,0],38:[-5,5,-12.5,0,1,1.5,.10,-60],40.5:[-5,4,-9,0,.5,1,.06,-40],43:[-1,1,-2.5,0,0,0,0,0]}
_ko=CubicSpline([k[0] for k in K],np.array([list(k[1])+list(k[2])+[k[3],k[4]] for k in K],float))
for t,k in((1.9,(esf(72,-74.5,7.25),(0,0,-.02),.115,1500)),(3.8,(esf(65.5,-78,7.2),(0,0,-.07),.14,1500))):kt.append(t);kv.append(np.array(list(k[0])+list(k[1])+[k[2],k[3]],float))
for t in(6.2,9.2,11.5,14,16.4,18.7,21.2,23.5,26.8,29.9,32.8,35.4,38,40.5,43,45.6,48.2):kt.append(t);kv.append(_ko(ot(t))+np.array(DV.get(t,[0]*8),float))
for k in K2:kt.append(k[0]);kv.append(np.array(list(k[1])+list(k[2])+[k[3],k[4]],float))
v0=np.array(list(K[0][1])+list(K[0][2])+[K[0][3],K[0][4]],float);kt=np.array([0]+kt+[TT]);kv=np.array([v0]+kv+[v0+np.array(list(P3)*2+[0,0])])
dr=np.array(list(P3)*2+[0,0])/TT;_y=kv-dr*kt[:,None];_y[-1]=_y[0];_cs=CubicSpline(kt,_y,bc_type='periodic')
FORTES=[(54.14,1.5),(56.01,.5),(57.87,.8),(59.73,1.),(61.6,1.1),(63.47,.5),(65.33,.5),(67.2,.8),(69.05,.6),(70.91,.6),(72.78,.5),(74.65,.6),(76.51,.7),(78.38,.6),(80.29,1.)]
def treme(t):
    x=np.zeros(3)
    for q,f in FORTES:
        a=t-q
        if 0<a<1.2:x+=f*np.exp(-a/.22)*np.array([np.sin(a*61+q),np.sin(a*53+2*q),.6*np.sin(a*47+3*q)])
    return x
def camera(t):v=_cs(t%TT)+dr*(t%TT);x=treme(t%TT);return Cam(v[:3],v[3:6]+x*np.linalg.norm(v[3:6]-v[:3])*.012,v[6]+x[2]*.006,v[7])
# ---- pulso da água-viva: 1 a cada 2 batidas; contrai rápido, abre devagar
def pul(t):
    x=((np.asarray(t)-.07)/BAR)%1.;return np.where(x<.30,.5-.5*np.cos(np.pi*x/.30),.5+.5*np.cos(np.pi*(x-.30)/.70))      # 1 = contraída
def base(t):t=t%TT;return 1-e(3.6,9.3,t)*(1-e(60,61,t))
def nz3(P,s,sd,ph=0.):
    r=np.random.default_rng(sd);o=np.zeros((len(P),3),'f4');P=P.astype('f4')
    for k in range(6):
        q=r.normal(size=3);q/=np.linalg.norm(q);f=s*1.42**k;a=np.cross(q,r.normal(size=3));a/=np.linalg.norm(a);o+=(np.sin(P@(q*f).astype('f4')+np.float32(r.uniform(0,TAU)+r.integers(-2,3)*ph))/1.42**k)[:,None]*a.astype('f4')
    return o
BR=5
class Ser:
    """galáxia (ab=1) que é água-viva (ab=0)"""
    def __init__(s,n,sd,nf=96,cores=None):
        r=np.random.default_rng(sd);s.n=n;s.nb=int(n*.36);nt=n-s.nb;s.nt=nt
        s.u=(r.beta(1.15,1.0,s.nb)**.8);th=r.uniform(0,TAU,s.nb);s.k=r.random(s.nb)<.42;ph=np.round(th/TAU*16)/16*TAU;s.th=np.where(s.k,ph+r.normal(0,.05,s.nb)*(1+s.u),th);s.gz=r.normal(0,1,s.nb)
        s.bul=r.random(s.nb)<.22;s.br=np.abs(r.normal(0,1,(s.nb)))
        s.s=(r.random(nt)**1.2);s.q=r.random(nt);g=np.random.default_rng(sd+50);s.fr=g;f=r.integers(0,nf,nt)
        larg=g.random(nf)<.20;s.g0=(g.integers(0,BR,nf)/BR*TAU+g.normal(0,.17,nf))[f];s.th1=(np.where(larg,g.integers(0,5,nf)/5*TAU,(np.arange(nf)+g.uniform(-.4,.4,nf))/nf*TAU))[f]
        s.L=np.where(larg,g.uniform(.55,.8,nf),g.uniform(.45,1.25,nf))[f];s.ri=np.where(larg,g.uniform(.05,.30,nf),g.uniform(.78,1.0,nf))[f];s.rg=g.uniform(.12,1.0,nf)[f];s.fo=g.uniform(0,TAU,nf)[f];s.la=larg[f];s.w0=g.uniform(.4,1.3,nf)[f]
        s.gg=r.normal(size=(nt,3)).astype('f4');s.nn=None
        c=cores or (['fff0cf','ffbe5c','ff6a45','c040b8','4d68ff','34dfe6'],['ffae5a','f2486b','8d3df0','3a78ff','2fd6dd','a8f7ec'])
        s.ca=rampa(s.u,c[0],[0,.10,.26,.52,.8,1]);s.cb=rampa(s.s,c[1],[0,.12,.32,.55,.8,1]);s.cl=rampa(s.s,['ffd49a','ff8a5c','ee4f8e','a34be8','4f7bff','36d3e0'],[0,.15,.4,.65,.85,1])
        s.fa=r.random(nt)<.0011
    def forma(s,t,ab0,gi,fase=0.,puls=1.):
        """ab0: abertura; gi: giro. devolve P,C,w e faíscas"""
        p0=pul(t+fase)*puls;ab=ab0;u=s.u;ab1=ab
        co=p0*(1-ab);Rm=(1.06-.20*co*u)+.30*ab;hb=(.80+.22*co)*(1-ab)+.10*ab
        tw=1.5*u*(.40+.60*ab);ang=np.pi/2*(1.16-.16*ab+.06*co);rad=Rm*np.sin(u*ang)*(1-.10*(1-ab)*u**6);z=hb*np.cos(u*ang)+s.gz*(.010+.07*ab*np.exp(-u*3.2))
        z-=.055*(1-ab)*np.cos(s.th*16)*u**8;th=s.th+tw+gi
        if ab>.01:
            bl=s.bul;R_=s.br*.30;rad=np.where(bl,rad*(1-ab)+R_*ab,rad);z=np.where(bl,z*(1-ab)+s.gz*.13*np.exp(-R_*1.5)*ab,z)
        A=np.stack([rad*np.cos(th),rad*np.sin(th),z],1)
        arm=.5+.5*np.cos(BR*(s.th));wa=np.where(s.k,1.35-.75*ab,.40)*(1-ab+ab*(.20+1.1*arm**1.5))*(.45+(u**6*3.0)*(1-ab)+1.8*np.exp(-(u/.22)**2))*(1-ab*u**3)
        wa=np.where(s.bul,wa*(1-ab)+ab*2.1*np.exp(-s.br*.55),wa);ca=s.ca+(np.where(s.bul,1,0)*ab)[:,None]*(hx('ffd79a')-s.ca)*.8
        # braços / tentáculos: a ponta chega depois
        S=s.s;pt=pul(t+fase-.42*S-.10)*puls*(1-ab);sL=S*s.L;ra=.35+1.0*s.rg+sL*2.3;ta=s.g0+1.4*np.log(ra+.35)*1.75+.10*np.sin(sL*7+s.fo);za=.045*np.sin(sL*9+s.fo)*(1+S)
        w=TAU/TV;f=s.fo;am=.10+.34*S
        rb=np.where(s.la,s.ri*(1+.5*S),(s.ri*(1.02-.16*pt))*(1-.42*S))+am*.38*np.sin(sL*5.2-w*12*t+f);tb=s.th1+.8+.55*sL+am*.75*np.sin(sL*4.1-w*9*t+f*1.7)
        zb=np.where(s.la,.26-.16*np.cos(s.th1*3+s.fo)-sL*2.9,.02+.10*pt-sL*(3.5+.45*pt))
        x=ra*np.cos(ta+gi)*ab+rb*np.cos(tb+gi)*(1-ab);y=ra*np.sin(ta+gi)*ab+rb*np.sin(tb+gi)*(1-ab);zz=za*ab+zb*(1-ab);B=np.stack([x,y,zz],1)
        sp=(np.where(s.la,.018,.007)*(1-ab)+ab*(.045+.13*S))[:,None];B+=s.gg*sp*np.array([1,1,.5])
        q=(s.q-.5)*np.where(s.la,.40*(1-.45*S),.0)*(1-.5*ab);ph=sL*15+f-w*15*t+3*np.sin(sL*6+f);B+=np.stack([np.cos(ph)*q,np.sin(ph)*q,.25*np.sin(ph*1.7)*q],1)
        P=np.concatenate([A,B]).astype('f4');cb=np.where(s.la[:,None],s.cl,s.cb);C=np.concatenate([ca,cb])
        bor=np.where(s.la,.55+1.1*np.abs(s.q-.5)**1.5*2.8,1.);wb=((1-S)**.75*s.w0+.04)*bor*np.where(s.la,.62,.80)*(1+.55*ab);sm=np.clip(S/np.where(s.la,.30,.13),0,1);sm=sm*sm*(3-2*sm);wb=wb*(ab+(1-ab)*sm);w=np.concatenate([wa,wb])
        a2=np.concatenate([.012+.03*u*(.4+ab),(.02+.14*S)*(.45+ab)]).astype('f4');P+=nz3(P,2.4,1,w[0]*0+TAU/TT*t*6)*a2[:,None]
        if s.nn is None or ab>.01:n1=nz3(P,3.2,9)[:,0]+.6*nz3(P,8,10)[:,1]
        else:n1=0
        w=w*np.clip(.62+1.15*n1,.06,2.6);return P,C,w.astype('f4'),s.nb+np.flatnonzero(s.fa)
SP=np.array([0,0,1.])
G=dict()
def ini():
    G['ser']=Ser(2600000,3);G['bal']=bicho.Baleia();G['arr']=bicho.Arraia();G['px']=bicho.peixe();G['pg']=bicho.peixe(26,22)
    pal=[(['eafcff','8fe7ff','4a8cff','6a4bff','a14be0','ff8fc0'],['8fe7ff','4a8cff','6a4bff','b04be0','ff6fa8','ffd0b0']),(['fff0cf','ffbe5c','ff7a45','e0486b','a23ad0','5a7bff'],['ffbe5c','ff7a45','e0486b','a23ad0','5a7bff','58e0e6']),(['effff6','9ff5d8','38d6c8','2f9fe8','5468ff','b48bff'],['9ff5d8','38d6c8','2f9fe8','5468ff','a37bff','e2c0ff'])]
    G['pq']=[Ser(170000,20+i,nf=46,cores=pal[i]) for i in range(3)]
    r=np.random.default_rng(8)   # outras águas-vivas / galáxias distantes: posição, tamanho, fase, giro
    G['lug']=[((-6.0,6.5,-1.6),.62,.3,0),((4.6,8.5,3.6),.75,.7,1),((-6.5,13,6.2),1.1,.1,2),((5.6,7.5,-5.2),.55,.9,2),((-3.9,10,7.0),.7,.5,1),((8.5,12,-1.8),.9,.2,0),((-9,20,-5),1.3,.8,1),((-4.6,17,-6.5),1.0,.45,0),((-5.6,0,-5.0),.5,.6,2)]
    u=np.linspace(-1,1,301);v=np.linspace(0,TAU,600,endpoint=False);el=u*np.pi/2;E,A=np.meshgrid(el,v,indexing='ij');G['esf']=(np.stack([np.cos(E)*np.cos(A),np.cos(E)*np.sin(A),np.sin(E)],-1).reshape(-1,3),bicho.grade(301,600))
    # peixes: anel e superfície
    n1,n2=7600,1900;G['nf']=(n1,n2);rr=np.concatenate([r.choice([10.2,11.1,12.3,13.0,14.6,15.6],n1,p=[.12,.2,.24,.16,.18,.10])+r.normal(0,.28,n1),RP+.18+r.exponential(.38,n2)]);G['fr']=rr;G['fa']=r.uniform(0,TAU,n1+n2)
    G['fz']=np.concatenate([r.normal(0,.16,n1),r.uniform(-.95,.95,n2)]);G['fl']=np.concatenate([r.uniform(.30,.56,n1),r.uniform(.20,.36,n2)]);G['ff']=r.uniform(0,TAU,n1+n2)
    uu=np.clip((rr-10)/5.8+r.normal(0,.13,n1+n2),0,1);uu[n1:]=r.choice([.05,.2,.95],n2)+r.normal(0,.04,n2);G['fc']=rampa(uu,['ffb04a','ff7d52','e85fa0','8f7bff','3fb4ff','2fe0d8'],[0,.22,.42,.60,.80,1])
    m=1300000;ra=np.concatenate([r.uniform(9.6,16.4,m//2),r.choice([10.2,11.1,12.3,13.0,14.6,15.6],m-m//2)+r.normal(0,.16,m-m//2)]);G['ar']=ra;G['aa']=r.uniform(0,TAU,m);G['az']=r.normal(0,.05,m)
    b=.5+.5*np.sin(ra*9)*np.sin(ra*3.3+1);G['ac']=rampa(np.clip((ra-9.6)/6.8,0,1),['ffd08a','ff8a5c','c7508f','5a6cff','2fc4d6','1a6f86'],[0,.2,.42,.62,.85,1]);G['aw']=((.25+.9*b)*np.where((ra>13.5)&(ra<14.15),.06,1)*r.uniform(.3,1.6,m)).astype('f4')
    a,b_=np.radians(17),np.radians(-12);Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Ry=np.array([[np.cos(b_),0,np.sin(b_)],[0,1,0],[-np.sin(b_),0,np.cos(b_)]]);G['RA']=(Ry@Rx).T
    G['gol']=bicho.Golfinho();G['V']=[molde(k) for k in(1,2,3,4)]+[molde(5,1.,1),molde(6,1.,2),molde(7,1.,3)];monta_cores()
    n=G['ser'].n;P_=G['ser'].forma(0.,1.,0.)[0];rk=np.clip(np.hypot(P_[:,0],P_[:,1])/3.4,0,1.15);G['rk']=rk;G['te']=np.arctan2(P_[:,1],P_[:,0]);G['hv']=r.random(n).astype('f4');G['rn']=r.normal(size=n).astype('f4');G['tr']=r.normal(size=(n,3)).astype('f4');G['tf']=r.random(n)
WK=np.array([(14.5,-3,27.5,-22),(16.5,-2,42.5,-14.0),(18.4,-1.2,57,-7.4),(20.2,-1,72,-2.2),(21.8,-1.0,87,.9),(23.4,-.6,102.5,.9),(25.2,1.4,120,-3.4)]);_wo=CubicSpline(WK[:,0],WK[:,1:])
WN=[(50.5,-.3,106,1.6),(52.4,0,113.5,3.6),(54.14,.3,122,5.0),(56.0,.2,135,0),(57.4,0,146.5,-13),(58.4,0,155.5,-7.5),(59.73,0,166.5,14.5),(60.8,0,175.5,12.5),(61.6,0,182,-1.5),(62.6,0,190,-20),(64.5,-2,206,-29),(67,-14,232,-21),(69.5,-26,262,-6),(72,-24,296,8),(74.5,3,310,20),(77,26,290,27),(79.5,24,256,30),(82.6,0,232,36)]
wt=np.array([29.5,32,34.5,37,39.5,42,44.8,47.5]+[k[0] for k in WN]);wv=np.array([_wo(ot(t)) for t in wt[:8]]+[k[1:] for k in WN]);_wk=CubicSpline(wt,wv)
AK=np.array([(10.2,2,21,12.0),(12.2,8.2,33.0,6.4),(13.8,13.6,41.0,5.8),(15.2,14.4,49.5,6.8),(16.8,9.5,61,7.0),(18.6,-1,77,10.5),(20,-12,90,17)]);_ak=CubicSpline(AK[:,0],AK[:,1:])
def base3(d,banco=0.,up=(0,0,1)):
    d=d/np.linalg.norm(d);y=np.cross(up,d);y/=np.linalg.norm(y);z=np.cross(d,y);c,s=np.cos(banco),np.sin(banco);return np.stack([d,y*c+z*s,z*c-y*s])      # linhas: x,y,z

PA=dict(arco=['12d6d0','1f8cff','5a3cff','b02cf0','ff2f9a','ff4a3a','ff9a1a','ffe04a','43f08a'],mar=['0affd0','12c8f0','1f7bff','3a3cff','8a3cff','f06bff'],fogo=['a02aff','ff2f8a','ff3a4a','ff6a1f','ffa01f','ffdc5a'],lima=['e6ff3a','6af05a','10dca0','10b0f0','2a5aff','4a2ad0'],rosa=['ffa02a','ff4a4a','ff2a9a','d02af0','6a2aff','2a6aff'],doce=['12e0d0','35b0ff','7a6aff','ff6ac8','ff4a6a','ffc23a'])
NV=np.array([0,198.,22])
def vista(t,d,x,y):c=camera(t);return c.o+c.d*d+c.r*(x*d/c.f)-c.u*(y*d/c.f)
XP=[];FG=[]
FQ=[(62.53,19,250,-330,1.75,0),(63.47,16,-290,-120,1.8,1),(64.40,22,330,-520,2.0,2),(65.33,15,150,40,1.7,1),(65.80,23,-330,-560,1.9,0),(66.26,18,-250,330,1.7,2),(67.20,16,20,-90,2.1,0),(68.13,18,-240,-330,1.9,1)]
EX={}
def gira(k,t,m):
    if m<4:return
    c=camera(t);v=(-c.d+.75*c.u*(1 if int(k*7)%2 else -1)+.45*c.r) if m!=5 else (c.u*.9+c.r*.55*(1 if int(k*7)%2 else -1)-.25*c.d);v/=np.linalg.norm(v);a=np.cross(v,[.3,.2,.9]);a/=np.linalg.norm(a);EX[k]=np.stack([a,np.cross(v,a),v])
def monta_cores():
    """t0, centro, raio, molde, paleta, vida, abertura, giro, forca"""
    X=XP;X.clear();FG[:]=[(t,vista(t+1.1,d,x,y),S,k) for t,d,x,y,S,k in FQ]
    for t,d,x,y,R,m,p in((1.93,25,-330,-560,3.6,0,'lima'),(3.80,26,350,-620,5.2,4,'mar'),(5.15,30,-400,560,5.,1,'fogo'),(9.22,19,-60,-160,6.2,4,'rosa'),(12.0,30,330,-560,6.,5,'mar'),(14.99,72,-330,520,15,6,'rosa'),(16.85,78,330,-620,15,2,'lima'),(18.73,85,260,-420,26,5,'mar'),(20.63,90,-430,-620,20,4,'doce'),(23.40,75,-330,560,18,6,'lima'),(26.7,80,300,-640,15,3,'fogo'),
     (29.87,80,320,-560,21,4,'rosa'),(31.80,90,-330,-640,22,6,'lima'),(33.63,85,330,-620,19,1,'doce'),(35.36,85,260,520,23,5,'fogo'),(39.2,80,-260,-560,19,4,'mar'),(41.06,80,330,480,19,6,'rosa'),(42.95,80,-330,620,15,0,'doce'),(44.81,90,300,-560,27,6,'doce'),(46.61,80,-340,-640,18,1,'fogo'),(48.55,85,330,-300,19,4,'lima'),(50.35,95,-380,-420,28,5,'rosa')):X.append((t,vista(t+1.2,d,x,y),R,m,p,3.2,1.5,.12,.75));gira(t,t+1.2,m)
    for t,c,R,m,p,v,tau,g,f in((54.14,NV,47,0,'arco',2.0,.50,.14,1.),(56.01,vista(56.55,62,120,-230),25,4,'mar',1.7,.50,.2,1.25),(56.94,(35,205,36),18,2,'lima',2.4,.6,-.2,1.),(57.87,(0,157,-17),13.5,3,'fogo',2.6,.55,.0,1.),(59.73,(-27,178,17),21,1,'doce',2.0,.60,.15,1.),(60.66,(-30,203,2),14,4,'lima',1.6,.5,.3,1.),(61.60,(0,184,-14),17,0,'rosa',2.0,.50,0,1.),
     (69.05,(1,283,-7),17,3,'fogo',2.4,.6,.4,1.),(70.91,(1.5,283,6),9.,2,'lima',1.2,.5,.8,1.),(72.78,(5.5,290,17),7.5,1,'doce',1.05,.5,-.8,1.),(74.65,(-2,282,10),9.,0,'mar',1.3,.5,.8,1.),(76.51,(0,280,1),12.5,3,'rosa',.95,.55,1.2,1.),(78.38,(0,280,3),9.2,2,'lima',.62,.36,1.6,1.35),(80.29,(0,280,-7),9.5,0,'arco',.95,.42,2.6,1.)):X.append((t,np.array(c,float),R,m,p,v,tau,g,f))
    for t,d,x,y,R,m,p in((62.07,60,-160,-60,20,5,'doce'),(63.47,75,330,480,20,2,'fogo'),(64.87,80,-330,-560,28,6,'rosa'),(66.26,80,360,-420,26,4,'mar'),(67.67,85,-330,520,22,1,'doce')):X.append((t,vista(t+.9,d,x,y),R,m,p,1.9,.5,.2,.9));gira(t,t+.9,m)
    for i,(t,c,S,k) in enumerate(FG):X.append((t,np.array(c,float),(3.5 if i!=6 else 6.2)*S/1.8,i%4,('fogo','mar','lima','rosa','doce','fogo','doce','rosa')[i],.80,.30,.3,1.))
    gira(56.01,56.55,4);gira(60.66,61.1,4)
    r=np.random.default_rng(77);k=2200;v=r.normal(size=(k,3));G['fd']=v/np.linalg.norm(v,axis=1)[:,None];G['fv']=r.uniform(.8,1.75,k);G['fh']=r.random(k)
    k=150000;v=r.normal(size=(k,3))*[1,.9,1];G['id']=v/np.linalg.norm(v,axis=1)[:,None];G['ir']=r.uniform(14,95,k);G['it']=54.05-2.6*r.random(k)**.75;G['iq']=r.random(k);G['ic']=rampa(r.random(k),['12d6d0','4a7bff','b04cf0','ff5a9a','ffb04a','ffffff'],np.linspace(0,1,6))
def fagulha(t,t0,c,R,pal,tau,f):
    a=t-t0
    if not 0<a<1.9:return None
    S=36;u=np.linspace(0,1,S);aa=np.maximum(a-u*.13*(1+a),0)[None];r=R*(1-np.exp(-aa/(tau*.75))+.05*aa)*G['fv'][:,None];P=(G['fd'][:,None]*r[...,None]).reshape(-1,3)+c
    pl=PA[pal];C=np.repeat(rampa(G['fh'],pl,np.linspace(0,1,len(pl)))*.6+.4,S,0);w=((1-u)[None]**1.6*np.exp(-a/.55)*(.25+.9*G['fh'][:,None]**2)*f).reshape(-1);return P,C.astype('f4'),w.astype('f4')
def golf(t):
    """golfinhos vivos em t: funcao do caminho, tamanho, fase, cor do rastro"""
    L=[]
    if 31.5<t<52:
        for i in range(7):
            f=i*2.399;lado=1 if i%3 else -1
            def p(x,i=i,f=f,lado=lado):
                q=_wk(np.clip(x+1.1+.25*np.sin(f),29.5,82));u=(x-35.4)/BAR/2*TAU+f;en=1-e(32.6,35.4,x-.25*i);sa=e(48.5,52,x)
                return q+np.array([lado*(6.0+1.6*np.sin(f*3)+1.2*np.sin(u*.5)),-6+3.1*i+3*sa+(-26)*en,3.4+2.6*np.sin(u)+1.0*np.sin(f)-9*en+6*sa])
            L.append((p,3.0+.5*np.sin(f*2),f,i,32.7+.25*i,51.6))
    if 57.5<t<62.6:
        for i in range(9):
            t0=57.95+.20*i;f=i*1.7;x0=(9+3.2*np.sin(f*2.1),-10-2*np.sin(f))[i%2];y0=149+3.6*i;h=17+4*np.sin(f)
            def p(x,t0=t0,x0=x0,y0=y0,h=h):a=(x-t0)/2.35;return np.array([x0+2*a,y0+15*(a-.5)+7,-16+4*h*a*(1-a)*1.25])
            L.append((p,3.6,f,i,t0,t0+2.35))
    if 62.4<t<73.5:
        for i in range(8):
            f=i*2.399;R0=3.4+1.1*(i%3)
            def p(x,f=f,R0=R0,i=i):
                v=_cs(min(x+.95+.10*i,TT-.1))+dr*min(x+.95+.10*i,TT-.1);w=e(69.5,71.5,x);en=1-e(62.4,64.2,x-.15*i);u=x*1.5*(1 if i%2 else -1)+f;d=v[3:6]-v[:3];d/=np.linalg.norm(d);q=v[:3]+d*(7+1.3*i)
                h=q+np.array([R0*np.cos(u),0,R0*np.sin(u)*.9-14*en]);an=1.25*(x-69)+f;r=3.0+.5*(i%4);z=1.5+4.2*(x-69.6)+.6*i
                return h*(1-w)+np.array([r*np.cos(an),280+r*np.sin(an),z])*w
            L.append((p,2.6,f,i,62.4+.15*i,73.4))
    return [g for g in L if g[4]<t<g[5]]
RC=['12e0d0','ff5a7a','ffb03a','8a5cff','4af08a','ff6ac8','3a9aff','ffd84a','c86bff']
def furacao(t):return e(67.6,70.6,t)
def quadro(t,limpo=False):
    t=t%TT;c=camera(t);o=ot(t);M=Malhas();pts=[]
    SOL=np.array([-.62,-.50,.60]);SOL/=np.linalg.norm(SOL);SUP=np.array([.18,.10,.98]);SUP/=np.linalg.norm(SUP)
    bat=np.exp(-(((t-.07)/BT)%1.)*3.2)*(.5+.5*e(18,19,t));cheio=np.linalg.norm
    LZ=[];Lay=[]                                            # luzes das explosoes; camadas por distancia
    foco=c.o+c.d*22;tot=0.
    for (t0,q,R,m_,p,v,tau,g,f) in XP:
        a=t-t0
        if 0<a<v*2.3:
            b=f*(np.exp(-a/.20)+.55*np.exp(-a/(v*.7)));d=q-foco;dd=np.linalg.norm(d);k=b*min(1.,(2.2*R/max(dd,1))**2)
            if k>.02:pl=PA[p];cm=hx(pl[len(pl)//2])*.55+hx(pl[1])*.22+hx(pl[-2])*.22;LZ.append((k,d/dd,cm));tot+=k
    LZ.sort(key=lambda x:-x[0]);LZ=LZ[:3];esc=e(51.2,53.9,t)*(t<B0)
    # ---- planeta-cardume
    if 2.4<o<25 and t<54.2:
        V,F=G['esf'];gi=t*.06;cg,sg=np.cos(gi),np.sin(gi);Q=np.stack([V[:,0]*cg-V[:,1]*sg,V[:,0]*sg+V[:,1]*cg,V[:,2]],1)@G['RA'];M.add(Q*RP+PL,F,V,np.zeros((len(V),4),'f4'),np.full(len(V),30.,'f4'),None,Q)
        cardume(t,c,M,anel(t));ra=G['ar'];aa=G['aa']+t*.26*1.55*(11/ra)**1.5;q=np.stack([ra*np.cos(aa),ra*np.sin(aa),G['az']],1)@G['RA']+PL
        dp=q-PL;s_=dp@SOL;per=np.linalg.norm(dp-s_[:,None]*SOL,axis=1);som=np.where((s_<0)&(per<RP),.05,1.)
        for h_ in(18.73,23.4,29.87):                       # onda de luz que corre no anel com o canto
            a=t-h_
            if 0<a<3:som=som*(1+4.5*np.exp(-((ra-9.6-3.4*a)/.7)**2)*np.exp(-a/1.6))
        pts.append((q,G['ac'],G['aw']*som))
    if 66.9<t<80.6:cardume(t,c,M,tornado(t))
    # ---- arraias
    if 10.4<o<19.6:
        for i,(dt,off,S,f) in enumerate(((0,(0,0,0),2.3,0),(-.75,(2.9,-1.6,-2.1),1.75,1.3),(-1.25,(-3.4,-.6,1.9),1.95,2.5))):
            tt=o+dt*.8
            if tt<AK[0,0]:continue
            q=_ak(tt)+off;d=_ak(tt,1);ac=_ak(tt,2);B=base3(d,-.05*ac[0]+.10*np.sin(t*.9+i));P=G['arr'].pose(TAU*(t-.07)/(2*BAR)+f,1.)*S;M.add(P@B+q,G['arr'].F,G['arr'].V,G['arr'].A,G['arr'].T)
    if 68.5<t<78.6:
        for i in range(5):
            an=lambda x:-.62*(x-69)+i*TAU/5;ra=lambda x:4.6+.8*np.sin(i*2+x*.5)+11*(1-e(68.5,70.4,x))+20*e(76.2,78.6,x);zz=lambda x:3+5.2*i+2.4*(x-71)*.9+1.5*np.sin(x+i)
            pp=lambda x:np.array([ra(x)*np.cos(an(x)),280+ra(x)*np.sin(an(x)),zz(x)]);q=pp(t);d=pp(t+.03)-q;B=base3(d,-.55);P=G['arr'].pose(TAU*(t-.07)/BAR+i*1.3,1.)*(1.6+.25*(i%3));M.add(P@B+q,G['arr'].F,G['arr'].V,G['arr'].A,G['arr'].T)
    # ---- baleia e filhote
    if 29.6<t<82:
        for (dt,off,L,f,na) in ((0,(0,0,0),26.,0.,0.),(-.8,(-6.2,3.5,5.6),10.5,1.1,.8)):
            of=np.array(off,float)
            if L<20 and t>54:of=of+np.array([-12,0,6])*e(54,58,t)
            q=_wk(max(29.5,t+dt))+of;d=_wk(max(29.5,t+dt),1);D_=d/np.linalg.norm(d);sal=e(56.5,58.5,t)*(1-e(62.5,64.5,t));Y0=np.array([-1.,0,0]) 
            if t<63.4:Y=Y0-D_*(Y0@D_);Y/=np.linalg.norm(Y);Z_=np.cross(D_,Y);bk=.10*np.sin(t*.35+f)-.06+(1.15*sal*e(58.6,61.4,t) if L>20 else 0);cb,sb=np.cos(bk),np.sin(bk);B=np.stack([D_,Y*cb+Z_*sb,Z_*cb-Y*sb])
            else:B=base3(d,.10*np.sin(t*.35+f)-.06+1.15*(1-e(63.4,66,t))*(L>20)-.35*e(66,70,t))
            f_=TAU*(t-.07)/(4*BAR)*(1 if L>20 else 2)*1.+f+(TAU*1.0*e(50,58,t));P=G['bal'].pose(-f_,1.+.6*sal,.55*np.sin(f_*.5+na)-.05,.05*np.sin(t*.4)+.10*sal,.0,.26-.20*e(20.0,22.0,o)+.45*sal)*L;M.add(P@B+q,G['bal'].F,G['bal'].R,G['bal'].A,G['bal'].T)
    # ---- golfinhos
    for p0,S,f,ic,ta,tb in golf(t):
        d0=float(np.linalg.norm(p0(t)-c.o))
        def p(x,p0=p0):
            q=p0(x)
            if t>52:return q
            v=q-c.o;l=np.linalg.norm(v)+1e-6;return c.o+v/l*8.6*(1+(l/8.6)**4)**.25
        q=p(t);d=p(t+.02)-p(t-.02);B=base3(d,.15*np.sin(t+f));tm=np.clip((t-ta)/.5,0,1)*np.clip((tb-t)/.5,0,1);tm*=float(np.clip((d0-3.6)/3.4,0,1) if t>52 else e(3.2,6.4,d0))
        if tm<=.01:continue
        P=G['gol'].pose(-t*7.5+f,1.,-.12)*S*tm;M.add(P@B+q,G['gol'].F,G['gol'].V,G['gol'].A,G['gol'].T)
        nr=9000;r=np.random.default_rng(ic+3);u=r.random(nr)**1.3;ca=np.stack([p(x) for x in t-np.linspace(0,1.5,26)]);k=u*25;i0=np.minimum(k.astype(int),24);fu=(k-i0)[:,None];P=ca[i0]*(1-fu)+ca[i0+1]*fu;an=u*22+r.integers(0,3,nr)*TAU/3+t*2;d_=d/np.linalg.norm(d);y=np.cross(d_,[0,0,1.]);y/=np.linalg.norm(y)+1e-6;zq=np.cross(y,d_);ra=S*(.02+.10*u)[:,None]
        P=P-d_*S*.35+(y*np.cos(an)[:,None]+zq*np.sin(an)[:,None])*ra+r.normal(size=(nr,3))*(.02+.10*u)[:,None]*S*.35;C=np.tile(hx(RC[ic%9]),(nr,1))*.9+np.array([.06,.06,.08]);C=C*(1-.55*u)[:,None]+hx(RC[(ic+3)%9])*(.55*u)[:,None];pts.append((P,C.astype('f4'),((1-u)**1.4*3.2*tm*r.gamma(1.5,.7,nr)*(t-1.5*u>ta)).astype('f4')))
    wb=e(16,18.5,o)*(1-e(50.5,53,t));wm=e(3.2,5.5,o)*(1-e(8,10,o))
    noi=max(esc,(t>=B0)*(1-.62*e(55.5,58.5,t)-.30*e(67,70,t)+.62*e(80,82.4,t)*0)*(1-e(79,82.4,t)))
    LU=[SUP,SOL];LC=[np.array([.62,1.15,1.35])*(.7+.8*wb)*(1-.75*noi),np.array([2.7,1.55,.80])*(1.+.3*wb)*(1-.92*noi)];AMB=np.array([[.30,.62,.80],[.20,.15,.38]])*(1-.7*noi)
    if t>50.3 and t<B0:LU.append((NV-foco)/np.linalg.norm(NV-foco));LC.append(np.array([3.4,3.0,2.6])*e(50.3,53.8,t))
    for k,d,cm in LZ:LU.append(d);LC.append(cm*k*2.9);AMB=AMB+cm[None]*k*np.array([[.24],[.22]])
    R=M.rende(c,LU,LC,AMB,t,wb)
    im=ceu(c,SUP,.55*wb+.40*wm,t,(.92+.12*bat)*(1-.82*esc)*(1+.35*min(tot,1.6)))
    if R is None:O=np.zeros((H,W,3),'f4');m=np.zeros((H,W),'f4');Z=np.full((H,W),1e9,'f4')
    else:O,m,Z=R
    st=np.zeros((H,W,3),'f4');estrelas(c,Z,st,1.-.7*esc,120*t/TT)
    im=im+st;F_=O.copy()
    # ---- estrela que chama e luz sugada
    if 47<t<B0+.05:
        x,y,z=c.pr(NV[None]);cr=e(47,53.6,t)*(1-.9*e(53.86,54.10,t));yy,xx=np.mgrid[0:H,0:W].astype('f4');rr=np.sqrt((xx-x[0])**2+(yy-y[0])**2)+.5;s_=3+42*cr**2;gl=cr*(1.6*np.exp(-(rr/s_)**2)+.55*(s_/(rr+s_))**2.2);oc=(Z>1e8) if True else 1
        im+=gl[...,None]*np.array([1.,.86,.72],'f4');F_+=(gl*.16*m)[...,None]*np.array([1.,.7,.6],'f4')
    if B0<=t<B0+.9:                                         # clarao da explosao
        x,y,z=c.pr(NV[None]);a=t-B0;yy,xx=np.mgrid[0:H,0:W].astype('f4');rr=np.sqrt((xx-x[0])**2+(yy-y[0])**2);gl=2.2*np.exp(-a/.075)*(1/(1+(rr/(170+900*a))**2.4));im+=gl[...,None]*np.array([1.,.33,.60],'f4');F_+=(gl*.25*m)[...,None]*np.array([1.,.33,.60],'f4')
    if 51.2<t<B0+.1:
        ta=G['it'];u=np.clip((t-(ta-1.5))/1.5,0,1);u2=np.clip(u-(.035+.05*u)*G['iq'],0,1);rad=G['ir']*(1-u2**2.6);P=NV+G['id']*rad[:,None];zz_=np.maximum((P-c.o)@c.d,4);w=np.clip(u*3,0,1)*(u<1)*(.35+1.5*u)*(np.clip(zz_/26,.4,6)**2)*9.;pts.append((P,G['ic'],w.astype('f4')))
    ac=np.zeros((H,W,3),'f4')
    for P,C,w in pts:
        zz=(np.asarray(P)-c.o)@c.d;ac+=luzes(P,C,np.clip(w*np.clip(26/np.maximum(zz,.5),.1,4)**2*.040,0,.8),c,Z)
    # ---- a galaxia que e agua-viva (no comeco aqui; no fim, nascendo do furacao)
    gir=TAU*t/TT*5;ap=lambda v:Lay.append(v);pul_=1+3.*np.exp(-((t-82.11)%TT)/.35)*(((t-82.11)%TT)<2)
    if o<11.5 and t<40 or t>67.4:
        s=G['ser'];fim=t>50;ab=base(t);P,C,w,fa=s.forma(t,ab,gir)
        if fim:
            hv=G['hv'];rk=G['rk'];fr=e(0,1,np.clip((t-76.3-1.7*(1-rk)-.9*G['tf'])/3.4,0,1));rg=np.hypot(P[:,0],P[:,1]);tg=np.arctan2(P[:,1],P[:,0]);rv=(7.4+7.5*hv**1.25)*(1+.11*G['rn'])+7*(1-e(67.4,70.2,t));z_=44*hv*(.25+.75*e(67.6,72.5,t))+.5*G['tr'][:,2]
            dth=(hv*8.5+(82.3-t)*-1.35*(11/np.maximum(rv,6)))+.10*G['tr'][:,0];inv=1-fr;xo=t-80.29;r_=(rg*fr+rv*inv)*(1+(0 if xo<0 else .55*np.exp(-xo/.55)*np.sin(min(1,xo/.22)*np.pi/2)));th=tg+dth*inv;P=np.stack([r_*np.cos(th),r_*np.sin(th),P[:,2]*fr+z_*inv],1).astype('f4')
            if t<80:P=P+nz3(P,.35,33)*(.55*inv)[:,None].astype('f4')
            nas=np.clip((t-67.4-2.6*hv)/.9,0,1);w=w*nas*(1+2.4*inv);P=P+P3
        else:P=P+np.array([0,0,1.2*e(4,11,o)],'f4')
        x,y,zz=c.pr(P);k=np.clip(9.0/np.maximum(zz,1.0),.2,2.6)**1.7;v=1-e(9.5,11.5,o) if not fim else 1.;I=luzes(P,C,np.minimum(w*k*.112*(1+.10*bat)*pul_**.6,.5).astype('f4'),c,Z)*v;ac+=I
        j=fa;mm=(.5+2.2*np.random.default_rng(2).random(len(j))**3)*(.55+.45*np.sin(t*TAU/TT*np.random.default_rng(6).integers(20,80,len(j))+j))*(w[j]>0)*.55*(v if not fim else e(79,82,t));astros(x[j].astype('f4'),y[j].astype('f4'),zz[j].astype('f4'),mm.astype('f4'),np.full(len(j),.95,'f4'),np.clip(C[j]*.6+.5,0,1).astype('f4'),Z,ac)
    if o<13 and t<40 or t>78.6:
        fim=t>40;v=1. if o<9 else 1-e(9,13,o);v=e(78.6,82.4,t) if fim else v
        for i,(q,S,f,k_) in enumerate(G['lug']):
            q=np.array(q)+(P3 if fim else 0);h=.0 if fim else (1.4+.5*f)*e(3,13,o);x,y,zz=c.pr(q[None])
            if zz[0]<-3 or abs(x[0]-W/2)>W*1.6 or abs(y[0]-H/2)>H*1.2:continue
            s=G['pq'][k_];P,C,w,fa=s.forma(t,base(t),gir*(1 if i%2 else -1)+f*6,f*1.25);P=inclina(P,i)*S+q+np.array([0,0,h]);zz=(P-c.o)@c.d;ac+=luzes(P,C,w*np.clip(9*S/np.maximum(zz,.8),.05,3)**1.7*1.15*v,c,Z)
    # ---- fogos que viram aguas-vivas
    for i,(t0,q,S,k_) in enumerate(FG):
        a=t-t0-.12
        if not(0<a<9.5) or t>73.5:continue
        q=np.array(q,float)+np.array([0,0,.55*a]);x,y,zz=c.pr(q[None])
        if zz[0]<-4 or abs(x[0]-W/2)>W*2.2:continue
        S_=S*(1-np.exp(-a/.28));ab=1-e(.10,1.25,a);s=G['pq'][k_];P,C,w,fa=s.forma(t,ab,.5*t+i,i*.21);P=inclina(P,i+2)*S_+q;zz=(P-c.o)@c.d;v=min(1.,a/.25)*(1+3.*np.exp(-a/.45))*(1-e(71.5,73.5,t));I=luzes(P,C,np.minimum(w*np.clip(9*S/np.maximum(zz,.8),.05,3)**1.7*1.25*v,.6).astype('f4'),c,Z);Lay.append((max(.2,float(np.linalg.norm(q-c.o))-2.2*S*e(.15,.8,a)),'p',I))
    # ---- explosoes
    Zm=Zx=None
    for (t0,q,R,m_,p,v,tau,g,f) in XP:
        a=t-t0
        if not 0<a<v*2.3:continue
        r=R*((1-np.exp(-a/tau))+.10*a/(.6+.2*v));d=np.linalg.norm(q-c.o);Lay.append((float(d),'v',(a,q,r*(1-.80*e(80.95,82.45,t)*(t>80)),m_,p,v,g+(1.3*e(80.9,82.4,t) if t>80 else 0),f,tau,t0)))
        F=fagulha(t,t0,q,R,p,tau,f*(1. if v!=3.2 else .5))
        if F:
            P,C,w=F;zz=(P-c.o)@c.d;Lay.append((max(.1,float(d)-R*.8),'p',luzes(P,C,np.clip(w*np.clip(d/np.maximum(zz,.5),.1,3)**2*.30,0,.9),c,Z)))
    Lay.append((9. if (t>67.4) else (float(np.linalg.norm(c.o)) if t<18 else 30.),'p',ac))
    Lay.sort(key=lambda x:-x[0])
    for d,tp,x in Lay:
        if tp=='p':F_+=x;continue
        a,q,r,m_,p,v,g,f,tau,t0_=x;q=q+np.array([0,0,7.*e(80.8,82.0,t)*(t0_>80)]);h,w=H//2,W//2
        if Zm is None:Zm=cv2.erode(Z.reshape(h,2,w,2).min((1,3)),np.ones((5,5)));mk=(cv2.dilate(m.reshape(h,2,w,2).max((1,3)),np.ones((5,5)))>0).astype('u1');Zi=np.full((h,w),1e9,'f4');um=np.ones((h,w),'u1')
        aa=a*2.3/v;k=np.exp(-a/.28);pl=PA[p];PT=rampa(np.linspace(0,1,len(pl)),pl,np.linspace(0,1,len(pl)));kv_=.75*e(v*.55,v*1.7,a)*(p=='fogo');PT=(PT*(1-kv_)+hx('c0286a')*kv_).astype('f4');so=1-e(v*1.0,v*2.25,a);far=v==3.2
        if t>80:so*=1-e(81.5,82.5,t)
        if t<B0:so*=1-e(51.6,53.8,t)
        if so<.01:continue
        par=np.array([.10+.13*aa,(15. if not far else 7.)*np.exp(-aa*.22)*so,.38+6.5*k,(.80+.9*k)*(1 if not far else .8),.50+.4*k,.10+.05*aa,(130 if R>14 else 90),a*.3,1.,.86,.60],'f4');I=np.zeros((h,w,3),'f4');Tr=np.ones((h,w),'f4');Rm=EX.get(t0_);co,cM=(c.o,c.M) if Rm is None else (q+Rm@(c.o-q),(c.M@Rm.T));ar_=(G['V'][m_],np.float32(ESC),co.astype('f4'),np.ascontiguousarray(cM.astype('f4')),np.float32(c.f),q.astype('f4'),np.float32(r),np.float32(g*a),PT)
        fino=np.float32(1. if R>14 else 0.);marcha(*ar_,Zi,I,Tr,par,RU,um,fino)
        up=lambda A,ip_:cv2.resize(A,(W,H),interpolation=ip_);T1=up(Tr,1);I1=up(I,2).clip(0);im=im*T1[...,None]+I1
        if mk.any():
            I2=np.zeros((h,w,3),'f4');Tf=np.ones((h,w),'f4');marcha(*ar_,Zm,I2,Tf,par,RU,mk,fino);b_=mk[...,None]>0;I2=np.where(b_,I2,I);Tf=np.where(mk>0,Tf,Tr);F0=F_;F_=F_*up(Tf,1)[...,None]+up(I2,2).clip(0)*m[...,None]
            if t>67:
                if Zx is None:
                    Zx=cv2.dilate(np.where(Z<1e8,Z,0).reshape(h,2,w,2).max((1,3)).astype('f4'),np.ones((5,5)));mk2=((mk>0)&(Zx>Zm*1.04+.3)).astype('u1');zn,zf=up(Zm.clip(0,1e4),0),up(Zx,0);lon=(np.clip((Z.clip(0,1e4)-zn)/np.maximum(zf-zn,1e-3),0,1)*(zf>zn*1.04+.3)).astype('f4')[...,None]
                if mk2.any():
                    I3=np.zeros((h,w,3),'f4');T3=np.ones((h,w),'f4');marcha(*ar_,Zx,I3,T3,par,RU,mk2,fino);b3=mk2>0;I3=np.where(b3[...,None],I3,I2);T3=np.where(b3,T3,Tf);A_=up(Tf,1)[...,None]*(1-lon)+up(T3,1)[...,None]*lon;B_=up(I2,2).clip(0)*(1-lon)+up(I3,2).clip(0)*lon;F_=F0*A_+B_*m[...,None]
        else:F_=F_*T1[...,None]
    im=im*(1-m[...,None])+F_
    a=t-B0;ex=1.+(.9*np.exp(-a/.10) if a>=0 else 0)
    for q,f in FORTES[1:]:
        if 0<=t-q<1:ex+=.22*f*np.exp(-(t-q)/.12)
    return fecha(im,1.25*ex)
def inclina(P,i):b=.5*np.sin(i*2.1);return P@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]).T
def anel(t):
    n1,n2=G['nf'];r=G['fr'];om=np.where(np.arange(n1+n2)<n1,1.2*(11/r)**1.5*.34,.17*(1+.5*np.sin(G['fz']*9)));a=G['fa']+om*t;sup=np.arange(n1+n2)>=n1
    rx=np.where(sup,r*np.sqrt(1-G['fz']**2),r);z=np.where(sup,r*G['fz'],G['fz']+.10*np.sin(a*5+G['ff']));rx=rx+.06*np.sin(t*2.1+G['ff'])
    p=np.stack([rx*np.cos(a),rx*np.sin(a),z],1);d=np.stack([-np.sin(a),np.cos(a),.12*np.cos(t*2+G['ff'])],1);return p@G['RA']+PL,(d/np.linalg.norm(d,axis=1)[:,None])@G['RA'],G['fl'],G['fc'],G['RA'][2],11.
def tornado(t):
    """os mesmos peixes viram um furacao; a cada pancada uma onda abre o cardume"""
    n=len(G['fr']);u=(G['ff']/TAU);h=(u*46+3.2*(t-69)+0)%46;v=np.clip((t-67-2.2*u),0,1.6)/1.6;v=v*v*(3-2*v);fim=e(76.6,80.4,t-.6*u);r=(8.6+7.2*(h/46)**1.2)*(1+.10*np.sin(G['fa']*7))+(G['fr']%1-.5)*2.4+26*(1-v);on=0
    for q,f in FORTES:
        a=t-q
        if q>68 and 0<a<1.6:on=on+f*np.exp(-a/.5)*np.sin(np.clip(a/.35,0,1)*np.pi/2)*np.exp(-((h-6-22*a)/13)**2)*3.2
    r=(r+on)*(1-fim)+(1.2+2.6*u)*fim;h2=h*(1-fim)+.1*np.sin(G['fa']*5)*fim;a=G['fa']+h*.16+1.35*(t-69)*(10.5/np.maximum(8.6+7.2*(h/46)**1.2,1))+2.5*fim
    p=np.stack([r*np.cos(a),r*np.sin(a),h2-3],1)+P3;d=np.stack([-np.sin(a),np.cos(a),.24+.10*np.sin(t*2+G['ff'])],1);d/=np.linalg.norm(d,axis=1)[:,None];S=G['fl']*1.75*np.clip(h/3,0,1)*np.clip((46-h)/3,0,1)*np.clip(v*3,0,1)*(1-e(78.6,80.4,t-.3*u))
    k=(h/46*3.2+G['fa']/TAU*.6+.25*(t-69))%1.;C=rampa(k,['ffb04a','ff5a52','f048b0','8f5bff','2f9aff','20e0d0','9af06a','ffb04a'],np.linspace(0,1,8));return p,d,S,C,np.array([0,0,1.]),12.
def cardume(t,c,M,D):
    p,d,fl,fc,up,vel=D;x,y,zc=c.pr(p);px=fl*c.f/np.maximum(zc,.1);fl=fl*np.minimum(1,150/np.maximum(px,1))*np.clip((zc-1.5)/2.5,0,1);px=fl*c.f/np.maximum(zc,.1);vis=(zc>.6)&(x>-160)&(x<W+160)&(y>-160)&(y<H+160)&(px>1.6);gr=px>70
    for (v0,f0),ix in((G['px'],np.flatnonzero(vis&~gr)),(G['pg'],np.flatnonzero(vis&gr))):
        if not len(ix):continue
        Y=np.cross(up,d[ix]);Y/=np.linalg.norm(Y,axis=1)[:,None];Z=np.cross(d[ix],Y);L=fl[ix];ro=.22*np.sin(t*2.6+G['ff'][ix]*2)[:,None];Y,Z=Y*np.cos(ro)+Z*np.sin(ro),Z*np.cos(ro)-Y*np.sin(ro)
        cau=np.clip(.25-v0[:,0],0,1)**1.3;lat=.34*cau[None]*np.sin(t*vel+G['ff'][ix][:,None]-3.2*(.5-v0[:,0])[None])
        Vv=(p[ix][:,None]+(d[ix][:,None]*v0[None,:,0,None]+Y[:,None]*(v0[None,:,1]+lat)[...,None]+Z[:,None]*v0[None,:,2,None])*L[:,None,None]).reshape(-1,3);nv=len(v0)
        Ff=(f0[None]+np.arange(len(ix))[:,None,None]*nv).reshape(-1,3).astype(np.int32);M.add(Vv,Ff,np.tile(v0,(len(ix),1)),np.zeros((len(Vv),4),'f4'),np.full(len(Vv),20.,'f4'),np.repeat(fc[ix],nv,0))
if __name__=='__main__':
    a=sys.argv;import numba;numba.set_num_threads(int(os.environ.get('NT','4')));ini()
    if a[1]=='filme':                                       # filme pasta resto divisor [t0 t1] [passo]
        re,di=int(a[3]),int(a[4]);t0,t1=(float(a[5]),float(a[6])) if len(a)>6 else (0,TT);ps=int(a[7]) if len(a)>7 else 1;os.makedirs(a[2],exist_ok=True);N_=int(round(TT*FPS));tod=[i for i in range(N_) if t0<=i/FPS<t1];L=[]
        for k in (0,4,2,6,1,3,5,7):L+=[i for i in tod if i%8==k and i%ps==0]
        for i in L[re::di]:
            n=f'{a[2]}/{i:04d}.jpg'
            if not os.path.exists(n):b=quadro(i/FPS);cv2.imwrite(n+'.tmp.jpg',b,[1,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);os.rename(n+'.tmp.jpg',n)
    if a[1]=='fotos':
        for t in map(float,a[2:]):
            t0=time.time();q=quadro(t);cv2.imwrite(f'm/{t:05.2f}.png',q);print(t,round(time.time()-t0,1),flush=True)
