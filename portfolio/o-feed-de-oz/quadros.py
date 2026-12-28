# 3 quadros parados.  quadros.py PASTA [1 2 3]
from mundo import *
import feed,sys,os,time
O=sys.argv[1];QS=sys.argv[2:] or ['1','2','3'];os.makedirs(O,exist_ok=True)
def ceu(cam,c0,c1,hz,alt=.5):
    y=(np.arange(H)[:,None]-hz)/H;g=np.exp(-np.abs(y)/alt*3)[...,None];return (np.array(c0)*(1-g)+np.array(c1)*g).repeat(W,1).astype(np.float32)
def q1():
    cam=Cam((.75,-9.6,3.0),(.12,0,2.36),1.02);I=np.zeros((H,W,3),np.float32);y,x=np.mgrid[0:H,0:W].astype(np.float32);I+=(np.exp(-((x-560)/620)**2-((y-900)/820)**2)*.030)[...,None]*np.array([1.5,1.,.85],np.float32)
    T,A=feed.aparelho(feed.tela(3*1260-354));w,h=2.36,2.36*2028/980;z0=2.25;Q=[(-w/2,0,z0+h/2),(w/2,0,z0+h/2),(w/2,0,z0-h/2),(-w/2,0,z0-h/2)];I=feed.poe_plano(I,cam,Q,T,A)
    r=np.random.default_rng(3);N=Nuvem(2);C0=np.array([.06,-.72,1.80]);e=.70
    n=9500;a=r.random(n)*TAU;d=np.sqrt(r.random(n))*1.62*(1+.10*np.sin(a*5)+.06*np.sin(a*11));P=np.stack([d*np.cos(a),d*np.sin(a)*.50,0*a],-1)                 # chao: campo cinza
    f=np.clip((1.55-d)/.6,0,1);P[:,2]=.03*np.sin(P[:,0]*9+P[:,1]*4)+.05*r.random(n)*f-(1-f)**2*.55*r.random(n);k=r.random(n)<.10+.9*f;sulco=.80+.35*np.sin(P[:,1]*26+1.2*np.sin(P[:,0]*3));lu=.62+.9*np.exp(-((P[:,0]+.2)**2+(P[:,1]+.75)**2)/.5)
    N.poe((P+C0)[k],((lu*sulco*(.6+.6*r.random(n)))[:,None]*CZ(.72))[k]*1.25,.042,None,r.integers(0,24,n)[k],1,.55)
    M=Nuvem(5);casa(M,(gira(0,0,.42),np.array([0,.02,0]),1),luzj=1.9,passo=.044,t=.052);P,C,TT,K,R,A_,B=M.tudo()
    P=P*e;s=np.clip((P[:,0]*.75+P[:,2]*1.0+.18*np.sin(P[:,1]*9)-1.22)/.75,0,1)*(r.random(len(P))**.55);an=s*2.2;q=P.copy();q[:,0]=P[:,0]*np.cos(an)-P[:,1]*np.sin(an)+s*1.0;q[:,1]=P[:,0]*np.sin(an)+P[:,1]*np.cos(an)-s*.7;q[:,2]=P[:,2]+s*1.5+s*s*1.1*r.random(len(P))      # telhado ainda chegando
    solto=s>.06;R=np.where(solto,r.integers(0,24,len(P)),R);C=np.where(solto[:,None],C*1.0,C*1.5);N.poe(q+C0,C,TT*e*(1+.5*s),K,R,1,np.where(solto,.5,.95))
    n=300;u=r.random(n)**1.15;a=2.9+u*4.1;p0=np.array([-.93,-.05,.93])                                             # rastro de coracoes: do botao, por fora da casa, ate o telhado que se monta
    P=np.stack([-.93*(1-u)+(1.22*np.cos(a))*np.sin(np.pi*np.clip(u*.80+.02,0,1))**.7+.42*u,-.08-.9*np.clip(u*4,0,1)-.55*np.sin(np.pi*u)-.1*np.sin(a),1.05+(.10+2.85*u**1.3)],-1)+r.normal(0,1,(n,3))*(.02+.085*u)[:,None]
    N.poe(P,np.array([.14,.08,1.05])*(.7+.7*r.random(n))[:,None],.055+.13*r.random(n)**2.,COR,r.integers(-3,4,n),1,.6)
    desenha(I,cam,N);return acaba(I,brilho=.55)
