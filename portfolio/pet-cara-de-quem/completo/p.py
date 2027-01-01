import cv2,numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
W,H,FPS=1080,1920,30;FIM=14.6;NQ=int(round(FIM*FPS))
sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1));eo=lambda x,p=3:1-(1-np.clip(x,0,1))**p
rgb=lambda h:np.float32([int(h[i:i+2],16)/255 for i in(5,3,1)])
CRE,AMA,AZU,AGUA=rgb('#FFF6E4'),rgb('#FFD23F'),rgb('#16324F'),rgb('#BFE6F2')
F=lambda n,z:ImageFont.truetype('fo/'+n,z)
# cena: inicio, pasta, 1o quadro, escala (unid. 960), centro dos olhos (unid. 960), depois do banho?
C=[(0,'pug',1,3.60,(558,215),0),(1.22,'bea',1,3.60,(576,277),0),(2.37,'yor',1,3.60,(574,269),0),(2.95,'pug3',1,3.60,(545,215),0),
 (4.56,'pom',1,3.60,(606,232),1),(5.85,'pom',40,3.92,(606,232),1),(6.98,'mal4',1,3.85,(583,195),1),(8.15,'esc',1,3.60,(545,235),1),(9.0,'cin',3,3.60,(418,236),1),(10.16,'pom2',1,3.70,(604,268),1),(10.72,'mal3',1,4.0,(590,190),1)]
BAT=[.07,.65,1.22,1.81,2.37,2.95,4.67,5.27,5.85,6.41,6.98,7.57,8.15,9.27,9.87,10.16,10.44,10.72,11.03]
@lru_cache(None)
def let(t,f,z):
    fo=F(f,z);b=fo.getbbox(t,anchor='mm');I=Image.new('L',(b[2]-b[0]+80,b[3]-b[1]+80));ImageDraw.Draw(I).text((40-b[0],40-b[1]),t,font=fo,fill=255,anchor='mm');return np.asarray(I,np.float32)/255,(40-b[0],40-b[1])
def salta(t,f,z,x,y,u,rot=0):
    """letra gorda que pula na batida: passa do tamanho e assenta"""
    if u<=0: return None
    s=1+(-.55*(1-eo(u/.10,2)) if u<.10 else .10*np.exp(-(u-.10)*11)*np.cos((u-.10)*24)) if u<.7 else 1.0
    if u<.10: s=.5+.60*eo(u/.10,2)
    a,(ax,ay)=let(t,f,z);r=np.deg2rad(rot);c,n=s*np.cos(r),s*np.sin(r)
    m=cv2.warpAffine(a,np.float32([[c,-n,x-c*ax+n*ay],[n,c,y-n*ax-c*ay]]),(W,H),flags=cv2.INTER_LINEAR);return m*sm(u/.05)
def poe(o,a,c,f=.42):
    if a is None: return o
    d=cv2.GaussianBlur(cv2.resize(np.roll(a,10,0),(270,480)),(0,0),5);d=cv2.resize(d,(W,H));o=o*(1-f*np.float32([.9,.95,1.0])*d[...,None]);return o*(1-a[...,None])+c*a[...,None]
def tom(im,dep):
    l=im.mean(2,keepdims=True)
    if dep: c=sm((im[...,:1]-im[...,2:])/.16);n=l+(im-l)*(1.04*(1-c)+.45*c);n=n*np.float32([.97,1.0,1.03])
    else: n=l+(im-l)*.84;n=n*np.float32([1.05,1.0,.955])*.96
    n=np.clip(n,0,1);return n*.55+sm(n)*.45
