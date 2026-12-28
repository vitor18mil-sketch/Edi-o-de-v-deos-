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
# ------------------------------------------------ cena 1: portal
P=np.load('portal.npz');PM=P['m'].astype('f4');PT=B_(P['tx'].astype('f4'),3.)
PMp=[PM];PTp=[PT]
for _ in range(2):PMp.append(cv2.pyrDown(PMp[-1]));PTp.append(cv2.pyrDown(PTp[-1]))
kP=float(P['k']);eP=1.317;XP,YP=float(P['x0']),float(P['y0']);Y0_=H-1000*eP;HZ=742*eP+Y0_;FH=145.
R_=np.array([(0,508),(60,503),(130,518),(240,493),(290,497),(380,487),(470,488),(560,490),(600,500),(700,528),(800,533),(893,522),(950,503),(1010,518),(1055,524),(1110,495),(1160,465),(1240,475),(1400,440),(1500,440)],'f4')
g_=np.random.default_rng(4);NX=np.arange(-200,1280,.5);RY=np.interp(NX/eP+228,R_[:,0],R_[:,1])*eP+Y0_
for w,a in((9,.5),(21,.7),(61,.9),(161,1.4)):
    k=np.hanning(w);RY+=np.convolve(g_.normal(size=NX.size+400),k/np.sqrt((k**2).sum()),'same')[200:-200]*a
RY2=np.interp(NX,np.linspace(-200,1280,9),HZ-np.array([58,74,66,88,72,60,82,70,64]))+np.convolve(g_.normal(size=NX.size+400),np.hanning(41)/3.8,'same')[200:-200]*1.
NU=np.load('nuvem.npy').astype('f4');MMED=np.load('mar_med.npy');ML=B_(MMED,1)
kx=np.median(ML[:, 700:1900],1);LIN=cv2.GaussianBlur(kx[:,None],(1,0),0,sigmaY=18)[:,0] if 0 else np.convolve(np.pad(kx,30,'edge'),np.ones(61)/61,'valid')
_cap={}
def mar(i):
    if _cap.get('i')==i:return _cap['q']
    if 'c' not in _cap or _cap['i']>i:_cap['c']=cv2.VideoCapture('mar.mp4');_cap['i']=-1
    while _cap['i']<i:o,q=_cap['c'].read();_cap['i']+=1
    l=q.astype('f4')@G
    for bx in(1038,1402):
        a=l[455:500,bx-22:bx+22];a[...]=l[455:500,bx+40:bx+84]
    _cap['q']=l;return l
SX,RS=540,392
def cam1(f):
    c=.055*io(f,0,104,2)-.03*np.sin(np.pi*ss(f,96,112))+1.75*ent(f,104,142,2.6);p=130*io(f,60,112,2)-225*io(f,104,144,2.2);z=1+2.35*ent(f,110,144,2.5);return c,p,z