def cartao(k,c,esc,G,nx=64):
    p=cv2.resize(feed.post(k),(nx,int(nx*1.38)),interpolation=cv2.INTER_AREA);h,w=p.shape[:2];y,x=np.mgrid[0:h,0:w];u=(x/w-.5);v=(.5-y/h)*1.38;b=.05*(4*u*u)+.03*np.sin(v*4+k);P=np.stack([u.ravel(),b.ravel(),v.ravel()],-1)*esc;return P@G.T,p.reshape(-1,3)**.8
def funil(h):return .26+.10*h+.0165*h**2.05
def eixo(h):return np.stack([.55*np.sin(h*.52+.4)*np.clip(h/4,0,1.3),.3*np.cos(h*.4),h],-1)
def q2():
    cam=Cam((-.3,-10.6,1.15),(.15,0,4.55),.62,rol=-.05);hz=cam.ve(np.array([[0,400,0.]]))[1][0];I=ceu(cam,(.085,.066,.056),(.52,.43,.38),hz,.80);r=np.random.default_rng(4);N=Nuvem(6)
    n=60000;d=1.2*(30/1.2)**r.random(n);x=r.uniform(-.55,.55,n)*d*1.15;P=np.stack([x,cam.p[1]+d,rel(x,d)-.02],-1);fil=.35+.65*(np.sin(x*5.2+.8*np.sin(P[:,1]*.4))>-.1);T=.030+.0085*d;alt=r.random(n)*.16*np.clip(d/4,.3,1.4);P[:,2]+=alt
    b=np.exp(-((P[:,0]-.1)**2+P[:,1]**2)/9);N.poe(P,((.20+.34*alt/.16*fil+.75*b)*(.6+.7*r.random(n)))[:,None]*CZ(.62),T,None,r.integers(0,24,n),1,.85)
    m=330;pf=260;h0=r.random(m)**.75*9.8-.9;u=np.linspace(0,1,pf)[None];comp=r.uniform(.5,1.7,m)[:,None];h=h0[:,None]+comp*u;a=r.random(m)[:,None]*TAU+2.6*comp*u*(1.5/(.55+.16*np.clip(h,0,9)));gr=r.random(m);rr=(1+.20*(gr[:,None]-.5)*2+.05*np.sin(u*7+gr[:,None]*9))
    fx=.5+.5*np.sin(a*1.0-h*1.55);h=h+r.normal(0,.035,h.shape);ra=funil(np.clip(h,0,20))*rr*(1+.07*(fx-.5))+r.normal(0,.018,h.shape);k=((h>0)&(h<10)).ravel();P=(eixo(h)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1)).reshape(-1,3)      # fios que sobem em espiral
    l=np.clip(-.86*np.cos(a)-.42*np.sin(a),0,1);bo=np.clip(np.cos(a),0,1)**6*.30;c=((.15+2.3*l**1.4+bo*2.2)*(.30+1.1*gr[:,None]**2.2)*(.35+.65*fx)*np.sin(np.pi*np.clip(u*.96+.02,0,1))**.5).ravel()*(.7+.6*r.random(m*pf));N.poe(P[k],(c[:,None]*CZ(1.05))[k],(.040+.0062*h.ravel())[k],None,((a.ravel()/TAU*24).astype(int)+r.integers(0,4,m*pf))[k],1,.50)
    n=9000;h=9*r.random(n);a=r.random(n)*TAU;ra=funil(h)*(1.2+1.3*r.random(n)**2.2)+.1;N.poe(eixo(h)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1),((.20+.75*np.clip(-np.cos(a),0,1))*(.4+.8*r.random(n)))[:,None]*CZ(.9),.05+.07*r.random(n)**3,None,r.integers(0,24,n),1,.2)
    n=34000;X=r.uniform(-15,15,n);Y=r.uniform(-3,16,n);d=np.hypot(X-.4,Y);z=9.3+.9*np.sin(X*.7+Y*.3)+.5*np.sin(d*1.9-np.arctan2(Y,X)*2)-2.2*np.exp(-(d/3.2)**2)+r.normal(0,.12,n);N.poe(np.stack([X,Y,z],-1),((.16+.42*np.clip(np.sin(d*1.9-np.arctan2(Y,X)*2),0,1))*(.6+.7*r.random(n)))[:,None]*CZ(.8),.15,None,r.integers(0,24,n),1,.7)      # teto de nuvem girando
    n=16000;a=r.random(n)*TAU;d=.3+2.6*r.random(n)**1.5;N.poe(np.stack([d*np.cos(a),d*np.sin(a),(.10+1.0*np.exp(-((d-.9)/.6)**2))*r.random(n)**1.6],-1),((.35+.5*np.clip(-np.cos(a),0,1))*(.4+.8*r.random(n)))[:,None]*CZ(.8),.05,None,r.integers(0,24,n),.9,.5)      # poeira na base
    n=900;h=.4+8.4*r.random(n);a=h*2.35/2+r.normal(0,.35,n)+1.2;ra=funil(h)*(1.12+.25*r.random(n));N.poe(eixo(h)+np.stack([ra*np.cos(a),ra*np.sin(a),0*a],-1),np.array([.14,.09,1.0])*(.6+.9*r.random(n))[:,None],.06+.12*r.random(n)**2.5,COR,r.integers(-4,5,n),1,.6)
    for j,(h,a,m,e) in enumerate([(1.5,-2.35,2.3,1.0),(2.1,-.55,2.5,.95),(3.35,-2.75,2.1,1.15),(3.0,-.15,2.3,1.05),(5.35,-2.45,1.6,1.3),(6.5,-.75,1.35,1.3),(7.5,-2.2,1.12,1.25),(1.0,.4,3.2,.9),(4.9,.3,1.75,1.1)]):
        ra=funil(h)*m+.45;c=eixo(h)+np.array([ra*math.cos(a),ra*math.sin(a),0]);G=gira(.38*math.sin(j*2.1+.4),.42*math.sin(j*1.7+1),.55*math.sin(j*3.+.8));P,q=cartao(j*3+1,c,e,G,58);v=np.clip(P@np.array([math.cos(a),0,.35])/e+.12+.3*r.random(len(P)),0,1)**3*1.3*(r.random(len(P))<.75);P=P+np.array([.5*math.cos(a),.35,.55])*v[:,None]*r.random(len(P))[:,None]*1.6;N.poe(P+c,q*2.7*(.85+.3*r.random(len(P)))[:,None],e*.0165,PTO,None,1,.9)
    casa(N,(.80*gira(.30,-.42,.55),eixo(4.35)+np.array([.35,-funil(4.35)-.85,-.35]),.80),passo=.050,t=.058,luzj=3.4,bri=1.7)
    Z=desenha(I,cam,N,nev=((.34,.28,.245),16,60));return acaba(I,brilho=.5,vin=.34)
