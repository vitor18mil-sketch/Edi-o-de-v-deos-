import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G,gaussian_filter1d as G1
W,H=1080,1920;F='../pf/txt/montserrat-latin-wght-normal.woff2'
def fonte(px,w=500):
    f=ImageFont.truetype(F,px);f.set_variation_by_axes([w]);return f
def letra(t,larg,base,cx=540,w=500,tr=-.045):
    """mascara 0..1 da palavra com largura larg e linha de base em base"""
    f=fonte(400,w);xs=[];x=0
    for i,c in enumerate(t):xs.append(x);x+=f.getlength(t[i:i+2])-(f.getlength(t[i+1]) if i+1<len(t) else 0)+tr*400
    x-=tr*400;px=int(400*larg/x);f=fonte(px,w);k=px/400;im=Image.new('L',(W,H));d=ImageDraw.Draw(im);x0=cx-larg/2;pos=[]
    for c,a in zip(t,xs):d.text((x0+a*k,base),c,font=f,fill=255,anchor='ls');pos.append((x0+a*k,f.getlength(c)))
    return np.asarray(im).astype('f4')/255,pos,px
L=lambda p:cv2.imread(p).astype('f4')/255
Y=np.arange(H,dtype='f4')[:,None];X=np.arange(W,dtype='f4')[None]
def mis(a,b,m):return a*(1-m[...,None])+b*m[...,None]
def fim(q,n):
    r=np.random.default_rng(1).normal(0,.012,(H,W)).astype('f4');q=q+r[...,None];cv2.imwrite(n,(q.clip(0,1)*255).astype('u1'))
def gelo():
    q=L('gelo.png');m,_,_=letra('Você',960,905,w=560)
    P=np.float32([(0,485),(30,478),(60,470),(100,455),(130,442),(165,436),(200,430),(235,425),(262,416),(290,404),(312,398),(345,390),(380,384),(420,379),(506,379)])*2.134
    e=np.interp(X[0],P[:,0],P[:,1]);g=q.mean(2)
    # ajusta a borda ao maior contraste local
    gy=cv2.Sobel(G(g,2),cv2.CV_32F,0,1,ksize=3);e2=np.array([int(e[x])-22+np.argmin(gy[int(e[x])-22:int(e[x])+22,x]) for x in range(W)]);e2=G1(cv2.medianBlur(e2.astype('f4')[None],5)[0],5)
    vis=1/(1+np.exp((Y-e2[None])/1.2))
    esc=np.exp(-((Y-780)/260)**2)*vis;q=q*(1-.38*esc[...,None]);sh=G(m,22)*vis;q=q*(1-.45*sh[...,None])
    tex=np.clip((g-G(g,14))*1.1+.98,.86,1.06);cor=np.float32([1.0,.985,.965])[None,None]*tex[...,None]
    q=mis(q,cor,m*vis*.97)
    return q
def tecido():
    q=L('tec0.png');h=q.shape[0];y0=520;b=np.zeros((H,W,3),'f4');t=q[:12].mean((0,1));u=q[-12:].mean((0,1))
    # neve/ceu continuam com o proprio degrade
    top=cv2.GaussianBlur(q[:60],(0,0),40)[:1];bot=cv2.GaussianBlur(q[-60:],(0,0),40)[-1:]
    b[:y0]=top;b[y0+h:]=bot;b[y0:y0+h]=q
    k=np.clip((Y-y0)/60,0,1)*np.clip((y0+h-Y)/60,0,1);bb=np.where(Y<H/2,top,0) if 0 else None
    fund=np.where((Y<y0+h/2)[...,None],np.broadcast_to(top,(H,W,3)),np.broadcast_to(bot,(H,W,3)));b=b*k[...,None]+fund*(1-k[...,None])
    b*=(1-.10*np.clip((Y-1450)/470,0,1))[...,None]*(1-.05*np.clip((520-Y)/520,0,1))[...,None]
    m,_,_=letra('imagina',1000,1010,w=560);tinta=np.float32([.14,.07,.16])
    # o tecido e translucido: multiplica
    red=np.clip((b[...,2]-b[...,1])*1.9,0,1);a=m*(1-.52*red)
    f=b/b.max((0,1));q=b*(1-a[...,None])+(b*tinta)*a[...,None];q=mis(q,q*.82,G(m,14)*red*.35*(1-m))
    return q
