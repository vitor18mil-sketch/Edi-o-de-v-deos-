# Fome tem som, teste: cru -> fogo real cobre -> grelhado com letra -> close
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;FPS=30;cv2.setNumThreads(1)
CUT,FO,TE,SO,C2,FIM=2.0,2.616,2.929,3.243,4.485,5.733
N=int(round(FIM*FPS))
def ld(p):
    return cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
ease=lambda x:1-(1-np.clip(x,0,1))**4
smo=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
def warp(im,half,s,cx,cy,X,Y):
    """ponto (cx,cy) da filmagem cai em (X,Y) com escala s"""
    src,k=(half,.5) if s<.62 else (im,1)
    M=np.float32([[s/k,0,X-s*cx],[0,s/k,Y-s*cy]])
    a=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
    t=Y-s*cy;b=t+2160*s
    if t<=0 and b>=H: return a
    # fora da filmagem: a propria imagem muito desfocada, apagando
    sm=cv2.GaussianBlur(cv2.resize(half,(240,135),interpolation=cv2.INTER_AREA),(0,0),9)
    e=cv2.warpAffine(sm,np.float32([[s*16,0,X-s*cx],[0,s*16,Y-s*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)/255
    y=np.arange(H,dtype=np.float32)
    fora=np.maximum(np.maximum(t-y,y-b),0);e*=np.exp(-fora/260)[:,None,None]
    m=smo((y-t)/230 if t>0 else np.ones(H))*smo((b-y)/170 if b<H else np.ones(H));m=m[:,None,None]
    return a*m+e*(1-m)
def cam(im,f,t,half):
    a=f(t-.008);b=f(t+.008);d=abs(a[0]-b[0])*1500+abs(a[4]-b[4])
    n=1 if d<2 else int(min(16,max(4,d/3)))
    return sum(warp(im,half,*f(t+(j/(n-1)-.5)*.016 if n>1 else t)) for j in range(n))/n
# cameras: escala, ponto da filmagem, ponto na tela
def cA(t): u=t/CUT;return (.90+.10*u*u,2190-60*u,1230,540,1120)
def cB(t):
    u=ease((t-CUT)/.62);z=1+.035*(t-CUT)/2.5
    return ((1.0+(.353-1.0)*u)*z,1843,1290,540,1120+(1262-1120)*u)
def cC(t): u=(t-C2)/(FIM-C2);return (.90+.09*ease(u*1.3)+.03*u,1500+260*u,1230,540,1060)
def grade(a):
    l=a.mean(2,keepdims=True);a=l+(a-l)*1.03
    a=np.clip(a*1.15,0,1)**.93;a=a*a*(3-2*a)*.5+a*.5
    l=a.mean(2,keepdims=True);a=a+(1-l)**4*np.float32([-.004,.003,.010])+l*(1-l)*np.float32([.04,.012,-.02])
    # fogo: brasa na borda, miolo quase branco (tira o amarelo digital e devolve volume)
    R,G,B=a[...,0],a[...,1],a[...,2];am=smo((G/np.maximum(R,.02)-.30)/.35)*smo((G-B-.06)/.22)*smo((R-.12)/.25)
    p=cv2.resize(am*G,(270,480),interpolation=cv2.INTER_AREA)
    nu=cv2.resize(.5*cv2.GaussianBlur(p,(0,0),5)+.5*cv2.GaussianBlur(p,(0,0),22),(a.shape[1],a.shape[0]));nu=smo((nu-.25)/.72)
    rr=np.maximum(R,G);ng=rr*(.34+.50*nu*smo((rr-.5)/.5)+.10*(G-.5)*(rr>.5));nb=rr*(.05+.44*nu**2)
    N_=np.stack([rr,np.minimum(ng,G*1.02),nb],2);m=am[...,None]
    return np.clip(a*(1-m)+N_*m,0,1)
# letra
f0=lambda z:ImageFont.truetype('anton.ttf',z)
def caixa(txt,w):
    b=f0(400).getbbox(txt);f=f0(int(400*w/(b[2]-b[0])));return f,f.getbbox(txt)
def pal(txt,f,x,y,b):
    im=Image.new('L',(W,H));ImageDraw.Draw(im).text((x-b[0],y-b[1]),txt,font=f,fill=255);return np.asarray(im,np.float32)/255
F1,B1=caixa('FOME TEM',900);esp=F1.getlength('FOME ');Y1=345;h1=B1[3]-B1[1]
bf=F1.getbbox('FOME');bt=F1.getbbox('TEM')
LF=pal('FOME',F1,90,Y1,bf);LT=pal('TEM',F1,990-(bt[2]-bt[0]),Y1,bt)
F2,B2=caixa('SOM',900);LS=pal('SOM',F2,90,Y1+h1+34,B2);YB=Y1+h1+34+B2[3]-B2[1]
rng=np.random.default_rng(3)
TX=cv2.resize(rng.normal(size=(H//3,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*.5+cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),14)*14
TX=np.clip(TX,-2.2,2.2)
def entra(L,t,hit,dy,cy):
    """chega freando e encosta exatamente na batida"""
    d=.15
    if t<hit-d: return None
    def um(tt):
        u=1-(1-np.clip((tt-(hit-d))/d,0,1))**2.2;s=1.16-.16*u
        if tt>hit: s=1+.018*np.exp(-(tt-hit)*9)*np.cos((tt-hit)*26)-.018*np.exp(-(tt-hit)*9)
        z=s*(1+.018*(tt-CUT)/2.5)
        return cv2.warpAffine(L,np.float32([[z,0,540*(1-z)],[0,z,cy*(1-z)+dy*(1-u)]]),(W,H)),smo((tt-(hit-d))/(d*.6))
    n=12 if t<hit+.01 else 1
    o=0
    for j in range(n):
        a,al=um(t-(j/n)*.022);o=o+a*al
    return o/n
# mascara da carne: recorta uma vez e acompanha
def mascara():
    im=ld('B/001.jpg');h=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA)
    P=[(228,640),(235,565),(268,522),(350,500),(425,425),(520,378),(620,364),(760,352),(900,368),(1050,374),(1130,383),(1210,402),(1320,424),(1480,466),(1530,520),(1612,560),(1625,660),(1580,760),(1440,838),(1300,886),(850,888),(650,830),(330,795),(240,735)]
    m=np.zeros(h.shape[:2],'uint8');cv2.fillPoly(m,[np.int32(P)],255);m=(cv2.GaussianBlur(m,(0,0),7)>127).astype('uint8');m=cv2.erode(m,cv2.getStructuringElement(2,(17,17)))
    return h,m
def rastreia():
    h0,m=mascara();g0=cv2.cvtColor(h0,cv2.COLOR_RGB2GRAY)
    er=cv2.erode(m,np.ones((45,45)));p0=cv2.goodFeaturesToTrack(g0,400,.01,12,mask=er);T=[];p=p0;g=g0;ok=np.ones(len(p0),bool)
    for i in range(1,158):
        g1=cv2.cvtColor(cv2.resize(ld(f'B/{i:03d}.jpg'),(1920,1080),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)
        p,s,_=cv2.calcOpticalFlowPyrLK(g,g1,p,None,winSize=(31,31));ok&=s[:,0]>0;g=g1
        M,_=cv2.estimateAffinePartial2D(p0[ok],p[ok],ransacReprojThreshold=2);T.append(M)
    np.savez('rast.npz',m=m,T=np.array(T));cv2.imwrite('mask.png',np.where(m[...,None]>0,h0[...,::-1],h0[...,::-1]//5));print('rastro',T[-1],ok.sum(),'fim letra',YB)
def chama(b,lim):
    # a chama encolhe da borda para o miolo, em vez de sumir como mancha
    v=(b[...,1]*.9+b[...,0]*.1);p=cv2.resize(v,(270,480),interpolation=cv2.INTER_AREA)
    p=cv2.morphologyEx(p,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(19,19)));v=np.minimum(v,cv2.resize(cv2.GaussianBlur(p,(0,0),2),(W,H))+.06)  # so chama grande
    n=.45*v+.35*cv2.resize(cv2.GaussianBlur(p,(0,0),7),(W,H))+.2*cv2.resize(cv2.GaussianBlur(p,(0,0),20),(W,H))
    return smo((n-lim*.86)/.16)[...,None]
def quadro(i):
    t=i/FPS
    if t<CUT-1e-6:
        im=ld(f'A/{1+i:03d}.jpg');hf=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA);o=grade(cam(im,cA,t,hf))
        o=o*(1+.45*(1-smo(t/.9)))
        # o fogo engole o quadro logo antes do corte
        k=smo((t-(CUT-.17))/.17);o=np.clip(o*(1+.12*k),0,1)
    elif t<C2-1e-6:
        j=int(round((t-CUT)*FPS));im=ld(f'B/{1+j:03d}.jpg');hf=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA)
        g=grade(cam(im,cB,t,hf));o=g
        z=np.load('rast.npz');s,cx,cy,X,Y=cB(t);M=z['T'][j]
        A=np.float32([[s*2,0,X-s*cx],[0,s*2,Y-s*cy]])
        mm=cv2.warpAffine(z['m'].astype(np.float32),(A@np.vstack([M,[0,0,1]])).astype(np.float32),(W,H));mm=cv2.GaussianBlur(mm,(0,0),2)
        fogo=smo((g[...,0]-.42)/.4)*(1-mm)
        q=cv2.resize(fogo,(108,192),interpolation=cv2.INTER_AREA);luz=cv2.resize(cv2.GaussianBlur(q,(0,0),22),(W,H));base=float(q[60:130].mean())
        yy=np.arange(H,dtype=np.float32)[:,None]
        for L,hit,dy,c in((LF,FO,70,450),(LT,TE,70,450),(LS,SO,430,860)):
            a=entra(L,t,hit,dy,c)
            if a is None: continue
            q2=np.clip((yy-330)/(YB-330),0,1)**2;calor=np.exp(-max(0,t-hit)*5)
            col=np.float32([1,.93,.84])*(1-q2[...,None])+np.float32([1,.42,.11])*q2[...,None]
            lum=.80-.20*q2+.07*np.sin(t*31)*q2*.6+base*1.1+luz*1.6+.35*calor
            lum=lum*(1+.055*TX)
            C=np.clip(col*lum[...,None],0,1.3);C=C*(1-.35*calor)+C*np.float32([1,.72,.42])*.35*calor
            al=(np.clip(a,0,1)*(1-mm)*(1-.9*fogo))[...,None]
            hl=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(108,192),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))
            o=o+(hl*(1-mm)*(.13+.25*calor))[...,None]*np.float32([1,.36,.1])*.9+(hl*mm*.55)[...,None]*g*np.float32([1,.5,.25])
            o=o*(1-al)+C*al
        k=1-smo((t-CUT)/.30)
        if k>0: # o fogo do clipe anterior ainda queima por cima e abre
            fa=ld(f'A/{min(76,61+j):03d}.jpg');b=grade(warp(fa,cv2.resize(fa,(1920,1080)),1.0+.5*(t-CUT),2130,1230,540,1120-500*(t-CUT)))
            kf=chama(b,1-k);o=o*(1-kf)+b*kf*np.concatenate([np.ones_like(kf),.45+.55*kf,.15+.85*kf],2)
    else:
        j=int(round((t-C2)*FPS));im=ld(f'B/{78+j:03d}.jpg');hf=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA);o=grade(cam(im,cC,t,hf))
        r=(FIM-t)
        if r<.34: # o fogo sobe de novo e fecha o teste
            i2=int(np.clip(60-r*30,38,60));fa=ld(f'A/{i2:03d}.jpg');b=grade(warp(fa,fa[::2,::2],1.0,2130,1230,540,1120));k=smo((.34-r)/.26)
            kf=chama(b,.34+.7*(1-k));o=o*(1-kf)+b*kf*np.concatenate([np.ones_like(kf),.45+.55*kf,.15+.85*kf],2)
    # tremor so no golpe do SOM
    if 0<=t-SO<.3:
        d=(t-SO);A=11*np.exp(-d*13);o=cv2.warpAffine(np.float32(o),np.float32([[1.012,0,-6.5+A*np.sin(d*95)],[0,1.012,-11.5+A*np.cos(d*80)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    if t>=C2 and 0<=t-C2<.12: o=o*(1+.5*(1-(t-C2)/.12))
    r=np.random.default_rng(i);o=np.float32(o)+cv2.GaussianBlur(r.normal(0,.022,(H,W)).astype(np.float32),(0,0),.7)[...,None]
    return (np.clip(o,0,1)*255+.5).astype('uint8')
if __name__=='__main__':
    import os;os.makedirs('q',exist_ok=True)
    if sys.argv[1]=='r': rastreia()
    else:
        ids=range(int(sys.argv[1]),N,int(sys.argv[2])) if len(sys.argv)==3 else [int(x) for x in sys.argv[3:]]
        for i in ids: cv2.imwrite(f'q/{i:04d}.png',quadro(i)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
