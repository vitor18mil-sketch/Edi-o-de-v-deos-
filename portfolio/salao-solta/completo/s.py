import cv2,numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
W,H,FPS=1080,1920,30;FIM=15.0;NQ=int(FIM*FPS)
T1,T2,T3,T4,TS=2.72,5.39,8.06,9.38,10.54
sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
eo=lambda x,p=3:1-(1-np.clip(x,0,1))**p
CRE=np.float32((.97,.93,.87))[::-1];TER=np.float32((.63,.27,.15))[::-1];ESC=np.float32((.23,.14,.09))[::-1]
F=lambda n,z:ImageFont.truetype('fo/'+n,z)
@lru_cache(None)
def let(L):
    I=Image.new('L',(W,H));d=ImageDraw.Draw(I)
    for t,f,z,x,y,an in L: d.text((x,y),t,font=F(f,z),fill=255,anchor=an)
    return np.asarray(I,np.float32)/255
def cor(im,k,b=.20,w=.62):
    n=np.clip((im-b)/(w-b),0,1.25);l=n.mean(2,keepdims=True);n=l+(n-l)*1.22;n=np.where(n>.85,.85+.15*np.tanh((n-.85)/.15),n);n=np.clip(n,0,1)**.95*np.float32([.93,.985,1.03])
    a=np.clip((im*np.float32([.955,1,1.045])-.15)/(.68-.15),0,1);a=a.mean(2,keepdims=True)*.75+a*.25;a=a*np.float32([1.02,1,.97])*.86
    return a*(1-k)+n*k
