import cv2,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
WW,WH=760,1266
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
eo=lambda t:1-(1-np.clip(t,0,1))**3
yy,xx=np.mgrid[0:WH,0:WW].astype('f4')
F={'lava':('f/13456698.mp4',30),'neve':('f/6619308.mp4',25),'ceu':('f/12279778.mp4',60),'show':('f/3941289.mp4',30),'onda':('f/2873484.mp4',25)}
_c={}
@lru_cache(60)
def bruto(n,i):
    if n not in _c:_c[n]=[cv2.VideoCapture(F[n][0]),-1]
    c=_c[n]
    if c[1]+1!=i:c[0].set(1,i)
    c[1]=i;return c[0].read()[1]
def quad(n,t,cx,cy,h,z=1.,desce=0):
    '''recorte da filmagem no tempo t (s), centro cx,cy (0-1), altura h em pixels da fonte'''
    q=bruto(n,int(t*F[n][1]));H,W=q.shape[:2];h=h/z;w=h*WW/WH;x0,y0=np.clip(cx*W-w/2,0,W-w),np.clip(cy*H-h/2,0,H-h);k=WH/h
    return cv2.warpAffine(q,np.float32([[k,0,-x0*k],[0,k,-y0*k+desce]]),(WW,WH),flags=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA,borderMode=2).astype('f4')/255
FT={'six':'fo/SixCaps.ttf','ant':'fo/Antonio.ttf'}
@lru_cache(40)
def palavra(t,lar,alt,esp=0):
    '''palavra esticada para ocupar lar x alt'''
    f=ImageFont.truetype(FT['six'],900);x=20;p=Image.new('L',(6000,1500));d=ImageDraw.Draw(p)
    for ch in t:d.text((x,40),ch,font=f,fill=255);x+=d.textlength(ch,font=f)+esp
    a=np.array(p);ys,xs=np.where(a>20);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1];return cv2.resize(a,(lar,alt),interpolation=cv2.INTER_AREA).astype('f4')/255
def poe(t,lar,alt,cx,cy,dy=0,z=1.,esp=0):
    m=palavra(t,lar,alt,esp);return cv2.warpAffine(m,np.float32([[z,0,cx-lar*z/2],[0,z,cy-alt*z/2+dy]]),(WW,WH),flags=1)
lu=lambda q:q@np.float32([.114,.587,.299])
def mundo(n,k):
    '''k = quadros desde que a porta comecou a abrir'''
    s=k/30
    if n=='lava':
        q=quad(n,2.2+s*1.15,(.47),.5,1080,1.0+.03*s,330);l=q[...,2]*.75+q[...,1]*.5
        e=eo((k-3)/11);m=poe('VÍDEO',610,610,380,365,dy=560*(1-e),z=1+.012*s);oc=sm(.40,.62,cv2.GaussianBlur(l,(0,0),1.2))*np.clip(sm(585,760,yy)+.0,0,1);oc=np.maximum(oc,sm(.62,.85,l)*sm(560,700,yy));ba=np.clip((yy-400)/330,0,1)
        c=np.float32([.80,.90,1.])[None,None]*(1-ba[...,None])+np.float32([.12,.42,1.])[None,None]*ba[...,None];m=(m*(1-oc))[...,None];h=cv2.GaussianBlur(q,(0,0),40)*.5
        q=q*(1-m)+(c*.94+h*.2)*m;return np.clip(q+h*.25,0,1)
    if n=='neve':
        q=quad(n,.6+s*1.0,.60,.52,1080,1.02);g=lu(q);q=np.clip((q-.05)*1.08,0,1)*np.float32([1.04,1.,.965])
        e=eo((k-3)/11);m=poe('BOM',560,820,380,560,dy=560*(1-e),z=1+.012*s);q2=cv2.GaussianBlur(g,(0,0),1.);oc=np.clip(sm(.40,.27,q2)+sm(.86,.92,q2),0,1)*sm(590,700,yy+(q2-.5)*120)
        c=np.float32([.13,.05,.72]);som=.70+.38*cv2.GaussianBlur(g,(0,0),18)[...,None];m=(m*(1-oc))[...,None];return np.clip(q*(1-m)+c*som*m,0,1)
    if n=='ceu':
        q=quad(n,1.+s*1.6,.5,.5,1700,1.0+.03*s);g=lu(q);q=np.clip(q**1.08*1.12,0,1)
        e=eo((k-2)/14);m=poe('LEVA',590,560,380,345,dy=600*(1-e),z=1+.012*s);oc=np.clip(sm(640,735,yy+(g-.5)*70),0,1);so=np.exp(-((xx-380)**2+(yy-560)**2)/(2*190**2))
        c=np.float32([.27,.15,.055])*(1+.5*so[...,None])+np.float32([.02,.09,.16])*sm(300,800,yy)[...,None];m=(m*(1-oc)*.96)[...,None];return np.clip(q*(1-m)+c*m+so[...,None]*np.float32([.5,.8,1.])*.16,0,1)
    if n=='show':q=quad(n,14+s,.47,.45,1440,1.5);return np.clip(q*1.7,0,1)
    if n=='onda':q=quad(n,1.6+s,.70,.5,1080,1.1);return q
if __name__=='__main__':cv2.imwrite('v.png',np.hstack([cv2.resize(mundo(n,k).astype('f4')*255,(430,716),interpolation=3) for n,k in(('lava',30),('neve',30),('ceu',30),('show',8),('onda',8))]))
