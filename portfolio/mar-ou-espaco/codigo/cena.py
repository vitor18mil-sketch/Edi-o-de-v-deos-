# "Mar ou espaço?": o mundo inteiro, a câmera e o tempo. Laço de 30 s.
import numpy as np,cv2,sys,os,time
from scipy.interpolate import CubicSpline
from mot import *;import bicho
TT=30.;FPS=30;BT=.625
P3=np.array([0,120.,0]);PL=np.array([6,46.,2]);RP=7.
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
kt=np.array([k[0] for k in K]+[TT]);kv=np.array([list(k[1])+list(k[2])+[k[3],k[4]] for k in K]+[list(np.array(K[0][1])+P3)+list(np.array(K[0][2])+P3)+[K[0][3],K[0][4]]],float)
dr=np.array(list(P3)*2+[0,0])/TT;_y=kv-dr*kt[:,None];_y[-1]=_y[0];_cs=CubicSpline(kt,_y,bc_type='periodic')
def camera(t):v=_cs(t%TT)+dr*(t%TT);return Cam(v[:3],v[3:6],v[6],v[7])
# ---- pulso da água-viva: 1 a cada 2 batidas; contrai rápido, abre devagar
def pul(t):
    x=(np.asarray(t)/(2*BT))%1.;return np.where(x<.30,.5-.5*np.cos(np.pi*x/.30),.5+.5*np.cos(np.pi*(x-.30)/.70))      # 1 = contraída
def base(t):t=t%TT;return 1-e(1.9,4.9,t)*(1-e(24,25,t))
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
        w=TAU/TT;f=s.fo;am=.10+.34*S
        rb=np.where(s.la,s.ri*(1+.5*S),(s.ri*(1.02-.16*pt))*(1-.42*S))+am*.38*np.sin(sL*5.2-w*12*t+f);tb=s.th1+.8+.55*sL+am*.75*np.sin(sL*4.1-w*9*t+f*1.7)
        zb=np.where(s.la,.26-.16*np.cos(s.th1*3+s.fo)-sL*2.9,.02+.10*pt-sL*(3.5+.45*pt))
        x=ra*np.cos(ta+gi)*ab+rb*np.cos(tb+gi)*(1-ab);y=ra*np.sin(ta+gi)*ab+rb*np.sin(tb+gi)*(1-ab);zz=za*ab+zb*(1-ab);B=np.stack([x,y,zz],1)
        sp=(np.where(s.la,.018,.007)*(1-ab)+ab*(.045+.13*S))[:,None];B+=s.gg*sp*np.array([1,1,.5])
        q=(s.q-.5)*np.where(s.la,.40*(1-.45*S),.0)*(1-.5*ab);ph=sL*15+f-w*15*t+3*np.sin(sL*6+f);B+=np.stack([np.cos(ph)*q,np.sin(ph)*q,.25*np.sin(ph*1.7)*q],1)
        P=np.concatenate([A,B]).astype('f4');cb=np.where(s.la[:,None],s.cl,s.cb);C=np.concatenate([ca,cb])
        bor=np.where(s.la,.55+1.1*np.abs(s.q-.5)**1.5*2.8,1.);wb=((1-S)**.75*s.w0+.04)*bor*np.where(s.la,.62,.80)*(1+.55*ab);sm=np.clip(S/np.where(s.la,.30,.13),0,1);sm=sm*sm*(3-2*sm);wb=wb*(ab+(1-ab)*sm);w=np.concatenate([wa,wb])
        a2=np.concatenate([.012+.03*u*(.4+ab),(.02+.14*S)*(.45+ab)]).astype('f4');P+=nz3(P,2.4,1,w[0]*0+TAU/TT*t*2)*a2[:,None]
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
    n=G['ser'].n;P_=G['ser'].forma(0.,1.,0.)[0];rk=np.clip(np.hypot(P_[:,0],P_[:,1])/3.4,0,1.15);G['rk']=rk;G['te']=np.arctan2(P_[:,1],P_[:,0]);G['ex']=np.where(r.random(n)<.34,1.7*r.random(n),0.);G['xi']=25.3-4.7*rk**.85+r.normal(0,.10,n)+G['ex'];G['tr']=r.normal(size=(n,3)).astype('f4');G['tf']=r.random(n)
