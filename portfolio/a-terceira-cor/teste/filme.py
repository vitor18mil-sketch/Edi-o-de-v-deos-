# A terceira cor, teste de 10 s. 30 q/s, batida = 18 quadros (100 bpm)
import cv2,numpy as np,sys,functools
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/699197924864/scratchpad/';W,H=1080,1920;FIM=306
r=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def ss(x,a,b):t=r(x,a,b);return t*t*(3-2*t)
def io(x,a,b,p=3):t=float(r(x,a,b));return t**p*2**(p-1) if t<.5 else 1-(2-2*t)**p/2
sai=lambda x,a,b,p=3:1-(1-float(r(x,a,b)))**p
ent=lambda x,a,b,p=3:float(r(x,a,b))**p
c_=lambda h:np.array([int(h[k:k+2],16) for k in(5,3,1)],'f4')/255
def rampa(v,cs):
    ps=np.array([p for p,_ in cs],'f4');t=np.linspace(ps[0],ps[-1],1024);L=np.stack([np.interp(t,ps,np.stack([c_(h) for _,h in cs])[:,k]) for k in range(3)],-1).astype('f4')
    i=np.clip((v-ps[0])/(ps[-1]-ps[0])*1023,0,1023).astype('i4');return L[i]
mix=lambda a,b,m:a+(b-a)*(m[...,None] if np.ndim(m)==2 else m)
B_=lambda q,s:cv2.GaussianBlur(q.astype('f4'),(0,0),s)
yy,xx=np.mgrid[0:H,0:W].astype('f4');G=np.array([.11,.59,.3],'f4')
RM=lambda im,x,y,b=cv2.BORDER_CONSTANT,v=0:cv2.remap(im,x.astype('f4'),y.astype('f4'),cv2.INTER_LINEAR,borderMode=b,borderValue=v)
CAR=c_('#f0263c')
# ------------------------------------------------ letra
F1=D+'bm/fo/instrument-serif-400-normal.ttf';F2=D+'bm/fo/instrument-serif-400-italic.ttf';F3=D+'bm/fo/inter-tight-500-normal.ttf'
fonte=functools.lru_cache(64)(lambda p,s:ImageFont.truetype(p,s))
def frase(ps,tam):                     # [(texto, fonte, cor?)] -> letras com posicao
    o=[];x=0
    for t,f,k in ps:
        F=fonte(f,tam*2)
        for i,ch in enumerate(t):o.append((ch,f,x+F.getlength(t[:i+1])/2-F.getlength(ch)/2,k))
        x+=F.getlength(t)/2
    return [(a,b,c-x/2,k) for a,b,c,k in o],x
def desenha(let,tam,cx,base,t0,t1,f,passo=1.3,modo='sobe',dur=13):
    """mascara (alfa, quanto e cor) no tamanho da tela; cada letra sai de tras da linha de base"""
    A=np.zeros((H,W),'f4');K=np.zeros((H,W),'f4');S=2;alt=int(tam*1.35);n=len(let)
    y0=int(base-tam*1.0);C=Image.new('L',(W*S,alt*S),0);C2=C.copy()
    for i,(ch,ft,x,k) in enumerate(let):
        e=sai(f,t0+i*passo,t0+i*passo+dur,4);s=ent(f,t1+i*passo*.7,t1+i*passo*.7+9,3)
        dy=(1-e)*tam*1.05+(-s if modo=='sobe' else s)*tam*1.12
        if e<=0 or s>=1:continue
        for q in((C,C2) if k else (C,)):
            ImageDraw.Draw(q).text(((cx+x)*S,(base-y0+dy)*S),ch,font=fonte(ft,tam*S),fill=255,anchor='ls')
            if ch=='?':a_,b_,c2=(cx+x+qx)*S,(base-y0+dy+qy)*S,(QR+4)*S;ImageDraw.Draw(q).ellipse((a_-c2,b_-c2,a_+c2,b_+c2),fill=0)
    lim=np.ones(alt*S,'f4');b=int((base-y0+tam*.27)*S);
    if modo=='agua' or f<t0+n*passo+dur:b=int((base-y0+(3 if modo=='agua' else tam*.27))*S)
    y=np.arange(alt*S);lim=r(b-y,-1,1)*r(y,0,10)
    for q,o in((C,A),(C2,K)):
        a=np.asarray(q,'f4')/255*lim[:,None];a=cv2.resize(a,(W,alt),interpolation=cv2.INTER_AREA);yb=min(H,y0+alt);o[y0:yb]=a[:yb-y0]
    return A,K
