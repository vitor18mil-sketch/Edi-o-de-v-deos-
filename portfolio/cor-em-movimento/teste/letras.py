# letra que se mexe como a cor. camada(f) -> cor e alfa (1920x1080)
import numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
from rot import *
SS=2;cache={}
def glifos(tx,fonte,tam,tr=0.):
    f=ImageFont.truetype(f'fo/{fonte}.ttf',tam*SS);P=[];x=0.
    for i,c in enumerate(tx):
        P.append((c,x/SS));x+=f.getlength(tx[i:i+2])-f.getlength(tx[i+1:i+2]) if i+1<len(tx) else f.getlength(c);x+=tr*tam*SS
    return f,P,(x-tr*tam*SS)/SS
def img(fonte,tam,c):
    k=(fonte,tam,c)
    if k not in cache:
        f=ImageFont.truetype(f'fo/{fonte}.ttf',tam*SS);m=tam*SS//2;w=int(f.getlength(c))+2*m;h=int(tam*SS*1.9)
        im=Image.new('L',(w,h));ImageDraw.Draw(im).text((m,m//2+int(tam*SS*1.05)),c,font=f,fill=255,anchor='ls');cache[k]=(np.asarray(im,'f4')/255,m,m//2+int(tam*SS*1.05))
    return cache[k]
def poe(A,fonte,tam,c,x,y,esc=1.,rot=0.,al=1.,sk=0.):          # x,y = base da letra; gira e escala no meio dela
    if al<=.002 or c==' ' or not -400<x<1400:return
    g,m,b=img(fonte,tam,c);k=esc/SS;cx=(g.shape[1]-2*m)/2+m;cy=b-tam*SS*.33;co,si=math.cos(rot)*k,math.sin(rot)*k
    X=x+(cx-m)/SS;Y=y-tam*.33;M=np.float32([[co,-si+sk*k,X-co*cx-(-si+sk*k)*cy],[si,co,Y-si*cx-co*cy]])
    p=np.float32([[0,0,1],[g.shape[1],0,1],[0,g.shape[0],1],[g.shape[1],g.shape[0],1]])@M.T;x0,y0=np.floor(p.min(0)).astype(int)-1;x1,y1=np.ceil(p.max(0)).astype(int)+2;x0,y0=max(0,x0),max(0,y0);x1,y1=min(1080,x1),min(1920,y1)
    if x1<=x0 or y1<=y0:return
    M[0,2]-=x0;M[1,2]-=y0;q=cv2.warpAffine(cv2.GaussianBlur(g,(0,0),.55) if esc<=1.02 else g,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_LINEAR)*al;r=A[y0:y1,x0:x1];np.maximum(r,q,out=r)
mola=lambda t:1-math.exp(-5.5*t)*math.cos(9*t) if t>0 else 0.
FL=[('Tem algo',400),('errado aqui.',545)];VM=[('Vermelho',455,46),('não flutua.',652,58)];AZ=[('Azul não',1250,141),('tem pressa.',1400,157)]
def desenha(f):
    A=np.zeros((1920,1080),'f4')
    if f<56:                                                  # redonda, boiando; quando a bola cai, as letras caem junto
        n=0
        for tx,y in FL:
            _,P,w=glifos(tx,'fredoka-500-normal',132)
            for c,x in P:
                t0=-12+n*.85;a=ou(lp(f,t0,t0+9));q=f/24;dy=11*math.sin(q*2.6+n*.55)+26*(1-a);ro=.05*math.sin(q*2.1+n*.8)
                s=max(0,f-(Q-5)-((n*7)%5)*.35);poe(A,'fredoka-500-normal',132,c,(1080-w)/2+x,y+dy+s*s*13,.7+.3*a,ro+s*.05*(1 if n%2 else -1),a*(1-lp(s,5,8.5)));n+=1
    if Q-4<f<PA+8:                                             # pesada e inclinada: entra batendo, segue quando a bola freia
        for j,(tx,y,t0) in enumerate(VM):
            _,P,w=glifos(tx,'barlow-condensed-800-italic',222,-.005)
            for i,(c,x) in enumerate(P):
                t=f-t0-i*.35
                if t<=0:continue
                e=1-math.exp(-t/1.5);dx=-(1-e)*1250;osc=math.exp(-t/3.2)*math.sin(t*.9)*16*(t>2);s=max(0,f-(FR+1)-j*1.2);dx+=osc+(s**2.1)*11;tr=0
                if L<=f<FR:tr=1.6*math.sin(f*2.9+i*.4+j)
                poe(A,'barlow-condensed-800-italic',222,c,(1080-w)/2+x+dx-8,y+tr,1.,0.,min(1,t/1.2),-.18*(1-e)-.05*min(1,s/3))
    if f>140:                                                 # fina e espacada: chega devagar, uma letra depois da outra
        for tx,y,t0 in AZ:
            _,P,w=glifos(tx,'urbanist-200-normal',136,.055)
            for i,(c,x) in enumerate(P):
                a=io(lp(f,t0+i*1.7,t0+i*1.7+18));q=(f-t0)/24;poe(A,'urbanist-200-normal',136,c,(1080-w)/2+x,y-34*(1-a)+5*math.sin(q*1.5+i*.35),1.,0.,a)
        A=np.clip(A*1.12,0,1)
    return A
def camada(f):
    r=(Q-6<f<Q+9)or(t_:=57<f<70)or(FR<f<PA+8);n=(28 if f>FR else 16) if r else 1
    A=sum(desenha(f+(k+.5)/n*.5-.25 if n>1 else f) for k in range(n))/n
    if f>140:
        yy,xx=np.mgrid[1080:1480,0:1080].astype('f4');A[1080:1480]=cv2.remap(A,xx+2.2*np.sin(yy/38+f*.16),yy+1.2*np.sin(xx/70+f*.11),cv2.INTER_LINEAR)
    return A,(np.float32([.90,.955,1.]) if f<120 else np.float32([1.,1.,.985]))
if __name__=='__main__':
    import sys
    v=[]
    for f in(0,4,12,30,46,50,52,60,64,80,103,107,150,165,185,205):
        A,c=camada(f);p='t1/'+f'{min((6,52,60,66,84,102,110,140,160,200),key=lambda q:abs(q-f)):04d}.jp2';b=cv2.resize(cv2.imread(p,-1).astype('f4')/65535,(1080,1920));b=b*(1-A[...,None])+c*A[...,None];b=cv2.resize(b,(320,569),interpolation=cv2.INTER_AREA);b=np.ascontiguousarray((b.clip(0,1)*255).astype('u1'));cv2.putText(b,str(f),(5,18),0,.5,(0,0,0),1);v.append(b)
    cv2.imwrite('l.png',np.vstack([np.hstack(v[:8]),np.hstack(v[8:])]))