def enq(im,s,cx,cy,X,Y): return cv2.warpAffine(im,np.float32([[s,0,X-s*cx],[0,s,Y-s*cy]]),(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def ld(d,i):
    n=len(os.listdir(d));return cv2.imread(f'{d}/{int(np.clip(i,1,n)):03d}.jpg').astype(np.float32)/255
# palavra que entra: sobe freando com borrao; cursiva entra como escrita, da esquerda para a direita
def sobe(L,t,t0,d=.28,dy=70):
    u=(t-t0)/d
    if u<=0: return np.zeros((H,W),np.float32)
    a=let(L);o=dy*(1-eo(u));v=int(dy*3/d/FPS*(1-min(u,1))**2*.9)
    if o>.2: a=cv2.warpAffine(a,np.float32([[1,0,0],[0,1,o]]),(W,H))
    if v>1: a=cv2.blur(a,(1,v))
    return a*sm(u*1.8)
def escreve(L,t,t0,d=.5):
    u=(t-t0)/d
    if u<=0: return np.zeros((H,W),np.float32)
    a=let(L)
    if u>=1: return a
    xs=np.where(a.max(0)>.1)[0];x0,x1=xs[0]-60,xs[-1]+150;X=np.arange(W)[None]+np.arange(H)[:,None]*.25-H*.25*.3
    return a*sm((x0+(x1-x0)*eo(u,2)-X)/110+.5)
poe=lambda o,a,c:o*(1-a[...,None])+c*a[...,None]
# janela: luz fisica na cena inteira (sombra castanha, nunca preta)
@lru_cache(1)
def janela_base():
    g=np.zeros((1400,1400),np.float32)
    for i in range(3):
        for j in range(4): g[60+j*330:60+j*330+300,140+i*380:140+i*380+345]=1
    return cv2.GaussianBlur(g,(0,0),15)
def janela(o,f,dx):
    M=np.float32([[.86,-.30,120+dx],[.16,1.12,-40+.2*dx]]);g=cv2.warpAffine(janela_base(),M,(W,H));g=cv2.GaussianBlur(g,(0,0),9)[...,None]
    som=np.float32([.70,.765,.82]);luz=np.float32([1.0,1.03,1.055]);return o*(1-f+f*(som*(1-g)+luz*g))
def cabelo(pos,s,yt,k,f,dx,wall,t):
    """cena de costas: pos em quadros do clipe, yt = altura do topo da cabeca"""
    i=int(np.floor(pos));u=pos-i;p=f'R/{i:03d}_{int(round(u*100)):02d}.jpg'
    im=(cv2.imread(p) if u>.004 else cv2.imread(f'C/{i:03d}.jpg')).astype(np.float32)/255
    b=enq(im,s,1470,180,540,yt);top=int(yt-s*180)
    if top>0:
        q=cv2.GaussianBlur(b[top+4:top+60],(0,0),25).mean(0,keepdims=True);q=cv2.GaussianBlur(q,(0,0),60);m=sm((np.arange(H)-top)/70)[:,None,None];b=b*m+q*(1-m)
    w=cv2.GaussianBlur(np.concatenate([b[:,:70],b[:,-70:]],1),(0,0),8);ref=b[max(top,0)+20:max(top,0)+110,150:930].reshape(-1,3);r=np.median(ref,0)
    lum=b.mean(2)/r.mean();cr=np.abs((b-b.mean(2,keepdims=True))-(r-r.mean())).sum(2)
    K=(1-sm((.90-lum)/.13))*(1-sm((cr-.026)/.03));K=cv2.GaussianBlur(K,(0,0),1.0)
    yc=cv2.cvtColor(b.astype(np.float32),cv2.COLOR_BGR2YCrCb);yc[...,1:]=cv2.GaussianBlur(cv2.medianBlur(yc[...,1:].copy(),5),(0,0),3.5);o=cor(cv2.cvtColor(yc,cv2.COLOR_YCrCb2BGR),k);jo=.35+.65*cv2.GaussianBlur(K,(0,0),22)[...,None]
    for a,c in wall(t):
        a=a*K*.96;o=o*(1-a[...,None])+(c*(.55+.45*o/np.maximum(o.max(),.9)))*a[...,None]
    return janela(o,f*jo,dx)
L1=(('Ninguém solta','is.ttf',200,540,318,'mm'),('o cabelo','is.ttf',200,540,472,'mm'));L1b=(('por acaso','pin.ttf',236,560,602,'mm'),)
L2=(('Antes,','is.ttf',350,560,1290,'mm'),)
L3=(('alguém','is.ttf',230,400,1005,'mm'),('dele.','is.ttf',230,700,1408,'mm'));L3b=(('cuidou','isi.ttf',372,540,1200,'mm'),)
LS=(('Solta','pin.ttf',525,535,560,'mm'),)
ease=lambda x:sm(x)
def posA(t): return 1+25*(.35+1.70*eo(t/T1,1.9))
PF=posA(T1-1/FPS)
def posE(t): u=(t-TS)/(FIM-TS);return min(104,PF+(104-PF)*(.75*eo(u,1.6)+.25*u))
def cenaA(t):
    d=sm((t-1.75)/.85);return cabelo(posA(t),.98+.07*eo(t/T1,2),705-10*t,1-.85*d,1-d,-60+26*t,lambda t:[(sobe(L1,t,.10),ESC),(escreve(L1b,t,1.16,.46),TER)],t)
def cenaE(t):
    u=(t-TS);p=sm((t-11.95)/1.1);o=cabelo(posE(t),1.05-.05*eo(u/1.2)-.13*p,621+250*p,1,sm(u/.35),-60+26*u,
      lambda t:[(cv2.warpAffine(escreve(LS,t,TS-.02,.42),np.float32([[1-.10*p,0,54*p],[0,1-.10*p,56*p+130*p]]),(W,H)) if p>0 else escreve(LS,t,TS-.02,.42),TER),(sobe(LM,t,12.66),ESC)],t)
    return o*(1+.09*np.exp(-u/.16))
def plano(d,t,t0,s0,s1,dur,cx,cy,k,g=1.,X=540,Y=960):
    s=s0+(s1-s0)*eo((t-t0)/dur,1.6);o=np.clip(cor(enq(ld(d,1+round((t-t0)*FPS)),s,cx,cy,X,Y),k),0,1);return o**g*np.float32([.97,1,1.02])
def sombra(o,a,f=.5): return o*(1-f*cv2.resize(cv2.GaussianBlur(cv2.resize(a,(270,480)),(0,0),9),(W,H)))[...,None] if 0 else o*(1-f*np.clip(cv2.resize(cv2.GaussianBlur(cv2.resize(a,(270,480)),(0,0),9),(W,H)),0,1))[...,None]
def cenaB(t): o=plano('Sb',t,T1,1.27,1.17,T2-T1,1790,1335,.38,.82);a=sobe(L2,t,3.20);return poe(sombra(o,a,.8),a,CRE)
def cenaC(t):
    o=plano('Sc',t,T2,.95,1.04,T3-T2,2350,1040,.62,.66);a=sobe(L3[:1],t,5.45);b=sobe(L3[1:],t,6.90);c=escreve(L3b,t,6.02,.5)
    o=sombra(o,np.maximum(np.maximum(a,b),c));return poe(poe(o,np.maximum(a,b),CRE),c,np.float32((.93,.66,.43))[::-1])
cenaD=lambda t:plano('Sd',t,T3,1.02,.95,T4-T3,1459,1060,.75,.95)
def cenaD2(t):
    o=plano('Sf',t,T4-4/30,.96,1.0,.66,1720,1060,.80,.64) if t<9.9-1e-6 else plano('Sg',t,9.9,1.22,1.30,.64,1800,1060,.84,.64)
    l=o.mean(2,keepdims=True);return (l+(o-l)*.62)*np.float32([.91,.99,1.03])+.02*np.float32([.8,1,1.2])
LM=(('Studio Luz & Fio','is.ttf',150,540,290,'mm'),)
def assina():
    I=Image.new('RGBA',(W,H));d=ImageDraw.Draw(I);f=F('mont.ttf',33);tx='edição  @vitorantonio.edita';w=d.textlength(tx,font=f);g=Image.open('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png').convert('RGBA');g=g.crop(g.getbbox());h=52;g=g.resize((round(g.width*h/g.height),h),Image.LANCZOS)
    B=Image.new('L',(1880,376));ImageDraw.Draw(B).rounded_rectangle((0,0,1879,375),188,fill=255);I.paste((247,240,228,255),(305,1224),B.resize((470,94),Image.LANCZOS));d.text((540,1272),'agende seu horário',font=F('is.ttf',62),fill=(59,36,24,255),anchor='mm')
    x=int((W-w-g.width-22)/2);I.paste(g,(x,1392),g);d.text((x+g.width+22,1418),tx,font=f,fill=(247,240,228,255),anchor='lm');d.text((540,1476),'projeto demonstrativo  •  marca fictícia',font=F('mont.ttf',22),fill=(247,240,228,170),anchor='mm');return np.asarray(I,np.float32)[...,[2,1,0,3]]/255
ASS=assina()
def chicote(o,t):
    """troca de cena no sentido do fio: a velha desce acelerando, a nova chega freando"""
    for T in(T1,T2,T3,T4,9.9,TS):
        d=t-T
        if -.14<d<0: u=(d+.14)/.14;y=230*u**3;v=230*3*u*u/.14/FPS
        elif -1e-6<=d<.2: u=1-d/.2;y=-170*u**3;v=170*3*u*u/.2/FPS
        else: continue
        z=1.0+.10*abs(y)/230;o=cv2.warpAffine(o,np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)+y]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        if v>2: o=cv2.blur(o,(1,int(v)|1))
    return o
VIN=(lambda y,x:1-.16*sm((np.hypot((x-540)/760,(y-900)/1250)-.55)/.75))(*np.mgrid[0:H,0:W].astype(np.float32))[...,None]
def quadro(n):
    t=n/FPS;e=1e-6
    o=cenaA(t) if t<T1-e else cenaB(t) if t<T2-e else cenaC(t) if t<T3-e else cenaD(t) if t<T4-e else cenaD2(t) if t<TS-e else cenaE(t)
    o=chicote(o,t)*VIN
    if t>12.75:
        q=sm((t-12.75)/.4);g=sm((np.arange(H)-1120)/420)[:,None,None]*q*.72;o=o*(1-g)+o*np.float32([.16,.22,.30])*g;a=ASS[...,3:]*sm((t-12.9)/.3);o=o*(1-a)+ASS[...,:3]*a
    r=np.random.default_rng(n).normal(0,1,(H//2,W//2)).astype(np.float32);return np.clip(o+.011*cv2.resize(r,(W,H))[...,None],0,1)
if __name__=='__main__':
    os.makedirs('QS',exist_ok=True)
    if sys.argv[1]=='r':
        from ri import mid
        os.makedirs('R',exist_ok=True);P=[posA(n/FPS) for n in range(NQ) if n/FPS<T1-1e-6]+[posE(n/FPS) for n in range(NQ) if n/FPS>=TS-1e-6]
        for p in P:
            i=int(np.floor(p));u=p-i;f=f'R/{i:03d}_{int(round(u*100)):02d}.jpg'
            if u<=.004 or os.path.exists(f): continue
            a,b=[cv2.imread(f'C/{min(k,104):03d}.jpg') for k in(i,i+1)];m=cv2.addWeighted(a,1-u,b,u,0);x0,x1=560,2400;m[:,x0:x1]=mid(a[:,x0:x1],b[:,x0:x1],u);cv2.imwrite(f,m,[1,95])
        sys.exit()
    L=[int(x) for x in sys.argv[2:]] if sys.argv[1]=='q' else range(int(sys.argv[1]),NQ,4)
    for n in L: cv2.imwrite(f'QS/{n:04d}.png',(quadro(n)*255+.5).astype('u1'))