def fichas(im,y,cs,tx,f,t0,cheia,sem_circulo=0,t1=1e9,sobe=0):
    """fileira de cores: duas cheias e uma vazia; a vazia enche no quadro `cheia`"""
    S=3;h=70;R=23;F=fonte(F3,33*S);wid=[R*2+16+F.getlength(n)/S for _,n in cs];e3=sai(f,cheia+2,cheia+16,4);w3=R*2+(wid[2]-R*2)*e3;ws=[wid[0],wid[1],w3];tot=sum(ws)+76;x=(W-tot)/2
    lay=Image.new('RGBA',(W*S,h*S),tuple(int(v*255) for v in c_(tx)[::-1])+(0,));d=ImageDraw.Draw(lay);tc=tuple(int(v*255) for v in c_(tx)[::-1]);pos=None
    for i,((c,n),w) in enumerate(zip(cs,ws)):
        e=sai(f,t0+i*3,t0+i*3+12,4);cx=x+R;cy=h/2+(1-e)*18;ra=R*(.6+.4*e);al=int(255*e*(1-ent(f,t1,t1+8,2)));bx=lambda q:tuple(v*S for v in(cx-q,cy-q,cx+q,cy+q))
        if i<2:
            d.ellipse(bx(ra),fill=tuple(int(v*255) for v in c_(c)[::-1])+(al,),outline=tc+(al,),width=5);d.text(((cx+R+16)*S,(cy+1)*S),n,font=F,fill=tc+(al,),anchor='lm')
        else:
            pos=(cx,y+cy);ap=1-float(sem_circulo)
            if e3<1 and ap>0:
                for j in range(14):d.arc(bx(ra),j*360/14+f*1.1,j*360/14+13+f*1.1,fill=tc+(int(al*ap*(1-e3)),),width=5)
            if e3>0:
                p=sai(f,cheia,cheia+11,3)*(1+.22*np.sin(np.pi*r(f,cheia,cheia+13)));d.ellipse(bx(R*p),fill=tuple(int(v*255) for v in c_(c)[::-1])+(al,),outline=tc+(al,),width=5)
                d.text(((cx+R+16)*S,(cy+1)*S),n,font=F,fill=tc+(int(al*ss(f,cheia+5,cheia+16)),),anchor='lm')
        x+=w+38
    a=np.asarray(lay.resize((W,h),Image.LANCZOS),'f4')/255;y=int(y);s=im[y:y+h];s[...]=s*(1-a[...,3:])+a[...,2::-1]*a[...,3:];return pos