def sol_y(f):return HZ+RS+30-(RS+30+HZ-1140)*sai(f,69,112,3.2)-(1140-960+95)*io(f,104,144,2.2)
LET1=frase([('Falta ',F1,0),('uma cor.',F2,0)],150)[0];LET2=frase([('Agora ',F1,0),('sim.',F2,1)],150)[0]
def cena1(f,quad):
    c,p,z=cam1(f);yw=960+(yy-960)/z+p;xw=SX+(xx-540)/z;cy=sol_y(f);d=np.hypot(xw-SX,yw-cy);v=yw/HZ
    on=ss(f,70,106);al=(ss(on*2300-d,-500,500) if on<1 else np.ones_like(d)) if on>0 else np.zeros_like(d)      # a luz se espalha a partir do sol
    a=rampa(v,[(0,'#cb885b'),(.45,'#dda476'),(.85,'#edc79a'),(1,'#f2d0a6')]);b=rampa(v,[(0,'#bd7050'),(.45,'#d5825e'),(.8,'#ec966e'),(1,'#f6ac82')]);o=mix(a,b,al)
    # nuvens finas filmadas
    n=RM(NU,(xw+f*.22+40)*.62,(yw-500)*.42);nv=ss(yw,505,700)*(1-ss(yw,1130,1280));n=np.clip(n*nv,-2,2.6);o=o*(1+.021*n[...,None]*np.array([.9,1.,1.1],'f4'))
    if on>0:
        o=mix(o,np.broadcast_to(c_('#ff6c55'),o.shape),al*(.42*np.exp(-np.clip(d-RS,0,None)/150)))
        sb=rampa((yw-cy)/RS/2+.5,[(0,'#ee1f3a'),(.55,'#f52f40'),(1,'#ff5a4a')])*(1+.05*n[...,None]);bor=1.1/z+.6;o=mix(o,sb,r(RS-d,-bor,bor)*(1-.16*ss(yw,HZ-330,HZ-60)))
    if quad is not None:o=quad(o,d,z,cy)
    # serra: duas camadas, bruma embaixo
    for RYk,sm,m1,m2,n1,n2 in((RY,40.,'#5d4c70','#a9826f','#562750','#c0405a'),(RY2,22.,'#443a66','#6f5a6c','#421c4c','#8a2a52')):
        s=1/(1-min(c,1.7)/sm);xk=540+(xw-540)/s;yk=HZ+(yw-HZ)/s;ry=np.interp(xk[0],NX,RY if RYk is RY else RY2)[None];w=.6/z+.25;m=r(yk-ry,-w,w)*(yw<HZ+1);t=np.clip((yk-ry)/(HZ-ry),0,1);A=rampa(t*.95,[(0,m1),(1,m2)]);Bq=rampa(t*.95,[(0,n1),(1,n2)]);o=mix(o,mix(A,Bq,al),m)
    # mar filmado, no plano do chao: a camera anda por cima dele
    dz=np.maximum(yw-HZ,.02);Z=FH/dz;ys=FH/(Z+c);xs=(xw-540)*Z/(Z+c);e=1.42;vy=462+ys*e;vx=1206+xs*e;l=RM(mar(f+4),vx,vy,cv2.BORDER_REFLECT)
    ll=np.interp(vy[:,0],np.arange(1440),LIN)[:,None];w=l/ll;w=np.clip((w-.52)*.52,0,1.25)
    yh=ys;w=w*(1-.25*np.exp(-yh/14))+.10*np.exp(-yh/14)
    A=rampa(w,[(0,'#1b1b4c'),(.14,'#37325f'),(.34,'#836469'),(.66,'#dcab84'),(1.25,'#fde8c6')])
    if on>0:
        av=ss(on*1500-(yw-HZ)-.35*abs(xw-540),-260,260) if on<1 else 1.
        lg=250+.42*ys;pt=np.exp(-(np.abs(xs)/lg)**2.6);w2=np.clip(w*(.72+.75*pt),0,1.3);Bq=rampa(w2,[(0,'#24154c'),(.14,'#5a1c55'),(.34,'#c02a50'),(.62,'#ff4f56'),(.95,'#ff9a80'),(1.3,'#ffe0c4')]);Cq=rampa(w*.95,[(0,'#1f174a'),(.14,'#43265a'),(.34,'#8f4a5e'),(.66,'#e88a72'),(1.3,'#ffd9b8')]);A=mix(A,mix(Cq,Bq,pt),np.broadcast_to(av,w.shape)*1.)
    ag=r(yw-HZ,-.5/z-.2,.5/z+.2);o=mix(o,A,ag)
    # letra: fica no ceu, entre o portal e a serra
    s=1/(1-min(c,1.3)/1.45)
    if s<4:
        def poe(im):
            A1,K1=desenha(LET1,150,540,485,3,90,f,1.1);A2,K2=desenha(LET2,150,540,485,93,999,f,1.3);A_=np.maximum(A1,A2)
            return A_,K2
        A_,K2=poe(o);mv=abs(s-1)>1e-3 or p>.1 or z>1
        X=540+(xw-540)/s;Y=HZ+(yw-HZ)/s
        if mv:A_=RM(A_,X,Y);K2=RM(K2,X,Y)
        cor=mix(np.broadcast_to(c_('#1d2163'),o.shape),np.broadcast_to(c_('#54204f'),o.shape),al*.35*ss(Y,330,520));cor=mix(cor,np.broadcast_to(c_('#dc1236'),o.shape),r(K2,0,1)*1.);o=mix(o,cor,A_)
        cam=np.zeros((90,W,4),'f4');fx=o.copy() if not mv else None
        base=np.zeros((H,W,3),'f4');u=np.zeros_like(base);u2=u+1;args=(300-12,[('#ecc79b','Areia'),('#1d2163','Índigo'),('#f0263c','Carmim')],'#1d2163',f,6,96,float(f>=47));fichas(u,*args);fichas(u2,*args);al_=1-(u2-u)[...,0];u=np.dstack([u,al_])
        if mv:u=RM(u,X,Y)
        o=o*(1-u[...,3:])+u[...,:3]
        global SLOT
    # bolinha vazia que cai do letreiro, cresce e mergulha atras da serra
    if 47<=f<72:o=bolinha(o,f,xw,yw)
    # portal
    if c<.93:
        s=1/(1-c);xt=540+(xw-540)/s;yt=HZ+(yw-HZ)/s;esc=kP/eP/(s*z);lv=0 if esc<1.35 else 1;q=2**lv
        U=((xt/eP+228-XP)*kP)/q;V=((yt-Y0_)/eP-YP)*kP/q;t=r(RM(PMp[lv],U,V),.22,.78);tx=RM(PTp[lv],U,V)
        yb=1726.;lw=(w-.35)*26;yr=2*yb-yt;ref=RM(PMp[2],((xt+lw*(1+(yt-yb)/160))/eP+228-XP)*kP/4,((yr-Y0_)/eP-YP)*kP/4)*ss(yt,yb-9,yb+5)*np.exp(-np.clip(yt-yb,0,None)/330)
        o=mix(o,np.broadcast_to(c_('#17184c'),o.shape),ref*np.clip(1.12-.75*w,.12,.92))
        sg=1.6*min(s,3);borda=np.clip((t-B_(t[np.clip(np.arange(t.shape[0])-int(2*min(s,3)),0,None)],sg))*1.5,0,1)*t;cor=rampa(np.clip(.5+tx*.55,0,1),[(0,'#0f1140'),(.5,'#1b1e5c'),(1,'#33387f')]);luz=mix(np.broadcast_to(c_('#8a6a86'),o.shape),np.broadcast_to(c_('#f4405a'),o.shape),al)
        perto=.35+.65*np.exp(-np.abs(d-RS*.6)/420);cor=mix(cor,luz,np.clip(borda*perto*(.12+.5*al),0,.6))
        molha=ss(yt,yb-34,yb-2);cor=cor*(1-.35*molha[...,None]);t=t*(1-ss(yt+(w-.4)*22,yb-3,yb+4));o=mix(o,cor,t*(1-ss(c,.80,.93)))
    return o