def ld(p,i): return cv2.imread(f'P/{p}/{int(np.clip(i,1,len(os.listdir("P/"+p)))):03d}.jpg').astype(np.float32)/255
def cara(t):
    k=max(i for i in range(len(C)) if C[i][0]<=t+1e-6);t0,p,i0,s,(ex,ey),dep=C[k];im=ld(p,i0+round((t-t0)*FPS));z=im.shape[1]/960;d=t-t0
    b=min([t-x for x in BAT if x<=t+1e-6],default=9);q=s*(1+.07*np.exp(-d/.07)*(k!=4)+.010*np.exp(-b/.09)+.014*d)/z
    if k==3: q=q*(1+.03*sm((t-3.5)/1.1))
    Y=850;Y=min(q*ey*z,max(H-q*(im.shape[0]-ey*z),Y));o=cv2.warpAffine(im,np.float32([[q,0,540-q*ex*z],[0,q,Y-q*ey*z]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if z<2.5: o=o+.45*(o-cv2.GaussianBlur(o,(0,0),2.2))
    o=tom(np.clip(o,0,1),dep);v=int(70*np.exp(-d/.03)) if k not in(0,4,5) else 0
    return cv2.blur(o,(v|1,1)) if v>2 else o
# espuma real: abaixo da borda e toda cheia; a borda usa o brilho da filmagem
@lru_cache(8)
def espuma(i):
    e=ld('esp',i);s=1.4;e=cv2.warpAffine(e,np.float32([[s,0,540-s*1900],[0,s,0]]),(W,2520),flags=cv2.INTER_CUBIC);l=e.mean(2);a=sm((l-.13)/.26)
    d=cv2.GaussianBlur((l>.3).astype(np.float32),(0,0),14);yb=np.argmax(d>.72,axis=0).astype(np.float32);yb=cv2.GaussianBlur(yb[None],(0,0),25)[0];a=np.maximum(a,sm((np.arange(2520)[:,None]-yb[None]-10)/50))
    a=a*sm((np.arange(2520)[:,None]-6)/170)
    c=(np.clip(e,.22,1)**.55*1.02)*(AGUA*.30+.72);return np.clip(c,0,1),a
def camada(o,y,v,i):
    c,a=espuma(i);M=np.float32([[1,0,0],[0,1,y]]);pc,pa=c,a
    c=cv2.warpAffine(pc,M,(W,H),borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(pa,M,(W,H))
    if y<0: pass
    v=min(v,15)
    if v>3:
        q=cv2.GaussianBlur(np.dstack([c*a[...,None],a]),(0,0),sigmaX=1.2,sigmaY=v/3.2);a=q[...,3];c=q[...,:3]/np.maximum(a,1e-3)[...,None]
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(270,480)),(0,0),7),(W,H));o=o*(1-.35*sh[...,None]);return o*(1-a[...,None])+c*a[...,None]
TOPO=-560
def espumas(o,t):
    for ta,tb,sobe in((3.66,4.44,1),(4.50,5.06,0),(10.98,11.50,1)):
        if ta<=t+1e-6<tb:
            u=(t-ta)/(tb-ta);f=(lambda u:sm(u)) if sobe else (lambda u:u**1.9);y=(1960+(TOPO-1960)*f(u)) if sobe else TOPO+(1990-TOPO)*f(u);y2=(1960+(TOPO-1960)*f(min(1,u+.02))) if sobe else TOPO+(1990-TOPO)*f(min(1,u+.02));v=abs(y2-y)/.02/(tb-ta)/FPS*.45
            return camada(o,y,v,1+round((t-(3.66 if t<6 else ta))*FPS))
    if 4.44-1e-6<=t<4.50: return camada(o,TOPO,0,1+round((t-3.66)*FPS))
    return o
def assina():
    I=Image.new('RGBA',(W,H));d=ImageDraw.Draw(I);f=F('mont.ttf',33);tx='edição  @vitorantonio.edita';w=d.textlength(tx,font=f);g=Image.open('/home/user/Edi-o-de-v-deos-/identidade/simbolo-transparente.png').convert('RGBA');g=g.crop(g.getbbox());h=52;g=g.resize((round(g.width*h/g.height),h),Image.LANCZOS)
    x=int((W-w-g.width-22)/2);I.paste(g,(x,1362),g);d.text((x+g.width+22,1388),tx,font=f,fill=(22,50,79,255),anchor='lm');d.text((540,1446),'projeto demonstrativo  •  marca fictícia',font=F('mont.ttf',22),fill=(22,50,79,185),anchor='mm');return np.asarray(I,np.float32)[...,[2,1,0,3]]/255
ASS=assina()
@lru_cache(1)
def botao():
    I=Image.new('L',(W*2,H*2));ImageDraw.Draw(I).rounded_rectangle((540,2090,1620,2270),90,fill=255);return np.asarray(I.resize((W,H),Image.LANCZOS),np.float32)/255
def cartao(t):
    j=round((t-11.2)*FPS);e=ld('esf',1+j);h=e.shape[0];q=H/h*1.20+.012*(t-11.2);o=cv2.warpAffine(e,np.float32([[q,0,540-q*1150],[0,q,H-q*h]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    l=o.mean(2,keepdims=True);l=np.clip((l-.25)/.65,0,1)**.7;o=(AGUA*.66)*(1-l)+(AGUA*.45+.55)*l;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);m=np.exp(-(((xx-540)/560)**4+((yy-830)/640)**4))[...,None];o=o*(1-.55*m)+np.float32([1,.995,.97])*.55*m
    o=poe(o,salta('Espuma','bagel.ttf',236,540,520,t-11.58,-3),AZU,.12);o=poe(o,salta('& Focinho','bagel.ttf',206,540,740,t-11.86,-3),AZU,.12)
    u=t-12.47
    if u>0:
        o=poe(o,salta('banho e tosa','nun.ttf',66,540,925,u),AZU,0);b=botao();s=1 if u>.5 else 1+.10*np.exp(-u*9)*np.cos(u*24);b=cv2.warpAffine(b,np.float32([[s,0,540*(1-s)],[0,s,1090*(1-s)]]),(W,H))*sm(u/.05);o=poe(o,b,AMA,.22);o=poe(o,salta('agende o horário','nun.ttf',54,540,1090,u),AZU,0)
    a=ASS[...,3:]*sm((t-12.95)/.3);return o*(1-a)+ASS[...,:3]*a
def quadro(n):
    t=n/FPS
    if t>=11.50-1e-6: o=cartao(t)
    else:
        o=cara(t)
        if t<4.55:
            o=poe(o,salta('cara de quem','bagel.ttf',112,540,285,t+.06),CRE);o=poe(o,salta('VAI','bagel.ttf',330,540,495,t-.60,-4),AMA);o=poe(o,salta('pro banho','bagel.ttf',150,540,1465,t-1.20,2),CRE)
        elif t<6.95: o=poe(o,salta('cara de quem','bagel.ttf',112,540,285,9),CRE,1.0);o=poe(o,salta('VOLTOU','bagel.ttf',246,540,490,t-4.62,-3),AMA)
        o=espumas(o,t)
        if t>=11.20: u=sm((t-11.34)/.16);o=o*(1-u)+cartao(t)*u if u>0 else o
    r=np.random.default_rng(n).normal(0,1,(H//2,W//2)).astype(np.float32);return np.clip(o+.009*cv2.resize(r,(W,H))[...,None],0,1)
if __name__=='__main__':
    os.makedirs('QP',exist_ok=True)
    for n in([int(x) for x in sys.argv[2:]] if sys.argv[1]=='q' else range(int(sys.argv[1]),NQ,4)): cv2.imwrite(f'QP/{n:04d}.png',(quadro(n)*255+.5).astype('u1'))
