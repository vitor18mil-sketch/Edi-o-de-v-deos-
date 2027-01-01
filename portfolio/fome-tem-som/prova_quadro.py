import sys,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
d=sys.argv[1]
fp=d+'/anton.ttf'
im=Image.open(d+'/a.png').convert('RGB')
W,H=1080,1920
# plano: carne inteira em pe
cw=3060;x0=313;s=W/cw
v=im.crop((x0,0,x0+cw,2160)).resize((W,int(2160*s)),Image.LANCZOS)
y0=800
a=np.zeros((H,W,3),np.float32);va=np.asarray(v,np.float32)/255;h=va.shape[0]
# continua o fundo desfocado acima e abaixo
def ext(strip,n):
    b=Image.fromarray((strip*255).astype('uint8')).resize((W,n),Image.BICUBIC).filter(ImageFilter.GaussianBlur(60));return np.asarray(b,np.float32)/255
up=ext(va[:160][::-1],y0+200);up*=np.linspace(0.05,1,y0+200)[:,None,None]**1.3
a[:y0+200]=up
dn=ext(va[-120:][::-1],H-y0-h+200);dn*=np.linspace(1,0.0,len(dn))[:,None,None]**1.5
a[y0+h-200:]=dn
m=np.ones(h);m[:200]=np.linspace(0,1,200);m[-160:]=np.linspace(1,0,160);m=(m*m*(3-2*m))[:,None,None]
a[y0:y0+h]=a[y0:y0+h]*(1-m)+va*m
base=a.copy()
# cor: contraste, sombra levemente fria, meio-tom quente
def grade(a):
    l=a.mean(2,keepdims=True);a=l+(a-l)*1.08
    a=np.clip(a*1.18,0,1);a=a**0.92
    a=a*a*(3-2*a)*.55+a*.45
    l=a.mean(2,keepdims=True)
    return np.clip(a+(1-l)**4*np.array([-.004,.004,.012])+l*(1-l)*np.array([.05,.012,-.03]),0,1)
# letra atras da carne
t=Image.new('L',(W,H));dr=ImageDraw.Draw(t)
def line(txt,y,w):
    f=ImageFont.truetype(fp,400);b=f.getbbox(txt);f=ImageFont.truetype(fp,int(400*w/(b[2]-b[0])));b=f.getbbox(txt)
    dr.text(((W-(b[2]-b[0]))/2-b[0],y-b[1]),txt,font=f,fill=255);return y+b[3]-b[1]
y=line('FOME TEM',330,900);y=line('SOM',y+34,900)
print('fim da letra',y,'topo do video',y0)
T=np.asarray(t,np.float32)/255

import cv2
vb=cv2.cvtColor(np.asarray(v),cv2.COLOR_RGB2BGR);vb2=np.clip(vb.astype(float)*1.8,0,255).astype('uint8')
k=W/3060;r=(int((446-313)*k)-14,int(690*k)-6,int(2800*k)+24,int(1130*k))
mk=np.zeros(vb.shape[:2],'uint8');cv2.grabCut(vb2,mk,r,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_RECT)
M=((mk==1)|(mk==3)).astype('uint8')
M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((15,15)));n,lb,st,_=cv2.connectedComponentsWithStats(M)
M=(lb==1+st[1:,4].argmax()).astype('uint8');M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)))
M=cv2.GaussianBlur(M.astype(np.float32),(0,0),2.2);F=np.zeros((H,W),np.float32);F[y0:y0+h]=M
g=grade(base)
yy=np.linspace(0,H,H)[:,None];q=np.clip((yy-330)/(1100-330),0,1)
top=np.array([1.,.93,.84]);bot=np.array([1.,.36,.07])
col=top*(1-q[...,None]**2.2)+bot*q[...,None]**2.2
rng=np.random.default_rng(1);nz=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),40);nz/=abs(nz).max()
lum=(.97-.25*q)*(1+.10*nz)
L=col*lum[...,None]
TT=cv2.GaussianBlur(T,(0,0),.8)*(1-F)
halo=cv2.GaussianBlur(T,(0,0),45)*(1-F)
fire=np.clip((g[...,0]-.35)*1.6,0,1)*(1-F)   # fogo passa na frente da letra
o=g+halo[...,None]*np.array([.20,.06,.015])
al=(TT*(1-.85*fire))[...,None]
o=o*(1-al)+L*al
rim=cv2.GaussianBlur(T,(0,0),30);o+=(F*rim)[...,None]*g*np.array([.7,.35,.15])
o+=rng.normal(0,.012,(H,W,1))
f=ImageFont.truetype(fp,30)
im2=Image.fromarray((np.clip(o,0,1)*255).astype('uint8'));dd=ImageDraw.Draw(im2)
im2.save(d+'/prova.png');raw=Image.open(d+'/a.png').convert('RGB').crop((1235,0,2450,2160)).resize((W,H))
sh=Image.new('RGB',(2*W+40,H),'white');sh.paste(raw,(0,0));sh.paste(im2,(W+40,0));sh.save(d+'/comp.png')