def est(y):return 1.25*np.sin(y*.21+.55)*np.exp(-((y-6)/26)**2)-.62
def q3():
    cam=Cam((-.05,-7.6,1.62),(-.05,8,2.75),.66);hz=cam.ve(np.array([[0,900,0.]]))[1][0];I=ceu(cam,(.20,.060,.030),(.46,.30,.10),hz,.55);r=np.random.default_rng(5);N=Nuvem(9);y0=cam.p[1]
    n=2600;d=60;X=r.uniform(-32,32,n);Zz=r.uniform(2,62,n);N.poe(np.stack([X,np.full(n,y0+d),Zz],-1),(r.random(n)**5*1.5+.10)[:,None]*np.array([1.,.92,.80]),.16+.34*r.random(n)**5,COR,r.integers(-2,3,n),1,0)      # estrelas
    # cidade
    cy=36.;tor=[(-.2,1.5,12.8,0),(-2.6,1.15,9.6,1),(2.3,1.2,10.4,1),(-4.7,1.0,7.0,0),(4.6,1.05,7.7,0),(-6.6,.85,5.0,1),(6.5,.9,5.4,1),(1.1,.8,8.2,1),(-1.5,.8,7.6,0),(-8.4,.8,3.5,0),(8.3,.8,3.8,0),(3.6,.7,5.8,0),(-3.7,.7,5.2,1)]
    y,x=np.mgrid[0:H,0:W].astype(np.float32);gx,gy,_=cam.ve(np.array([[0,cy,5.2]]));g=np.exp(-((x-gx[0])/360)**2-((y-gy[0])/330)**2);I+=g[...,None]*np.array([.26,.60,.14],np.float32)*.8
    for j,(x0,R_,h,t) in enumerate(tor):
        dy=(j%3)*1.1;na=int(TAU*R_/.115);nz=int(h/.115);a,z=[q.ravel() for q in np.meshgrid((np.arange(na)+.5)/na*TAU,(np.arange(nz)+.5)/nz*h,indexing='ij')];n=len(a);a=a+r.normal(0,.012,n);z=z+r.normal(0,.02,n);co=.86+.14*np.exp(-z/(.2*h));P=np.stack([x0+R_*co*np.cos(a),cy+dy+R_*co*np.sin(a),z],-1);k=np.sin(a)<.25;l=.25+.75*np.clip(-.7*np.cos(a)-.45*np.sin(a),0,1);nerv=.72+.28*np.cos(a*10);jan=(np.sin(a*9)>.55)&(np.sin(z*5.2)>.35)&(z>.6)&(z<h*.93);an=np.abs((z/h*4)%1-.5)>.465
        c=(l*nerv*(.75+.5*r.random(n)))[:,None]*np.array([.52,1.15,.20])*1.95;c=np.where(an[:,None],np.array([.62,1.25,.42])*l[:,None]*1.2,c);c=np.where(jan[:,None],np.array([.75,1.9,1.45]),c);N.poe(P[k],c[k],.125,None,None,1,.95)
        n=int(R_*R_*1150);u=r.random(n);a=r.random(n)*TAU
        if t:rr=R_*1.12*np.sin(np.pi*np.clip(u*.88+.12,0,1))**.7*(1-.25*u);z=h+u*R_*2.3
        else:rr=R_*1.25*(1-u);z=h+u*R_*3.4
        P=np.stack([x0+rr*np.cos(a),cy+dy+rr*np.sin(a),z],-1);k=np.sin(a)<.3;l=.3+.8*np.clip(-.7*np.cos(a)-.4*np.sin(a)+.2,0,1);N.poe(P[k],((l*(.8+.5*r.random(n)))[:,None]*np.array([.62,1.40,.30])*1.25)[k],.125,None,None,1,.95);N.poe([[x0,cy+dy-.1,h+R_*(2.45 if t else 3.5)]],[[1.6,2.2,1.6]],.34,COR,0,1,0)
    n=9000;a=r.uniform(-11,11,n);N.poe(np.stack([a,np.full(n,cy-2.2),1.7*r.random(n)],-1),((.5+.5*(np.sin(a*3)>0))*(.6+.5*r.random(n)))[:,None]*np.array([.30,.70,.12]),.13,None,None,1,.95)
    # colinas ao fundo
    for dd,hh,c in((30,1.5,(.30,.30,.06)),(24,.9,(.22,.34,.06))):
        n=26000;X=r.uniform(-20,20,n);z=(hh*(.55+.45*np.sin(X*.33+dd))+.25*np.sin(X*.9+dd))*np.clip(np.abs(X-est(dd))/6,.05,1);u=r.random(n);N.poe(np.stack([X,np.full(n,y0+dd+7.)-u*2,z*(1-u*.9)],-1),((.35+.75*(1-u)**2)*(.6+.7*r.random(n)))[:,None]*np.array(c),.115,None,None,1,.95)
    # chao, estrada, papoulas
    n=110000;d=1.1*(38/1.1)**r.random(n);X=r.uniform(-.56,.56,n)*d*1.12;Y=y0+d;P=np.stack([X,Y,rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1)-.03+.10*r.random(n)],-1);k=np.abs(X-est(Y))>.70;N.poe(P[k],((.30+.7*r.random(n))[:,None]*np.array([.07,.30,.09])*(1.0+.5*np.exp(-d/9))[:,None])[k],(.022+.0095*d)[k],None,r.integers(0,24,n)[k],1,.9)
    n=150000;d=1.1*(39/1.1)**r.random(n);v=r.uniform(-1,1,n);Y=y0+d;X=est(Y)+v*.68;fi=np.floor(Y/.26);tj=((v+1)*2.6+.5*(fi%2));ar=(np.abs(Y/.26-fi-.5)>.40)|(np.abs(tj%1-.5)>.43);co=.70+.42*np.abs(np.sin(fi*12.9+np.floor(tj)*78.2));c=np.where(ar[:,None],np.array([.02,.16,.30]),np.array([.06,.70,1.12])*co[:,None])*(.75+.4*r.random(n))[:,None]*(.72+.5*np.exp(-((v+.3)/.7)**2))[:,None];N.poe(np.stack([X,Y,0*X+.01],-1),c*1.75,.0165+.0062*d,None,None,1,.16)
    n=3900;d=1.9*(34/1.9)**(r.random(n)**.85);X=r.uniform(-.56,.56,n)*d*1.12;Y=y0+d;k=np.abs(X-est(Y))>.86;k&=(np.hypot(X+2.3,Y-1.3)>1.75);X,Y,d=X[k],Y[k],d[k];n=len(X);hh=(.24+.22*r.random(n));z=rel(X,Y)*np.clip(np.abs(X-est(Y))-.75,0,1);lu=.70+.6*r.random(n)
    for u in(.2,.5,.8):N.poe(np.stack([X,Y,z+hh*u],-1),np.array([.08,.42,.13])*(.5+.6*u),.034+.004*d,PTO,0,1,.5)
    N.poe(np.stack([X,Y-.01,z+hh],-1),lu[:,None]*np.array([.12,.10,1.25])*(.62+.38*np.clip(d/7,0,1))[:,None],.17+.05*r.random(n)+.004*d,COR,r.integers(-2,3,n),1,.95);N.poe(np.stack([X,Y-.03,z+hh+.02],-1),np.array([.10,.55,1.2]),.042,PTO,0,1,0)
    casa(N,(.86*gira(.05,.10,.62),np.array([-2.3,1.3,.02]),.86),passo=.048,t=.056,cor=1.,luzj=1.7,bri=1.55)
    n=700;d=r.uniform(2.4,16,n);X=r.uniform(-.5,.5,n)*d;N.poe(np.stack([X,y0+d,.6+r.random(n)*.34*d],-1),np.where((r.random(n)<.5)[:,None],np.array([.14,.12,1.1]),np.array([.45,.95,1.2]))*(.4+.8*r.random(n))[:,None],.022+.035*r.random(n)**3,COR,r.integers(0,24,n),.9,0)
    desenha(I,cam,N,nev=((.42,.42,.10),16,66));return acaba(I,brilho=.42,vin=.26,sat=1.10)
for q in QS:t=time.time();cv2.imwrite(f'{O}/{q}.png',dict(zip('123',(q1,q2,q3)))[q]());print(q,round(time.time()-t,1),flush=True)
