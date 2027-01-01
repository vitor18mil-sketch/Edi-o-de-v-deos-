# Fome tem som, video inteiro: reaproveita a abertura aprovada (v.py) e continua
import sys,os,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import v
from v import *
T3,T4,T5,T6,FIMT=7.0,9.49,12.01,14.49,17.3
NT=int(round(FIMT*FPS))
g4=lambda p:cv2.resize(ld(p),(3840,2160),interpolation=cv2.INTER_CUBIC)
hf=lambda im:cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA)
def centro(txt,y,w=None,z=None,fn='anton.ttf'):
    f=ImageFont.truetype(fn,z) if z else caixa(txt,w)[0];b=f.getbbox(txt);return pal_(txt,f,(W-(b[2]-b[0]))/2,y,b),y+b[3]-b[1]
def pal_(txt,f,x,y,b):
    im=Image.new('L',(W,H));ImageDraw.Draw(im).text((x-b[0],y-b[1]),txt,font=f,fill=255);return np.asarray(im,np.float32)/255
LCH,YC=centro('CHIA.',345,900);LES,YE=centro('ESTALA.',560,920);LCR,YR=centro('CROC.',345,900)
LMA,YM=centro('CHIADO',520,860);LNB,YN=centro('NA BRASA',YM+36,430)
print('fins de letra',YC,YE,YR,YM,YN)
AV=pal_('projeto demonstrativo  •  marca fictícia',ImageFont.truetype('mont.ttf',27),0,0,(0,0)) 
def linha(txt,z,y):
    f=ImageFont.truetype('mont.ttf',z);b=f.getbbox(txt);return pal_(txt,f,(W-(b[2]-b[0]))/2,y,b)
AV=linha('projeto demonstrativo  •  marca fictícia',27,1478);_p=Image.new('L',(W,H));ImageDraw.Draw(_p).rounded_rectangle((232,1468,848,1520),26,fill=255);PL=np.asarray(_p,np.float32)/255
def aviso(o): return o  # pedido do Vitor: nada de tarja durante o video
def poe(o,g,mm,fogo,L,t,hit,dy,cy,y0,yb,tapa=.9,clarao=1.):
    a=entra(L,t,hit,dy,cy)
    if a is None: return o
    yy=np.arange(H,dtype=np.float32)[:,None];q=cv2.resize(fogo,(108,192),interpolation=cv2.INTER_AREA)
    luz=np.minimum(cv2.resize(cv2.GaussianBlur(q,(0,0),22),(W,H)),.35)
    q2=np.clip((yy-y0)/(yb-y0),0,1)**2;calor=np.exp(-max(0,t-hit)*5)
    col=np.float32([1,.93,.84])*(1-q2[...,None])+np.float32([1,.42,.11])*q2[...,None]
    lum=(.82-.18*q2+.07*np.sin(t*31)*q2*.6+luz*.9*clarao+.3*calor)*(1+.055*TX)
    C=np.clip(col*lum[...,None],0,1.2);C=C*(1-.35*calor)+C*np.float32([1,.72,.42])*.35*calor
    al=(np.clip(a,0,1)*(1-mm)*(1-tapa*fogo))[...,None]
    hl=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(108,192),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))
    o=o+(hl*(1-mm)*(.12+.22*calor))[...,None]*np.float32([1,.36,.1])*.9
    return o*(1-al)+C*al
NF=len(os.listdir('F'));FX,FY=2000,800
def labareda(o,t,corte,flip,z=1.25,antes=.60,depois=.32):
    """fogo filmado (clipe 124821) sobe, cobre no corte e abre na cena nova"""
    d=t-corte
    if d<-antes or d>depois: return o
    outro=False;fa=ld(f'F/{int(np.clip(22+round(d*FPS),1,NF)):03d}.jpg') if outro else ld(f'A/{int(np.clip(61+round(d*FPS),40,76)):03d}.jpg')
    if flip: fa=fa[:,::-1].copy()
    x0,y0=(FX,FY) if outro else (2130,1020);cx=3840-x0 if flip else x0
    b=grade(warp(fa,fa[::2,::2].copy(),z+.4*max(d,0),cx,y0,540,(900 if outro else 1000)-450*max(d,0)))
    k=smo((d+antes)/antes) if d<0 else 1-smo(d/depois)
    lim=(.18 if abs(d)<.04 else .42)+.62*(1-k);kf=chama(b,lim)
    return o*(1-kf)+b*kf*np.concatenate([np.ones_like(kf),.45+.55*kf,.15+.85*kf],2)
Z=None
def cenaC(t):
    global Z
    if Z is None: Z=np.load('rast.npz')
    j=int(round((t-C2)*FPS));im=ld(f'B/{min(78+j,168):03d}.jpg')
    def c(tt): u=(tt-C2)/2.5;return (.63+.05*ease(u*1.5)+.05*u,1700+110*u,740,540,815)
    g=grade(cam(im,c,t,hf(im)));s,cx,cy,X,Y=c(t)
    A=np.float32([[s*2,0,X-s*cx],[0,s*2,Y-s*cy]]);M=Z['T'][min(77+j,len(Z['T'])-1)]
    mm=cv2.GaussianBlur(cv2.warpAffine(Z['m'].astype(np.float32),(A@np.vstack([M,[0,0,1]])).astype(np.float32),(W,H)),(0,0),2.5)
    fogo=smo((g[...,0]-.42)/.4)*(1-mm);o=poe(g,g,mm,fogo,LCH,t,5.11,420,620,345,YC)
    if t-C2<.12: o=o*(1+.4*(1-(t-C2)/.12))
    return o
