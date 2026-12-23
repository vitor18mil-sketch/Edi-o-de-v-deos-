import cv2,numpy as np,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1080,1920
ROXO=np.float32([255,54,122])/255; BRANCO=np.float32([240,245,245])/255; PRETO=np.float32([16,10,11])/255
cl=lambda x:float(min(1,max(0,x)))
def sai(x): return 1-(1-cl(x))**4            # freada suave
def ent(x): return cl(x)**3
def io(x): x=cl(x); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def mola(x,f=2.2,d=5.5): return 0. if x<=0 else 1-np.exp(-d*x)*np.cos(2*np.pi*f*x*.5)   # passa do ponto e volta
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def fonte(t,w=900,wd=125,arq='arq'):
    f=ImageFont.truetype(arq+'.ttf',t);f.set_variation_by_axes([w,wd] if arq=='arq' and f.get_variation_axes()[0]['name'] in(b'Weight','Weight') else ([wd,w] if arq=='arq' else [w]));return f
@functools.lru_cache(None)
def texto(tx,t,w=900,wd=125,arq='arq',cor='b',contorno=0,trk=0):
    """sprite RGBA pré-multiplicado (float32), com 2x de resolução; devolve (img, escala=.5)"""
    f=fonte(t*2,w,wd,arq);m=60;xs=[m];
    for i,c in enumerate(tx): xs.append(m+f.getlength(tx[:i+1])+trk*2*(i+1))
    L=int(xs[-1]+m);A=int(t*2*1.6);im=Image.new('L',(L,A),0);d=ImageDraw.Draw(im)
    if trk:
        for c,x in zip(tx,xs): d.text((x,A*.78),c,255,font=f,anchor='ls')
    elif contorno: 
        d.text((m,A*.78),tx,255,font=f,anchor='ls',stroke_width=contorno);i2=Image.new('L',(L,A),0);ImageDraw.Draw(i2).text((m,A*.78),tx,255,font=f,anchor='ls');im=Image.fromarray(np.clip(np.int16(im)-np.int16(i2),0,255).astype('uint8'))
    else: d.text((m,A*.78),tx,255,font=f,anchor='ls')
    a=np.float32(im)/255;c={'b':BRANCO,'r':ROXO,'p':PRETO}[cor];return np.dstack([a*c[0],a*c[1],a*c[2],a])
def larg(tx,t,**k): return texto(tx,t,**k).shape[1]/2-60
def poe(img,sp,M,al=1.,add=False,mask=None):
    """cola o sprite (pré-mult.) com a matriz 2x3 ou 3x3; mask = onde o texto NÃO aparece (objeto na frente)"""
    h,w=sp.shape[:2];P=np.float32([[0,0],[w,0],[w,h],[0,h]]);M=np.float32(M)
    if M.shape[0]==2:q=P@M[:,:2].T+M[:,2]
    else:q=cv2.perspectiveTransform(P[None],M)[0]
    x0,y0=np.floor(q.min(0)).astype(int)-2;x1,y1=np.ceil(q.max(0)).astype(int)+2;x0,y0=max(0,x0),max(0,y0);x1,y1=min(img.shape[1],x1),min(img.shape[0],y1)
    if x1<=x0 or y1<=y0 or al<=0:return img
    T=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]]);M3=T@(M if M.shape[0]==3 else np.vstack([M,[0,0,1]]).astype('f4'))
    s=cv2.warpPerspective(sp,M3,(x1-x0,y1-y0),flags=cv2.INTER_AREA if h>900 else cv2.INTER_LINEAR)*al
    if mask is not None:s=s*(1-mask[y0:y1,x0:x1,None])
    r=img[y0:y1,x0:x1];img[y0:y1,x0:x1]=(r+s[...,:3]) if add else r*(1-s[...,3:])+s[...,:3];return img
def mat(x,y,e=1.,rot=0.,ax=0.,ay=0.,ex=None):
    """âncora (ax,ay) do sprite em (x,y) da tela"""
    c,s=np.cos(np.radians(rot)),np.sin(np.radians(rot));ex=e if ex is None else ex
    R=np.float32([[c*ex,-s*e],[s*ex,c*e]]);return np.hstack([R,(np.float32([x,y])-R@np.float32([ax,ay]))[:,None]])
def sombra(sp,s=14,f=.55,dy=10):
    a=np.pad(sp[...,3],60);a=G(a,s)*f;o=np.zeros(a.shape+(4,),'f4');o[...,3]=a;return o
def ruido(h,w,s,sem):
    return G(np.random.default_rng(sem).normal(0,1,(h,w)).astype('f4'),s)
