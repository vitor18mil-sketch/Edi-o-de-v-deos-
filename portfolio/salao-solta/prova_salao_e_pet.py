import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
rd=lambda p:cv2.imread(f'f/{p}.png').astype(np.float32)/255
def gr(o): return np.clip(o+np.random.default_rng(1).normal(0,.012,(H,W,1)),0,1)
def cor(im,k=1.,b=.20,w=.62):
    n=np.clip((im-b)/(w-b),0,1.2);l=n.mean(2,keepdims=True);n=l+(n-l)*(1+.22*k);n=np.clip(n,0,1)**.95
    n=n*(np.float32([.93,.985,1.03])*k+(1-k));return np.clip(im*(1-k)+n*k,0,1)
def enq(im,s,cx,cy,X=540,Y=960,bm=cv2.BORDER_REPLICATE): return cv2.warpAffine(im,np.float32([[s,0,X-s*cx],[0,s,Y-s*cy]]),(W,H),flags=cv2.INTER_AREA,borderMode=bm)
def let(L):
    I=Image.new('L',(W,H));d=ImageDraw.Draw(I)
    for t,f,z,y in L: d.text((540,y),t,font=ImageFont.truetype('fo/'+f,z),fill=255,anchor='mm')
    return np.asarray(I,np.float32)[...,None]/255
def poe(o,a,c): return o*(1-a)+np.float32(c[::-1])*a
def parede(im,s,cx,cy,Y):
    o=enq(im,s,cx,cy,Y=Y);top=int(Y-s*cy)
    if top>0:
        b=cv2.GaussianBlur(o[top+4:top+60],(0,0),25).mean(0,keepdims=True);b=cv2.GaussianBlur(b,(0,0),60);m=sm((np.arange(H)-top)/70)[:,None,None];o=o*m+b*(1-m)
    return o
def atras(bruto,cor_,a,c):
    # so cai na parede: mede distancia da cor da parede, o cabelo fica intacto
    w=cv2.GaussianBlur(np.median(bruto[:, :120],axis=1,keepdims=True),(1,201),0);lum=bruto.mean(2,keepdims=True)/w.mean(2,keepdims=True)
    cr=np.abs((bruto-bruto.mean(2,keepdims=True))-(w-w.mean(2,keepdims=True))).sum(2,keepdims=True)
    k=(1-sm((.93-lum)/.13))*(1-sm((cr-.022)/.03));k=cv2.GaussianBlur(k,(0,0),1.1)[...,None];return poe(cor_,a*k,c)
TER=(.60,.24,.15);CR=(.97,.93,.87)
# salao
q1=enq(rd('50739_9'),.95,1800,1145);s1=poe(cor(q1,.25),let([('ninguém solta o cabelo','bodi.ttf',92,420),('por acaso.','bodi.ttf',92,530)]),CR)
b=enq(rd('50743_9'),1.0,2350,1000);s2=poe(cor(b,.65),let([('antes,','bodi.ttf',150,400),('alguém cuidou dele.','bodi.ttf',96,540)]),CR)
b=parede(rd('51912_3.7'),.80,1960,1080,1200);s3=atras(b,cor(b,1),let([('Solta.','bodi.ttf',400,560)]),TER)
b=parede(rd('51912_4.1'),.72,1960,1080,1250);s4=atras(b,cor(b,1),let([('Solta.','bodi.ttf',400,540)]),TER)
cv2.imwrite('ps.jpg',np.hstack([gr(x)*255 for x in(s1,s2,s3,s4)]))
# pet
AM=(1.,.97,.90)
def sombra(o,a): return o*(1-.45*cv2.GaussianBlur(a,(0,0),16)[...,None])
def txt(o,L,c=AM): a=let(L);return poe(sombra(o,a),a,c)
def viv(o): l=o.mean(2,keepdims=True);return np.clip(sm(l+(o-l)*1.18)*.4+(l+(o-l)*1.18)*.6,0,1)
h,w=rd('180682_20').shape[:2]
p1=txt(viv(enq(rd('180682_2'),1.78,w*.55,h*.5)),[('cara de quem','bagel.ttf',104,290),('VAI','bagel.ttf',270,455),('pro banho','bagel.ttf',130,1420)])
e=rd('276619_5.5');eh=e.shape[0];g=cv2.GaussianBlur(e,(0,0),.8)
fo=enq(g,.9,1900,0,Y=700,bm=cv2.BORDER_CONSTANT);fo=np.maximum(fo,enq(cv2.flip(rd('276619_4.5'),1),.9,1900,900,Y=1500,bm=cv2.BORDER_CONSTANT)*sm((np.arange(H)-1250)/200)[:,None,None]);a=sm((fo.mean(2,keepdims=True)-.05)/.25)
Y=np.arange(H)[:,None,None];d=rd('132355_1');hh,ww=d.shape[:2];bgd=viv(enq(d,1920/hh*1.0,ww*.60,hh*.5))
yb=np.argmax(cv2.GaussianBlur(a[...,0],(0,0),9)>.6,axis=0);a=np.maximum(a,sm((Y[...,0]-yb[None]-40)/60)[...,None]);p2=bgd*(1-a)+np.maximum(fo**.8*np.float32([1,.97,.95]),.0)*a
p3=txt(bgd,[('cara de quem','bagel.ttf',104,300),('VOLTOU','bagel.ttf',250,470)])
d=rd('135025_2.0');hh,ww=d.shape[:2];p4=viv(enq(d,1920/hh,ww*.385,hh*.5))
cv2.imwrite('pp.jpg',np.hstack([gr(x)*255 for x in(p1,p2,p3,p4)]))