def bolinha(o,f,xw,yw):
    n=16;ac=np.zeros((H,W),'f4')
    for k in range(n):
        g=f+k/n*.4;u=ent(g,48,68,2.1);re=-34*np.sin(np.pi*r(g,47,54));sl=1/(1-cam1(g)[0]/1.45);x0=540+181.8*sl;y0=HZ+(323-HZ)*sl;x=x0+(540-x0)*io(g,48,66,2);y=y0+re+(HZ+RS+60-y0)*u;R=23+(RS-23)*io(g,49,68,2.2);lar=.95+3.9*(R-23)/(RS-23);d=np.hypot(xw-x,yw-y);an=(np.arctan2(yw-y,xw-x)/(2*np.pi)*14+g*.05)%1
        ac+=r(lar-np.abs(d-R),-.7,.7)*r(.5-np.abs(an-.5),.09,.09+1.2*14/(2*np.pi*R))
    ry=np.interp(xw[0],NX,np.minimum(RY,RY2))[None];return mix(o,np.broadcast_to(c_('#1d2163'),o.shape),ac/n*(yw<ry))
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
    a=RM(LA,X,Y,cv2.BORDER_REPLICATE)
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
def tinge(a):                                                   # o lago visto por dentro do sol
    l=a@G;return rampa(np.clip(l*1.55+.05,0,1),[(0,'#8c1236'),(.2,'#cf1f3c'),(.45,'#f5333f'),(.75,'#ff7a5c'),(1,'#ffd0a8')])
RT=1115.
def quadro_(f):
    if f<144:
        def dentro(o,d,z,cy):
            if f<114:return o
            s=.80+.20*io(f,114,144,2);a,_,_,_=lago(f,(540+(xx-540)/s,960+(yy-960)/s));a=tinge(a);ed=r(RS-d,-.8,.8)*ss(f,114,138)*(1-.0*d);return mix(o,a,ed)
        return cena1(f,dentro)
    a,co,n,ag=lago(f)
    if f<150 or 1:
        pass
    o=escreve(a,co,n,ag,f) if f>=146 else a
    # o sol encolhe ate virar o ponto do "?"
    zt=1.0+.050*io(f,150,330,2);tx=lambda x,y:(540+(x-540)*zt,1010+(y-1010)*zt) if 0 else (540+(x-540)*zt,(y-50-960)*zt+1010)
    alvo=tx(QX,QY)
    if f<162:
        u=io(f,143,162,2.4);R=np.exp(np.log(RT)+(np.log(QR+2)-np.log(RT))*u);w=1-(R-QR)/(RT-QR);cx=540+(alvo[0]-540)*w**1.5;cy=960+(alvo[1]-960)*w**1.5
        d=np.hypot(xx-cx,yy-cy);m=r(R-d,-.9,.9);ti=mix(tinge(a),np.broadcast_to(CAR,o.shape),ss(u,.35,.8)*1.);o=mix(o,ti,m);hal=np.exp(-np.clip(d-R,0,None)/(20+R*.12))*.35*(1-m)*(1-ss(f,156,162));o=mix(o,np.broadcast_to(c_('#ff4a4a'),o.shape),hal)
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
    n=24 if 124<=f<132 else 7 if 118<=f<144 else 1;o=sum(quadro_(f+k/n*.55) if n>1 else quadro_(f) for k in range(n))/n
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