WK=np.array([(14.5,-3,27.5,-22),(16.5,-2,42.5,-14.0),(18.4,-1.2,57,-7.4),(20.2,-1,72,-2.2),(21.8,-1.0,87,.9),(23.4,-.6,102.5,.9),(25.2,1.4,120,-3.4),(27.2,6.5,138,-16),(29.2,14,154,-34)]);_wk=CubicSpline(WK[:,0],WK[:,1:])
AK=np.array([(10.2,2,21,12.0),(12.2,8.2,33.0,6.4),(13.8,13.6,41.0,5.8),(15.2,14.4,49.5,6.8),(16.8,9.5,61,7.0),(18.6,-1,77,10.5),(20,-12,90,17)]);_ak=CubicSpline(AK[:,0],AK[:,1:])
def base3(d,banco=0.,up=(0,0,1)):
    d=d/np.linalg.norm(d);y=np.cross(up,d);y/=np.linalg.norm(y);z=np.cross(d,y);c,s=np.cos(banco),np.sin(banco);return np.stack([d,y*c+z*s,z*c-y*s])      # linhas: x,y,z
def quadro(t,limpo=False):
    t=t%TT;c=camera(t);M=Malhas();pts=[]
    SOL=np.array([-.62,-.50,.60]);SOL/=np.linalg.norm(SOL);SUP=np.array([.18,.10,.98]);SUP/=np.linalg.norm(SUP)
    bat=np.exp(-((t/BT)%1.)*3.2)
    # ---- planeta-cardume
    if 2.4<t<25:
        V,F=G['esf'];gi=t*.10;cg,sg=np.cos(gi),np.sin(gi);Q=np.stack([V[:,0]*cg-V[:,1]*sg,V[:,0]*sg+V[:,1]*cg,V[:,2]],1)@G['RA'];M.add(Q*RP+PL,F,V,np.zeros((len(V),4),'f4'),np.full(len(V),30.,'f4'),None,Q)
        n1,n2=G['nf'];r=G['fr'];om=np.where(np.arange(n1+n2)<n1,1.55*(11/r)**1.5*.34,.22*(1+.5*np.sin(G['fz']*9)));a=G['fa']+om*t;sup=np.arange(n1+n2)>=n1
        rx=np.where(sup,r*np.sqrt(1-G['fz']**2),r);z=np.where(sup,r*G['fz'],G['fz']+.10*np.sin(a*5+G['ff']));wob=.12*np.sin(t*2.1+G['ff']);rx=rx+wob*.5
        p=np.stack([rx*np.cos(a),rx*np.sin(a),z],1);d=np.stack([-np.sin(a),np.cos(a),.12*np.cos(t*2+G['ff'])],1);d/=np.linalg.norm(d,axis=1)[:,None];p=p@G['RA'];d=d@G['RA'];p+=PL
        x,y,zc=c.pr(p);vis=(zc>.4)&(x>-160)&(x<W+160)&(y>-160)&(y<H+160)&(G['fl']*c.f/np.maximum(zc,.1)>1.6);ix=np.flatnonzero(vis)
        gr=G['fl']*c.f/np.maximum(zc,.1)>70
        for (v0,f0),ix in((G['px'],np.flatnonzero(vis&~gr)),(G['pg'],np.flatnonzero(vis&gr))):
            if not len(ix):continue
            up=G['RA'][2];Y=np.cross(up,d[ix]);Y/=np.linalg.norm(Y,axis=1)[:,None];Z=np.cross(d[ix],Y);L=G['fl'][ix];ro=.22*np.sin(t*2.6+G['ff'][ix]*2)[:,None];Y,Z=Y*np.cos(ro)+Z*np.sin(ro),Z*np.cos(ro)-Y*np.sin(ro)
            cau=np.clip(.25-v0[:,0],0,1)**1.3;lat=.34*cau[None]*np.sin(t*13+G['ff'][ix][:,None]-3.2*(.5-v0[:,0])[None])
            Vv=(p[ix][:,None]+(d[ix][:,None]*v0[None,:,0,None]+Y[:,None]*(v0[None,:,1]+lat)[...,None]+Z[:,None]*v0[None,:,2,None])*L[:,None,None]).reshape(-1,3);nv=len(v0)
            Ff=(f0[None]+np.arange(len(ix))[:,None,None]*nv).reshape(-1,3).astype(np.int32);M.add(Vv,Ff,np.tile(v0,(len(ix),1)),np.zeros((len(Vv),4),'f4'),np.full(len(Vv),20.,'f4'),np.repeat(G['fc'][ix],nv,0))
        ra=G['ar'];aa=G['aa']+t*.34*1.55*(11/ra)**1.5;q=np.stack([ra*np.cos(aa),ra*np.sin(aa),G['az']],1)@G['RA']+PL
        dp=q-PL;s_=dp@SOL;per=np.linalg.norm(dp-s_[:,None]*SOL,axis=1);som=np.where((s_<0)&(per<RP),.05,1.);pts.append((q,G['ac'],G['aw']*som))
    # ---- arraias
    if 10.4<t<19.6:
        for i,(dt,off,S,f) in enumerate(((0,(0,0,0),2.3,0),(-.75,(2.9,-1.6,-2.1),1.75,1.3),(-1.25,(-3.4,-.6,1.9),1.95,2.5))):
            tt=t+dt*.8
            if tt<AK[0,0]:continue
            q=_ak(tt)+off;d=_ak(tt,1);ac=_ak(tt,2);B=base3(d,-.05*ac[0]+.10*np.sin(t*.9+i));f_=TAU*t/(4*BT)+f;P=G['arr'].pose(f_,1.)*S;M.add(P@B+q,G['arr'].F,G['arr'].V,G['arr'].A,G['arr'].T)
    # ---- baleia e filhote
    if 15<t<29.1:
        for (dt,off,L,f,na) in ((0,(0,0,0),26.,0.,0.),(-.35,(-6.2,3.5,5.6),10.5,1.1,.8)):
            q=_wk(t+dt)+off;d=_wk(t+dt,1);B=base3(d,.10*np.sin(t*.5+f)-.06);f_=TAU*t/(8*BT)*(1 if L>20 else 2)+f;P=G['bal'].pose(-f_,1.,.55*np.sin(f_*.5+na)-.05,.05*np.sin(t*.4),.0,.26-.20*e(20.0,22.0,t))*L;M.add(P@B+q,G['bal'].F,G['bal'].R,G['bal'].A,G['bal'].T)
    wb=e(16,18.5,t)*(1-e(25,27,t));wm=e(3.2,5.5,t)*(1-e(8,10,t))
    LU=[SUP,SOL];LC=[np.array([.62,1.15,1.35])*(.7+.8*wb),np.array([2.7,1.55,.80])*(1.+.3*wb)];AMB=[[.30,.62,.80],[.20,.15,.38]]
    R=M.rende(c,LU,LC,AMB,t,wb)
    im=ceu(c,SUP,.55*wb+.40*wm,t,.92+.12*bat)
    if R is None:O=np.zeros((H,W,3),'f4');m=np.zeros((H,W),'f4');Z=np.full((H,W),1e9,'f4')
    else:O,m,Z=R
    st=np.zeros((H,W,3),'f4');estrelas(c,Z,st,1.,8/TT*0+40*t/TT)
    im=(im*(1-m[...,None])+O)+st*(1-.0*m[...,None])
    ac=np.zeros((H,W,3),'f4')
    for P,C,w in pts:
        zz=(np.asarray(P)-c.o)@c.d;ac+=luzes(P,C,np.clip(w*np.clip(26/np.maximum(zz,.5),.1,4)**2*.040,0,.8),c,Z)
    # ---- a galáxia que é água-viva (no começo aqui; no fim, nascendo do rastro)
    gir=TAU*t/TT*2
    if t<11.5 or t>20.2:
        s=G['ser'];fim=t>20;ab=base(t);O0=P3 if fim else np.array([0,0,0.]);sob=.0 if fim else 1.2*e(4,11,t)
        P,C,w,fa=s.forma(t,ab,gir);
        if fim:
            xi=G['xi'];rk=G['rk'];nas=np.clip((t-xi)/.6,0,1);fr=e(0,1,np.clip((t-22.7-1.5*(1-rk)-.35*G['tf']-.75*G['ex'])/3.5,0,1));g2=-(1-fr)*3.2;P=np.stack([P[:,0]*np.cos(g2)-P[:,1]*np.sin(g2),P[:,0]*np.sin(g2)+P[:,1]*np.cos(g2),P[:,2]],1)+P3
            q=_wk(xi-1.45)+np.array([0,0,.2]);id_=np.clip(t-xi,0,6);an=G['te']+xi*2.6+.8*id_;fita=np.stack([np.cos(an),0*an,np.sin(an)],1)*((.30+.95*rk)*(.55+.30*id_))[:,None];q=q+fita+G['tr']*(.03+.03*id_)[:,None]+nz3(q,.8,33)*(.06*id_)[:,None]
            P=(q*(1-fr)[:,None]+P*fr[:,None]).astype('f4');w=w*nas*(.50+.50*fr)
        else:P=P+np.array([0,0,sob],'f4')
        x,y,zz=c.pr(P);k=np.clip(9.0/np.maximum(zz,1.0),.2,2.6)**1.7;I=luzes(P,C,w*k*.112*(1+.10*bat),c,np.where(m>.2,0,Z).astype('f4') if fim else Z)*(1-e(9.5,11.5,t) if not fim else 1);ac+=I
        j=fa;mm=(.5+2.2*np.random.default_rng(2).random(len(j))**3)*(.55+.45*np.sin(t*TAU/TT*np.random.default_rng(6).integers(8,30,len(j))+j))*(w[j]>0)*.55*(1-e(9.5,11.5,t) if not fim else e(26,29,t)*1.);astros(x[j].astype('f4'),y[j].astype('f4'),zz[j].astype('f4'),mm.astype('f4'),np.full(len(j),.95,'f4'),np.clip(C[j]*.6+.5,0,1).astype('f4'),np.where(m>.2,0,Z).astype('f4') if fim else Z,ac)
    if t<13 or t>25.5:
        fim=t>20;v=1. if t<9 else 1-e(9,13,t);v=e(25.5,28.5,t) if fim else v
        for i,(q,S,f,k_) in enumerate(G['lug']):
            q=np.array(q)+(P3 if fim else 0);h=.0 if fim else (1.4+.5*f)*e(3,13,t)
            x,y,zz=c.pr(q[None]);
            if zz[0]<-3 or abs(x[0]-W/2)>W*1.6 or abs(y[0]-H/2)>H*1.2:continue
            s=G['pq'][k_];P,C,w,fa=s.forma(t,base(t),gir*(1 if i%2 else -1)+f*6,f*1.25);T_=np.array([[1,0,0],[0,np.cos(.5*np.sin(i*2.1)),-np.sin(.5*np.sin(i*2.1))],[0,np.sin(.5*np.sin(i*2.1)),np.cos(.5*np.sin(i*2.1))]]);P=(P@T_.T)*S+q+np.array([0,0,h]);zz=(P-c.o)@c.d
            Zg=np.where(m>.2,0,Z).astype('f4') if fim else Z;ac+=luzes(P,C,w*np.clip(9*S/np.maximum(zz,.8),.05,3)**1.7*1.15*v,c,Zg)
    im=im+ac;return fecha(im)