# ------------------------------------------------ cena 1: portal de dia, com a cor da propria foto
le=lambda n:cv2.imread('ab_'+n+'.png',-1).astype('f4')/255
BG,SEA,VA,NO,GA,CA=[B_(le(n),.7) if n not in('g',) else le(n) for n in('bg','sea','va','no','g','cal')]
VA=np.dstack([VA,GA]);NO=np.dstack([NO,CA]);g_=np.random.default_rng(4)
PX_,HZ=556.,1278.
def campo(ex,ey,sd,larg=3400):                                   # nevoa: ruido largo que desliza
    q=np.random.default_rng(sd);n=np.zeros((480,larg//4),'f4')
    for k in range(4):n+=cv2.resize(q.standard_normal((max(3,int(1920/ey*2**k)),max(3,int(larg/ex*2**k)))).astype('f4'),(larg//4,480),interpolation=cv2.INTER_CUBIC)*.55**k
    return n
NA,NB_=campo(85,17,5),campo(210,30,6)
NEV=c_('#a7b2bb')*.35+np.array([.735,.70,.655],'f4')*.65
def cam1(f):
    c=.05*io(f,0,104,2)+.95*ent(f,104,134,2.4) if f<134 else 1.;return c,92+90*io(f,104,140,2)
LET1=frase([('Falta ',F1,0),('uma cor.',F2,0)],164)[0];LET2=frase([('Agora ',F1,0),('sim.',F2,1)],164)[0];BT=432
def _pt():
    F=fonte(F2,164*4);a=Image.new('L',(600,900),0);ImageDraw.Draw(a).text((200,700),'.',font=F,fill=255,anchor='ls');y,x=np.nonzero(np.asarray(a)>127);return (x.mean()-200)/4,(y.mean()-700)/4,np.sqrt(len(x)/np.pi)/4
pqx,pqy,PR=_pt();P1=(540+LET1[-1][2]+pqx,BT+pqy);P2=(540+LET2[-1][2]+pqx,BT+pqy);TINTA='#10242d'
VM=c_('#e02a22')
def cena1(f,quad=None):
    c,p=cam1(f);bob=3.2*np.sin(f/30*2*np.pi*.42)+1.6*np.sin(f/30*2*np.pi*.71+1);p=p+bob*.5;xw=xx;yw=yy-p;t=f/30.
    def cam(prof):s=1/(1-min(c/prof,.985));return PX_+(xw-PX_)/s,HZ+(yw-HZ)/s,s
    al_=ss(f,74,106)
    # ceu e morro
    X,Y,_=cam(9.);dr=-f*.16*(1-ss(Y,560,790));o=RM(BG,X*2+dr*2,(Y+99*(1-ss(Y,-99,560)))*2,cv2.BORDER_REFLECT)
    if al_>0:                                                    # o ceu perto da serra esquenta de leve junto
        l=(o@G)[...,None];q=(al_*.30*ss(Y,250,760)*(1-ss(Y,800,900)))[...,None];o=np.clip(l+(o-l)*(1+q),0,1)*(1+q*np.array([-.05,.0,.07],'f4'))
    # nevoa do mar, atras do portal, em duas camadas que deslizam
    X,Y,_=cam(3.2);n=RM(NA,(X+700+f*.75)/4,Y/4,cv2.BORDER_REFLECT);n2=RM(NB_,(X+900+f*.4)/4,Y/4,cv2.BORDER_REFLECT)
    nv=ss(Y*2+n*20+n2*52,1870,2310)*.985;nc=(NEV+np.array([.03,.035,.05],'f4')*ss(Y,1075,1280)[...,None])*(1+(.010*n+.034*n2)[...,None]);o=mix(o,nc,nv)
    # mar: a propria foto, com a onda se mexendo
    X,Y,s=cam(2.4);d=np.clip(Y-HZ,0,None);am=1.0+d*.030
    w1=np.sin(X/(34+d*.55)-t*3.1+d*.020)+.6*np.sin(X/(71+d*.9)+t*2.0-d*.031+1.3);w2=np.sin(d/(9+d*.10)-t*4.2+X/(160+d))
    dx=am*(.75*w1+.35*w2)+t*(1.2+d*.012);dy=am*(.50*w1+.75*w2)*np.clip(d/12,0,1)+bob*(.25+d/520)*np.clip(d/40,0,1)
    m=RM(SEA,(X+dx)*2,(Y+dy)*2-2500,cv2.BORDER_REFLECT);lu=m@G
    if f>=72:
        # o vermelho entra na agua no ponto da queda e corre pela crista ate os pilares
        T=f-72;q=np.hypot(X-556,(d-9)*9.5);an=np.sin((q-T*15)/11)*np.exp(-((q-T*11)/(26+T*6))**2)*np.exp(-T/16)*(d>0);m=m*(1+.55*an[...,None])
        k=ss(np.exp(-(q/(40+T*17))**1.7)+.16*n+.5*(lu-.4),.30,.75)*ss(np.exp(-(q/(40+T*17))**1.7),.03,.30)*np.exp(-(T/17)**2)*np.clip(d/5,0,1)
        m=mix(m,VM*(.42+1.0*np.clip(lu,0,1))[...,None],np.clip(k,0,.85))
        Xg=PX_+(X-PX_)*s*(1-min(c,.9));ci=np.clip((Xg*2+n*14+(lu-.35)*110),0,2159).astype('i4');k=np.exp(-d/95)*COL[ci]*ss(f,76,92)*.40*ss(lu+.1*n,.10,.75)*(1-.7*ss(lu,.62,1.));m=mix(m,VM*(.35+.75*lu)[...,None],np.clip(k,0,.38))
    o=mix(o,m,ss(Y+.6*n,HZ-4,HZ+3))
    br=np.exp(-((Y-1283)/17)**2)*.40*np.clip(1+.35*n,0,1.6);o=mix(o,nc,br)
    if quad is not None:o=quad(o,.25*n+.9*n2)
    # letra no ceu
    sl=1/(1-min(c,1.3)/1.7)
    if f<126:
        A1,_=desenha(LET1[:-1],164,540,BT,3,78,f,1.0);A2,K2=desenha(LET2[:-1],164,540,BT,89,999,f,1.2);A_=np.maximum(A1,A2);X=540+(xw-540)/sl;Y=HZ+(yw+bob*.5-HZ)/sl
        u=np.zeros((H,W,3),'f4');u2=u+1;args=(214,[('#cfd6d8','Névoa'),('#2f5a6b','Petróleo'),('#d4301f','Vermelhão')],TINTA,f,6,96);fichas(u,*args);fichas(u2,*args);u=np.dstack([u,1-(u2-u)[...,0]])
        A_=RM(A_,X,Y);K2=RM(K2,X,Y);u=RM(u,X,Y);o=mix(o,mix(np.broadcast_to(c_(TINTA),o.shape),np.broadcast_to(c_('#c9281a'),o.shape),r(K2,0,1)),A_);o=o*(1-u[...,3:])+u[...,:3]
    # portal
    if c<.9:
        X,Y,s=cam(1.);v=RM(VA,X*2,Y*2-1200);a=v[...,3]
        if f>=74:
            b=RM(NO,X*2,Y*2-1200);sg=np.random.default_rng(1);fr=1300-(1300-560)*io(f,73,107,1.7);R_=Y+n*7+9*np.sin(X/21)+abs(X-556)*.10-38
            k=ss(R_-fr,-6,72);fio=np.exp(-((R_-fr-30)/26)**2)*b[...,3];cor=mix(v[...,:3],b[...,:3],k)*(1+.38*fio[...,None]*np.array([.15,.3,1.],'f4'))
        else:cor=v[...,:3]
        pe=ss(Y*2+n*18,2330,2570)*.20;cor=mix(cor,nc,pe*(1-ss(c,.3,.7)));o=mix(o,cor,a*(1-ss(Y+n*.5,1278.5,1281.5)*.9))
    return o
COL=cv2.GaussianBlur((CA*GA)[1180:1260].mean(0)[None],(0,0),36)[0]
# a cor como personagem: ponto da frase -> mar; ponto de "sim." -> guia a camera -> ponto do "?"
def ponto(f):
    """x, y, raio, cor(0 tinta, 1 vermelho)"""
    def txt(P):
        c,p=cam1(f);sl=1/(1-min(c,1.3)/1.7);return 540+(P[0]-540)*sl,HZ+(P[1]-HZ)*sl+p,sl
    if f<72.01:
        x,y,s=txt(P1);R=PR*s*sai(f,17,25,3)*(1+.55*np.sin(np.pi*r(f,44,54))+.25*ss(f,50,60));pre=-26*np.sin(np.pi*r(f,54,63));u=r(f,57,72)
        return x+(556-x)*u**1.25,y+pre+(1286+cam1(f)[1]-y)*u**2.3,R*(1+.8*u),ss(f,44,50)
    if f<97:return None
    x,y,s=txt(P2) if f<112 else txt_(112);R=PR*sai(f,97,105,3)*(1+.5*np.sin(np.pi*r(f,97,107)));u=r(f,106,162)
    if u>0:
        k=[(x,y),(860,560),(300,1010),(560,1120),(QX_,QY_)];tt=[0,.16,.42,.66,1.];e=float(io(u,0,1,1.35));q=[np.interp(np.clip(e+z,0,1),tt,[a[j] for a in k]) for j in(0,1) for z in np.linspace(-.13,.13,9)*min(1,4*e,4*(1-e))];x=np.mean(q[:9]);y=np.mean(q[9:]);R=PR+(QR+2-PR)*u+11*np.sin(np.pi*r(f,108,152))
    return x,y,R,1.
def txt_(f):
    c,p=cam1(f);sl=1/(1-min(c,1.3)/1.7);return 540+(P2[0]-540)*sl,HZ+(P2[1]-HZ)*sl+p,sl
def poe_ponto(o,f,ob=.5):
    mv=54<=f<72 or 106<=f<162;ob=.2 if f<72 else .35;n_=12 if mv else 1;ac=np.zeros((H,W),'f4');co=None
    for k in range(n_):
        q=ponto(min(f+k/n_*ob,162) if f>=72.5 else min(f+k/n_*ob,72))
        if q is None:continue
        ac+=r(q[2]-np.hypot(xx-q[0],yy-q[1]),-.8,.8);co=q[3]
    if co is None:return o
    return mix(o,np.broadcast_to(c_(TINTA)*(1-co)+(CAR if f>=106 else VM)*co,o.shape),ac/n_)
# ------------------------------------------------ cena 2: lago
L=np.load('lago.npz');LA=L['a'].astype('f4')/65535;LB=L['b'].astype('f4')/65535;LC=L['cal'].astype('f4');EL=1920/3240
_n=g_.normal(size=(512,512)).astype('f4')
def lad(s):q=np.fft.irfft2(np.fft.rfft2(_n)*np.exp(-2*(np.pi*s)**2*((np.fft.fftfreq(512)[:,None])**2+(np.fft.rfftfreq(512)[None])**2)),(512,512)).astype('f4');return q/q.std()
N1,N2=lad(5),lad(11)
BAR=np.zeros((H,W),'u1');cv2.fillPoly(BAR,[np.int32([((x+560-338)*EL,(y+1450)*EL) for x,y in((22,112),(100,84),(228,22),(300,60),(440,58),(455,36),(480,60),(950,46),(960,62),(1430,40),(1450,15),(1466,60),(1700,95),(1700,612),(1150,612),(1060,592),(690,597),(590,570),(500,495),(440,400),(180,400),(90,335),(30,215))])],255)
BAR=BAR.astype('f4')/255;BAR=np.clip(B_(cv2.dilate(BAR,np.ones((9,9))),7)*1.25-.12,0,1)
IX,IY=262.,1330.;PX0,PY0=0,0                                   # onde a gota cai
GR=B_(g_.normal(size=(H//2,W//2)),2.4);GR=GR/GR.std()+(lambda q:q/q.std())(cv2.resize(B_(g_.normal(size=(H//2,W//10)),1.4),(W//2,H//2)));GR=cv2.resize(GR,(W,H))
LT1,_w=frase([('Cadê ',F1,0),('a cor?',F2,0)],168);LT2=frase([('Vermelho.',F2,1)],172)[0];BL=814
# ponto da interrogacao: e a propria cor que chega
def _ponto():
    F=fonte(F2,168*4);im=Image.new('L',(900,1200),0);ImageDraw.Draw(im).text((200,900),'?',font=F,fill=255,anchor='ls');a=np.asarray(im);n,lb,st,ce=cv2.connectedComponentsWithStats((a>127).astype('u1'));k=1+int(np.argmax(ce[1:,1]));return (ce[k][0]-200)/4,(ce[k][1]-900)/4,np.sqrt(st[k,4]/np.pi)/4
qx,qy,QR=_ponto();QX=540+LT1[-1][2]+qx;QY=BL+qy
def lago(f,x0=None):
    z=1.0+.050*io(f,150,330,2)+.0;yq=960+(yy-1010)/z+50;xq=540+(xx-540)/z
    if x0 is not None:xq,yq=x0
    t=f/30.;yd=np.clip(yq-592,0,None);ag=ss(yq,600,650)*(1-RM(BAR,xq,yq,cv2.BORDER_REPLICATE));k=620/(yd+46)
    u=(xq-540)*k*.55;v=k*150
    n=RM(N1,(u*.62+t*7)%512,(v+t*20)%512,cv2.BORDER_WRAP)+.8*RM(N2,(u*.9-t*9)%512,(v*1.1+t*13)%512,cv2.BORDER_WRAP)
    am=(.5+3.4*yd/1300)*ag;dx=n*am*1.5;dy=n*am*.45;lz=1+.045*n*ag
    onda=0.;tinta=0.
    if f>=216:                                                 # aneis em perspectiva
        q=np.hypot(xq-IX,(yq-IY)*2.5);T=f-216;fr=T*17.;e=np.exp(-q/520)*np.exp(-T/34);ph=(q-fr)/9.5;j=np.exp(-((q-fr*.72)/(60+fr*.42))**2);onda=np.sin(ph)*j*e*ag;gx=np.cos(ph)*j*e*ag;dx=dx+gx*17*(xq-IX)/(q+20);dy=dy+gx*9*(yq-IY)*2.5/(q+20);lz=lz+onda*.75
        fx=.5*RM(N2,(u*.35+t*3)%512,(v*1.6+t*16)%512,cv2.BORDER_WRAP)+.35*n;ba=np.exp(-(q/(46+T*13))**1.6)     # tinta: fiapos que seguem as ondas
        tinta=ss(ba+.34*fx+.30*onda,.40+T*.014,.86+T*.012)*np.exp(-(T/19)**2)*ag*ss(ba,.04,.30)
    X=(xq+dx)/EL+338;Y=(yq+dy)/EL
    a=RM(LA,X,Y,cv2.BORDER_REFLECT)
    if f>=217:
        b=RM(LB,X,Y,cv2.BORDER_REPLICATE);D_=np.hypot(xq-IX,(yq-IY)*1.25)+GR*20;fr=1500*io(f,214,262,1.7);m=ss(fr-D_,-10,230);fio=np.exp(-((fr-D_-45)/60)**2)*RM(LC,X,Y)
        a=mix(a,b,m)*(1+.30*fio[...,None]*np.array([.2,.35,1.],'f4'))     # a frente vem molhada, um pouco mais viva
    a=a*lz[...,None]
    if f>=216:lu=np.clip((a@G)*1.35+.16+.16*onda+.05*n,0,1);a=mix(a,rampa(lu,[(0,'#4a0a20'),(.3,'#a81430'),(.6,'#ea3348'),(1,'#ff8d80')]),np.clip(tinta,0,.92))
    return a,(xq,yq),n,ag
def escreve(o,co,n,ag,f,luz=1.):
    xq,yq=co
    A1,_=desenha(LT1,168,540,BL,148,221,f,1.6,'agua',14)
    A2,K2=desenha(LT2,172,540,BL,231,999,f,1.1,'agua',14)
    A=np.maximum(A1,A2);cor=mix(np.broadcast_to(c_('#f1ece1'),o.shape),np.broadcast_to(c_('#ff4a3c'),o.shape),r(RM(K2,xq,yq),0,1))
    a=RM(A,xq,yq);yr=2*(BL+3)-yq;ref=RM(A,xq+n*(1.2+.055*np.clip(yq-BL,0,None)),yr+n*1.2)*(yq>BL+3)*ag*np.exp(-np.clip(yq-BL,0,None)/120)
    kr=RM(K2,xq+n*3,yr)
    o=mix(o,mix(np.broadcast_to(c_('#a9b9b3'),o.shape),np.broadcast_to(c_('#d8382f'),o.shape),r(kr,0,1)),np.clip(ref*.62,0,1));o=mix(o,cor,a)
    if f>=150:fichas(o,598,[('#1f4a4b','Verde-lago'),('#c4beb3','Pedra'),('#d93a2b','Vermelho')],'#f1ece1',f,152,222)
    return o
def gota(o,f,cen,Rg,rast=0):
    x,y=cen;d=np.hypot(xx-x,yy-y);return mix(o,np.broadcast_to(CAR,o.shape),r(Rg-d,-.8,.8))
def tela(z):xq,yq=z;return xq,yq
zt0=1.0;QX_,QY_=540+(QX-540),(QY-50-960)+1010
def quadro_(f):
    o=None
    if f<136:
        def dentro(o,n):
            if f<108:return o
            s=.72+.28*sai(f,110,146,3);a,_,_,_=lago(f,(540+(xx-540)/s,960+(yy-960-70*(1-sai(f,110,146,3)))/s));c,p=cam1(f);u=ent(f,108,136,1.9);cy=1075+p+(960-1075-p)*u
            q=np.hypot((xx-548)/1.,(yy-cy)/1.75)+n*(16+60*u);R=1500*u+110*ss(f,108,118);m=(1-ss(q,R*.62-40,R+30));sg=1/(1-min(c,.97));m=m*np.maximum(ss(HZ+(yy-p-HZ)/sg,655,730),ss(c,.60,.86))
            veu=np.exp(-((q-R*.85)/(60+R*.22))**2)*.50*(1-ss(f,121,132))*(1-.75*ss(yy,1290+p,1420+p))*np.maximum(ss(HZ+(yy-p-HZ)/sg,655,730),ss(c,.60,.86));o=mix(o,a,m);return mix(o,np.broadcast_to(NEV,o.shape),veu*ss(f,108,114))
        o=cena1(f,dentro)
        return poe_ponto(o,f)
    if f<150:
        s=.72+.28*sai(f,110,146,3);a,co,n,ag=lago(f,(540+(xx-540)/s,960+(yy-960-70*(1-sai(f,110,146,3)))/s) if s<.9999 else None)
    else:a,co,n,ag=lago(f)
    o=escreve(a,co,n,ag,f) if f>=146 else a
    zt=1.0+.050*io(f,150,330,2);tx=lambda x,y:(540+(x-540)*zt,(y-50-960)*zt+1010)
    alvo=tx(QX,QY)
    if f<162:o=poe_ponto(o,f)
    elif f<216.5:
        sq=np.exp(-(f-162)/5)*np.cos((f-162)*.9)*.35;pu=1+.06*np.sin((f-162)/18*2*np.pi)
        t0=202;pos=lambda g:None
        ch=tx(IX,IY)
        def P_(g):
            pre=np.sin(np.pi*r(g,t0-6,t0+1))*7;u=r(g,t0,216);x=alvo[0]+(ch[0]-alvo[0])*u;y=alvo[1]+pre+(ch[1]-alvo[1])*(u*u*1.75-u*.75)-60*0;return x,y,(QR+2)*(1+.75*u)
        x,y,R=P_(f)
        if f<t0-6:
            d=np.hypot((xx-x)/(1+sq*.6),(yy-y)/(1-sq*.6));o=mix(o,np.broadcast_to(CAR,o.shape),r(R*pu-d,-.8,.8))
        else:
            ac=np.zeros((H,W),'f4');n_=14
            for k in range(n_):x,y,R=P_(min(216,f+k/n_*.5));ac+=r(R-np.hypot(xx-x,yy-y),-.8,.8)
            o=mix(o,np.broadcast_to(CAR,o.shape),ac/n_)
    return o
def quadro(f):
    n=16 if 124<=f<134 else 8 if 114<=f<124 else 1;o=sum(quadro_(f+k/n*.55) if n>1 else quadro_(f) for k in range(n))/n
    g=np.random.default_rng(f).normal(0,.0065,(H,W)).astype('f4');return np.clip(o+B_(g,.6)[...,None]*1.3,0,1)
if __name__=='__main__':
    cv2.setNumThreads(1)
    if sys.argv[1]=='v':
        import time;Q=[]
        for f in map(int,sys.argv[3].split(',')):t=time.time();q=quadro(f);print(f,'%.1fs'%(time.time()-t),flush=True);cv2.imwrite(f'q{f:03d}.png',q*255);Q.append(cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        k=int(sys.argv[4]) if len(sys.argv)>4 else 5
        while len(Q)%k:Q.append(Q[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(Q[i:i+k]) for i in range(0,len(Q),k)])*255)
    else:
        import subprocess as sp;a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-qp','0','-pix_fmt','yuv444p10le',o] if 0 else ['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le','-c:v','libx265','-x265-params','log-level=none','-preset','veryfast','-crf','6',o],stdin=sp.PIPE)
        for f in range(a,b):p.stdin.write((quadro(f)*65535).astype('<u2').tobytes());print(f,flush=True)
        p.stdin.close();sys.exit(p.wait())