@functools.lru_cache(None)
def fita(L,A,sem=0,tx=None,t=0,rasgo=1):
    """pedaço de fita crepe roxa (2x), pontas rasgadas, rugas finas e brilho; texto impresso em branco"""
    r=np.random.default_rng(sem);L,A=int(L*2),int(A*2);m=24;h,w=A+2*m,L+2*m
    rug=np.repeat(G(r.normal(0,1,(1,w)).astype('f4'),1.6)*2.2,h,0)*.6+cv2.resize(G(r.normal(0,1,(h//10+2,w)).astype('f4'),1.3),(w,h))*1.4      # rugas atravessadas
    lz=cv2.resize(r.normal(0,1,(4,max(4,w//160))).astype('f4'),(w,h),interpolation=2)
    fib=r.normal(0,1,(h,w)).astype('f4');fib=cv2.blur(fib,(1,9))
    br=1+.085*rug+.05*lz+.05*fib;y=(np.arange(h)-m)/A;br*=(1+.10*np.exp(-((y-.12)/.10)**2)-.10*np.exp(-((y-.96)/.09)**2))[:,None].astype('f4')
    def borda(n,s1,k):b=G(r.normal(0,1,(n,1)).astype('f4'),s1)[:,0];b=b/abs(b).max()*k;return b
    X=np.arange(w)[None];Y=np.arange(h)[:,None];q=2 if rasgo else .5
    e=m+borda(h,5,9*q)+borda(h,1.2,3*q);d=w-m+borda(h,6,9*q)+borda(h,1.2,3*q);c=m+borda(w,40,2);b=h-m+borda(w,40,2)
    a=np.clip(X-e[:,None]+.5,0,1)*np.clip(d[:,None]-X+.5,0,1)*np.clip(Y-c[None]+.5,0,1)*np.clip(b[None]-Y+.5,0,1);a=G(a.astype('f4'),.7)
    cor=ROXO[None,None]*br[...,None]+np.float32([.06,.05,.06])*np.clip(rug*.35,0,1)[...,None]
    if tx:
        s=texto(tx,t,900,118);k=s.shape[0];y0=int(h/2-k*.78+t*2*.355);x0=(w-s.shape[1])//2;z=np.zeros((h+400,w+800,4),'f4');z[y0+200:y0+200+k,x0+400:x0+400+s.shape[1]]=s;z=z[200:200+h,400:400+w];ta=z[...,3:]*(.97-.05*np.clip(rug,0,2)[...,None]*.5)
        cor=cor*(1-ta)+BRANCO*np.clip(1+.03*rug,0,1.03)[...,None]*ta
    a=a*.985;return np.dstack([np.clip(cor,0,1)*a[...,None],a])
def cola_fita(img,sp,x,y,k,rot=-2.,e=.5,al=1.):
    """fita batendo na tela: chega grande e assenta com sombra"""
    if k<=0:return img
    q=sai(k*1.5);es=e*(1+.55*(1-q));al*=cl(k*5);h,w=sp.shape[:2];r=rot+(1-q)*7
    img=poe(img,sombra_c(id(sp),sp),mat(x+4+22*(1-q),y+9+40*(1-q),es,r,w/2+60,h/2+60),al*(.55+.45*q));return poe(img,sp,mat(x,y,es,r,w/2,h/2),al)
_s={}

def sombra_c(i,sp):
    if i not in _s:_s[i]=sombra(sp)
    return _s[i]
def zoom(a,e,cx=.5,cy=.5,rot=0,dx=0,dy=0):
    h,w=a.shape[:2];M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,e);M[0,2]+=dx;M[1,2]+=dy;return cv2.warpAffine(a,M.astype('f4'),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def borra(a,ang,n):
    if n<2:return a
    n=int(n);k=np.zeros((n,n),'f4');c=(n-1)/2;d=np.radians(ang)
    for t in np.linspace(-c,c,n*2):k[int(round(c+t*np.sin(d))),int(round(c+t*np.cos(d)))]=1
    return cv2.filter2D(a,-1,k/k.sum(),borderType=cv2.BORDER_REFLECT)
def zoomborra(a,f,cx=.5,cy=.5,n=9): return sum(zoom(a,1+f*t,cx,cy) for t in np.linspace(0,1,n))/n
def halo(a,k=.35,lim=.62,s=26):
    b=np.maximum(0,a-lim);p=cv2.resize(b,(W//4,H//4),interpolation=3);p=G(p,s/4)*.7+G(p,s)*.6;return a+cv2.resize(p,(W,H))*k*np.float32([1.12,.93,1.0])
def cor(a,ex=1.,sat=.85,roxo=.05,cont=1.12):
    """tratamento único: preto fundo, sombra levemente roxa, luz neutra"""
    y=(a@np.float32([.114,.587,.299]))[...,None];a=y+(a-y)*sat;a=a*ex;a=np.where(a>0,a,0);a=np.clip(a,0,4);a=a/(1+np.maximum(0,a-.82)*.55);a=.5+(a-.5)*cont-.015;s=np.clip(1-y*2.2,0,1)
    return a+s*roxo*np.float32([.62,.10,.34])
vig=None
def vinheta(a,f=.38):
    global vig
    if vig is None:
        Y,X=np.mgrid[:H,:W].astype('f4');vig=(np.clip(((X/W-.5)/.72)**2+((Y/H-.5)/.70)**2,0,1.4)**1.6)[...,None]
    return a*(1-f*vig)