def checa():
    n=np.array(G['RA'][2])
    for t in np.arange(11,18,.5):q=_ak(t)-PL;c=camera(t);print(t,'arraia-anel',round(q@n,1),'raio',round(np.linalg.norm(q),1),'cam-anel',round((c.o-PL)@n,1),round(np.linalg.norm(c.o-PL),1),'cam-arraia',round(np.linalg.norm(c.o-_ak(t)),1))
if __name__=='__main__':
    ini();a=sys.argv;checa() if a[1]=='fotos' else 0
    if a[1]=='filme':       # filme pasta passo resto divisor
        re,di=int(a[3]),int(a[4]);os.makedirs(a[2],exist_ok=True);N_=int(TT*FPS)
        for k in (0,2,4,1,3):
            for i in list(range(k,N_,5))[re::di]:
                n=f'{a[2]}/{i:04d}.jpg'
                if not os.path.exists(n):b=quadro(i/FPS);cv2.imwrite(n+'.tmp.jpg',b,[1,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);os.rename(n+'.tmp.jpg',n)
    if a[1]=='fotos':
        L=[]
        for t in map(float,a[3:]):
            t0=time.time();q=quadro(t);cv2.imwrite(f'm/{t:05.2f}.png',q);L.append(cv2.resize(q,(360,640),interpolation=3));cv2.putText(L[-1],f'{t:.1f} {time.time()-t0:.0f}s',(6,22),0,.6,(255,255,255),1)
        while len(L)%6:L.append(L[0]*0)
        cv2.imwrite(a[2],np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)]))