def cenaBrasa(t,letra=True):
    j=int(round((t-T3)*FPS));im=g4(f'H/{1+j:03d}.jpg')
    def c(tt): u=(tt-T3)/2.5;return (.92+.16*(1-ease(u*2.2))+.05*u,1330,1130,540,1120)
    g=cam(im,c,t,hf(im));g=np.clip(g,0,1)**1.12*np.float32([1.0,.86,.9]);fogo=smo((g[...,0]-.72)/.25)*smo((g[...,1]-.28)/.2)
    # a brasa escurece de leve em volta da palavra para ela ler bem
    if not letra: return g
    p=smo((t-7.45)/.16);h=cv2.resize(cv2.GaussianBlur(cv2.resize(LES,(108,192),interpolation=cv2.INTER_AREA),(0,0),9),(W,H));g2=g*(1-.62*p*np.clip(h*1.6,0,1))[...,None]
    return poe(g2,g,np.zeros((H,W),np.float32),fogo,LES,t,7.61,90,700,500,YE+420,tapa=.0,clarao=.25)
SIL=cv2.imread('sil.png',0)
def cenaLanche(t,letra=True):
    if letra:
        j=72+int(round((t-T4)*FPS))
        def c(tt): u=(tt-T4)/2.5;return (.475+.10*(1-ease(u*2.4))+.03*u,1322,1266,540,1290)
    else:
        j=196+int(round((t-G3)*FPS))
        def c(tt): return (.60+.05*ease((tt-G3)/.4),1322,1266,540,1200)
    im=ld(f'G/{j:03d}.jpg');im4=cv2.resize(im,(3840,2160),interpolation=cv2.INTER_CUBIC)
    s,cx,cy,X,Y=c(t)
    def sec(tt):
        s_,a_,b_,X_,Y_=c(tt);return cv2.warpAffine(im4,np.float32([[s_,0,X_-s_*a_],[0,s_,Y_-s_*b_]]),(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255
    d0=abs(c(t+.008)[0]-c(t-.008)[0])*1500;nn=1 if d0<2 else 8
    a=sum(sec(t+((q/(nn-1)-.5)*.016 if nn>1 else 0)) for q in range(nn))/nn
    # fundo preto: a filmagem entra somada, so tapa o que esta atras (sem contorno escuro)
    topo=Y-s*cy;a=np.maximum(a-.012,0)*(smo((np.arange(H,dtype=np.float32)-topo-6)/330)*smo((topo+2160*s-8-np.arange(H,dtype=np.float32))/190))[:,None,None]
    l=a.max(2);m=smo((l-.01)/.20)
    # miolo do lanche e solido
    P=[(160,520),(190,455),(260,425),(420,412),(700,412),(1000,425),(1110,460),(1135,530),(1130,640),(1160,760),(1150,838),(150,838),(150,740),(165,620)]
    z=cv2.warpAffine(SIL,np.float32([[2*s,0,X-s*cx],[0,2*s,Y-s*cy]]),(W,H));m=np.maximum(m,cv2.GaussianBlur(z,(0,0),3).astype(np.float32)/255)
    f=1+.05*np.sin(t*23)+.04*np.sin(t*37+1)
    yp=Y+s*(2*842-cy);yy=np.arange(H,dtype=np.float32)[:,None]
    prato=smo((yy-yp)/24)*(1-.0);b=a*1.55*f;b=b/(1+.28*b)*1.12;b=b*np.float32([1.08,.94,.70]);l2=b.mean(2,keepdims=True);b=np.clip(l2+(b-l2)*1.12,0,1)
    b=b*(1-.62*prato[...,None])
    b=b*(1-.35*smo((yy-(Y-40))/380)[...,None])+b*np.float32([1,.62,.34])*(.35*smo((yy-(Y-40))/380))[...,None]
    e=ld(f'H/{1+int((t-T4)*FPS)%88:03d}.jpg');e=cv2.GaussianBlur(cv2.resize(e[:,250:1000],(108,192),interpolation=cv2.INTER_AREA),(0,0),7)
    bg=cv2.resize(e,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255*np.float32([.62,.5,.5])*f*smo((1750-yy)/500)[...,None]
    sil=cv2.warpAffine(SIL,np.float32([[2*s,0,X-s*cx],[0,2*s,Y-s*cy]]),(W,H)).astype(np.float32)/255;sil=cv2.resize(cv2.GaussianBlur(cv2.resize(sil,(270,480)),(0,0),14),(W,H))
    o=bg*.30*(1-.85*sil)[...,None]
    if letra: o=poe(o,o,np.zeros((H,W),np.float32),np.zeros((H,W),np.float32),LCR,t,10.12,420,600,345,YR);o=o*(1-m[...,None])
    return o+b
G2,G3,G4_=12.61,12.94,13.25
def golpes(t):
    """os sons voltam em golpes e param na carne com fogo, na pausa da musica"""
    if t<G2-1e-6:
        j=int(round((t-T5)*FPS));im=ld(f'A/{9+j:03d}.jpg');o=grade(cam(im,lambda x:(.80+.10*ease((x-T5)/.5),2190,1230,540,1120),t,hf(im)));t0=T5
    elif t<G3-1e-6: o=cenaBrasa(T3+.5-.02+(t-G2),False);t0=G2
    elif t<G4_-1e-6: o=cenaLanche(t,False);t0=G3
    else:
        j=int(round((t-G4_)*FPS));im=ld(f'B/{34+j:03d}.jpg');t0=G4_
        o=grade(cam(im,lambda x:(.40+.16*(1-ease((x-G4_)/.45))+.035*(x-G4_),1843,1290,540,1090),t,hf(im)))
    d=t-t0;return o*(1+.35*max(0,1-d/.12))
SIM=Image.open('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png').convert('RGBA');SIM=SIM.crop(SIM.getbbox());SIM=SIM.resize((int(74*SIM.width/SIM.height),74),Image.LANCZOS)
def assina():
    f=ImageFont.truetype('mont.ttf',34);tx='edição  @vitorantonio.edita';b=f.getbbox(tx);w=SIM.width+24+b[2]-b[0];im=Image.new('RGBA',(W,H),(0,0,0,0));x=(W-w)//2;y=YN+92
    im.alpha_composite(SIM,(int(x),int(y)));ImageDraw.Draw(im).text((x+SIM.width+24-b[0],y+37-(b[1]+b[3])/2),tx,font=f,fill=(245,245,240,255));return np.asarray(im,np.float32)/255
ASS=assina();AVF=linha('projeto demonstrativo  •  marca fictícia',23,YN+192)
def cenaMarca(t):
    j=int(round((t-T6)*FPS));yy=np.arange(H,dtype=np.float32)[:,None]
    e=ld(f'H/{1+j%88:03d}.jpg');e=cv2.GaussianBlur(cv2.resize(e[:,250:1000],(108,192),interpolation=cv2.INTER_AREA),(0,0),8)
    bg=cv2.resize(e,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255*np.float32([.34,.26,.26])*(.35+.65*smo((yy-500)/1100))[...,None]
    k=ld(f'K/{1+j:03d}.jpg').astype(np.float32)/255;q=(k[...,0]*.85+k[...,1]*.15);q=cv2.warpAffine(q,np.float32([[.86,0,540-.86*960],[0,.86,1990-.86*1080]]),(W,H))
    q=q*smo((q-.03)/.22)*smo((yy-1130)/260)
    fg=np.stack([np.clip(q*1.25,0,1),q**1.5*.78,q**3*.42],2)
    o=1-(1-np.clip(bg,0,1))*(1-fg);zero=np.zeros((H,W),np.float32);fogo=q*.5
    o=poe(o,o,zero,fogo,LMA,t,T6+.03,200,690,520,YM+40,tapa=0);o=poe(o,o,zero,fogo,LNB,t,15.12,60,YM+80,YM,YN+120,tapa=0)
    a=smo((t-15.35)/.16);dy=18*(1-ease((t-15.35)/.3));S=np.roll(ASS,int(round(dy)),0);al=S[...,3:]*a
    o=o*(1-al)+S[...,:3]*al
    av=(AVF*.62*smo((t-15.5)/.25))[...,None];return o*(1-av)+np.float32([.93,.92,.88])*av
def inteiro(i):
    t=i/FPS
    if t<C2-1e-6: return aviso(v.quadro(i).astype(np.float32)/255)
    o=cenaC(t) if t<T3-1e-6 else cenaBrasa(t) if t<T4-1e-6 else cenaLanche(t) if t<T5-1e-6 else golpes(t) if t<T6-1e-6 else cenaMarca(t)
    for c,fl,z in((T3,True,1.25),(T4,False,1.38),(T6,True,1.5)): o=labareda(o,t,c,fl,z)
    for c in(10.12,T6+.03):
        if 0<=t-c<.3:
            d=t-c;A=8*np.exp(-d*13);o=cv2.warpAffine(np.float32(o),np.float32([[1.01,0,-5.4+A*np.sin(d*95)],[0,1.01,-9.6+A*np.cos(d*80)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    o=aviso(np.clip(np.float32(o),0,1));r=np.random.default_rng(i);return o+cv2.GaussianBlur(r.normal(0,.020,(H,W)).astype(np.float32),(0,0),.7)[...,None]
def grava(i):
    o=inteiro(i);cv2.imwrite(f'Q/{i:04d}.png',(np.clip(o,0,1)*255+.5).astype('uint8')[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    os.makedirs('Q',exist_ok=True)
    ids=[int(x) for x in sys.argv[2:]] if sys.argv[1]=='q' else range(int(sys.argv[1]),NT,4)
    for i in ids: grava(i)