def cavalos():
    q=L('cav.png');g=q.mean(2);m,_,_=letra('eu',800,668,w=540)
    # borda do bando: primeira linha escura abaixo do campo
    s=G(q[...,2],1.6);campo=G1(np.median(s[520:560],0),40)
    e=np.full(W,900.)
    bl=G(q[...,0],1.6);mk=((s<campo*.72)|((bl/(s+1e-3)>.62)&(s>.3)))&(Y>566);mk=cv2.morphologyEx(mk.astype('u1'),cv2.MORPH_OPEN,np.ones((9,9)))
    nn,lb,st,_=cv2.connectedComponentsWithStats(mk);ok=np.isin(lb,[i for i in range(1,nn) if st[i,4]>6000]);e=np.where(ok.any(0),np.argmax(ok,0),900).astype(float)
    e=cv2.medianBlur(e.astype('f4')[None],5)[0];np.save('e.npy',e)
    vis=1/(1+np.exp((Y-e[None])/1.6))
    poe=np.clip((Y-430)/260,0,1)**1.6*.6
    luz=np.float32([.80,.90,1.0]);cor=luz[None,None]*(1-.12*np.clip((Y-300)/400,0,1))[...,None];po=np.float32([.30,.47,.80])
    cor=cor*(1-poe[...,None])+po*poe[...,None]
    q=q*(1-.25*(G(m,30)*vis)[...,None]);q=mis(q,cor,m*vis*.96);return q
def espaco(pal='ed\u0131to'):
    q=L('nasa.png');g=q.mean(2);m,pos,px=letra(pal,1000,1215,w=500)
    ix=pos[2][0]+pos[2][1]/2
    a=q[480:670,470:620].copy();q[470:680,460:630]=q[470:680,250:420]
    lim=G1(np.argmax(G(g,2)[900:1300]>.24,0)+900.,20);vis=1/(1+np.exp((Y-lim[None])/4))
    d=np.clip((lim[None]-Y)/420,0,1);cor=np.float32([1,.97,.94])*(1-.42*d)[...,None]+np.float32([.35,.08,-.12])*np.exp(-(lim[None]-Y)/70)[...,None]*.5
    q=mis(q,cor,m*vis);q+=(G(m*vis,40)*.10)[...,None]*np.float32([1,.6,.35])
    k=1.15;a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);h,w=a.shape[:2];x0=int(ix-w/2);xh=int(1215-px*.72)-h//2-50;am=np.clip(a.max(2)*5-.35,0,1);r=q[xh:xh+h,x0:x0+w];q[xh:xh+h,x0:x0+w]=r*(1-am[...,None])+a*1.12*am[...,None]
    return q
if sys.argv[1:]==['fim']:
    q=espaco('ed\u0131ta');f=fonte(62,500);im=Image.new('L',(W,H));ImageDraw.Draw(im).text((46,868),'@vitorantonio.',font=f,fill=255,anchor='ls');q=mis(q,np.float32([1,.97,.94])*.86,np.asarray(im).astype('f4')/255);fim(q,'p_fim.png');sys.exit()
for n in sys.argv[1:] or ['gelo','tecido','cavalos','espaco']:fim(globals()[n](),f'p_{n}.png')
cv2.imwrite('c.jpg',np.hstack([cv2.resize(cv2.imread(f'p_{n}.png'),(540,960),interpolation=3) for n in ['gelo','tecido','cavalos','espaco']]))
