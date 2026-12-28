import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator as PC
from functools import lru_cache
cv2.setNumThreads(1);W,H=1080,1920;N=234
CAM=np.load('cam.npy')
yy,xx=np.mgrid[0:H,0:W].astype('f4');G=np.array([.07,.72,.21],'f4')
C=lambda b,g,r:np.array([b,g,r],'f4')
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def rew(n,a,b,s0,s1):  # volta rapida, acelera e freia
    t=np.clip((n-a)/(b-a),0,1);return s0+(s1-s0)*(t**3*(t*(6*t-15)+10))
D1=PC([0,8,36,58],[221,233,270,290]);D2=PC([72,80,90,108,130],[222,233,254,270,284]);D3=PC([144,150,162,169],[222,240,270,275]);D4=PC([169,180,234.1],[262,270,297])
def src(n):
    if n<58:return float(D1(n))
    if n<72:return float(rew(n,58,72,290,222))
    if n<130:return float(D2(n))
    if n<144:return float(rew(n,130,144,284,222))
    if n<169:return float(D3(n))
    return float(D4(n))
@lru_cache(12)
def fr(i):return cv2.imread(f'fr/{i}.png')
@lru_cache(12)
def ms(i):
    m=cv2.imread(f'fr/m{i}.png');o=m[...,0].copy()
    c=cv2.warpAffine(COR,CAM[min(max(i,213),300)-213].astype('f4'),(720,1280));c=cv2.resize(c,(360,640))
    if i<240:
        h=cv2.cvtColor(cv2.resize(fr(i),(360,640),interpolation=3),cv2.COLOR_BGR2HSV);k=((h[...,2]>125)&(h[...,1]<52)).astype('u1')*255
        c=cv2.morphologyEx(np.minimum(c,k),cv2.MORPH_OPEN,np.ones((5,5),'u1'));nn,ll,st,_=cv2.connectedComponentsWithStats(c);c=np.zeros_like(c);j=1+st[1:,4].argmax();cv2.fillConvexPoly(c,cv2.convexHull(np.argwhere(ll==j)[:,::-1].astype('i4')),255);o[:250][c[:250]==0]=np.where(cv2.dilate(k,np.ones((3,3),'u1'))[:250][c[:250]==0]>0,o[:250][c[:250]==0],0)
    o=np.maximum(o,c)
    return cv2.GaussianBlur(o,(0,0),1.5)
COR=np.zeros((1280,720),'u1');cv2.fillPoly(COR,[cv2.ellipse2Poly((432,656),(208,68),0,0,360,4)],255);cv2.fillPoly(COR,[np.array([(228,660),(636,660),(600,820),(560,880),(515,925),(470,950),(400,950),(340,930),(300,890),(256,820)])],255)
@lru_cache(6)
def flx(i):
    a,b=[cv2.cvtColor(cv2.resize(fr(k),(360,640),interpolation=3),6) for k in(i,i+1)]
    d=cv2.DISOpticalFlow_create(2);return d.calc(a,b,None),d.calc(b,a,None)
gy,gx=np.mgrid[0:2560,0:1440].astype('f4')
def quadro(s,A):
    """quadro fracionario s, ja enquadrado por A (saida<-1440x2560)"""
    i=int(np.floor(s));f=s-i;Ai=cv2.invertAffineTransform(A)

    mx=(Ai[0,0]*xx+Ai[0,2]).astype('f4');my=(Ai[1,1]*yy+Ai[1,2]).astype('f4');aa=1/A[0,0]
    def pega(k,q,u):
        if u is None:return cv2.remap(q,mx,my,cv2.INTER_LANCZOS4 if aa<=1.05 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        fx=cv2.remap(u,mx/4,my/4,1,borderMode=1)*4;return cv2.remap(q,mx+fx[...,0],my+fx[...,1],cv2.INTER_CUBIC,borderMode=1)
    def pre(k):return cv2.GaussianBlur(fr(k),(0,0),.38*aa) if aa>1.1 else fr(k)
    if f<.04:return pega(i,pre(i),None).astype('f4')
    if f>.96:return pega(i,pre(i+1),None).astype('f4')
    a,b=flx(i);return pega(i,pre(i),(b*f).astype("f4")).astype('f4')*(1-f)+pega(i,pre(i+1),(a*(1-f)).astype("f4")).astype('f4')*f
def masc(s,A):
    B=A.copy();B[:,:2]*=4;return cv2.warpAffine(ms(int(round(s))),B,(W,H),borderMode=1).astype('f4')/255
def xic(s):
    A=CAM[int(np.clip(round(s),213,300))-213];p=A@np.array([432,583,1.]);q=A@np.array([432,780,1.]);return p*1.5,q*1.5   # borda e centro, em 1080
def rad(cx,cy,rx,ry,p=1.):return np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**p)
def out(x):
    x=np.maximum(x,0);x=np.where(x>.7,.7+.3*np.tanh((x-.7)/.3),x);return np.clip(x,0,1)**(1/2.2)*255
def sat(x,k):y=(x@G)[...,None];return np.maximum(y+(x-y)*k,0)
F=dict(ser='../bm/fo/instrument-serif-400-normal.ttf',fin='../bm/fo/inter-tight-400-normal.ttf',bar='fo/BarlowCondensed-SemiBoldItalic.ttf')
@lru_cache(40)
def letra(t,f,tam,an='mm'):
    ft=ImageFont.truetype(F[f],tam);p=Image.new('L',(W,int(tam*1.8)));ImageDraw.Draw(p).text((540 if an=='mm' else 20,tam*.9),t,font=ft,fill=255,anchor=an);return np.array(p).astype('f4')/255
def poe(im,m,y,cor,a=1.,x=0,k=None,som=.0,z=1.):
    h=m.shape[0];T=np.float32([[z,0,540*(1-z)+x],[0,z,y-h/2*z]]);M=cv2.warpAffine(m,T,(W,H),flags=1)
    if k is not None:M=M*k
    if som:
        S=cv2.GaussianBlur(M,(0,0),16);im=im*(1-np.clip(S*som,0,.6)*a)[...,None]
    return im*(1-M*a)[...,None]+np.array(cor,'f4')*(M*a)[...,None]
def barra(im,pts,cor,a=1.):
    if a<=0:return im
    m=np.zeros((H,W),'u1');cv2.fillPoly(m,[(np.array(pts)*16).astype(int)],255,cv2.LINE_AA,4);m=m[...,None]/255.*a;return im*(1-m)+np.array(cor,'f4')*m
# ---- mundos (L linear)
def suspense(L,lo,c,n):
    fecha=1-.22*sm(100,132,n)
    ma=np.clip(lo+.9*rad(c[0]-300,c[1]-20,230,250,1.6),0,1);su=cv2.GaussianBlur(ma,(0,0),7)
    cx,cy=c[0]-300,c[1]*.8+1130*.2-0
    l=rad(cx,cy,350*fecha,350*fecha,.9)+.55*rad(330,1330,330,230)
    return sat(L,.72)*(C(1.,.98,.9)*(.012+1.25*(l*su)[...,None]+.03*rad(500,560,520,520)[...,None]+.35*((1-su)*rad(420,1560,420,150))[...,None]))
def esporte(L,lo,c,n):
    x=sat(L,1.3)*C(1.05,.985,1.0);x=np.maximum(x,1e-6)**1.18*1.42
    es=.74*(1-np.clip(lo+rad(c[0]-300,c[1],280,280,1.6),0,1))*(1-rad(540,c[1]*.5+500,640,640))*(yy<1000);es=cv2.GaussianBlur(es.astype('f4'),(0,0),30);x=x*(1-es)[...,None]*(1+es[...,None]*C(.22,.02,-.16))
    ac=1+.32*np.exp(-max(n-144,0)/3.2)*(n>=143)
    return x*ac
rng=None
def cam(n,c):
    z=1.;fx,fy=620,1130;dy=0
    if 72<=n<144:z=1+.10*sm(74,136,n)*(1-sm(130,144,n))
    if n<72:z=1+.012*n/72*(1-sm(58,72,n))
    if 144<=n<169:
        k=n-162;z=1.02+.03*sm(144,162,n);dy=(9*np.exp(-k/2.4)*np.cos(k*1.9)) if k>=0 else 0
    if n>=169:
        k=n-180;z=1.325-.02*sm(180,234,n);fx,fy=690,1420;dy=(7*np.exp(-k/2.6)*np.cos(k*1.8)) if k>=0 else 0
    s=.75*z;return np.float64([[s,0,fx*(1-z)-(40 if n>=169 else 0)],[0,s,fy*(1-z)+dy]])
def quadroN(n):
    v=abs(src(n+.5)-src(n-.5)) if 0<n<N-1 and n not in(168,169) else 1
    s=src(n);pb,c=xic(s);A=cam(n,c)
    if v>2.2:   # borrao so no movimento rapido
        q=int(min(12,max(6,v*2)));r=0
        for j in range(q):
            m=n+((j+.5)/q-.5)*.55;t=src(m);t=np.clip(t,214,320);r=r+(quadro(t,A)/255)**2.2
        L=(r/q).astype('f4')
    else:L=(np.clip(quadro(s,A),0,255)/255)**2.2
    lo=masc(s,A);c=c*(A[0,0]/.75)+A[:,2];top=pb[1]*(A[0,0]/.75)+A[1,2]
    wS=sm(63,73,n)*(1-sm(138,144,n));wE=sm(138,144,n)
    x=0
    if n<73:x=x+L*1.04*(1-sm(63,73,n))
    if wS>0:x=x+suspense(L,lo,c,n)*wS
    if wE>0:x=x+esporte(L,lo,c,n)*wE
    im=out(x);r=np.random.default_rng(n).normal(0,1,(H,W)).astype('f4');im=im+cv2.GaussianBlur(r,(0,0),.8)[...,None]*(2.2+3*wS)
    if n>=144:
        b=cv2.GaussianBlur(im,(0,0),1.5);im=np.clip(im*1.4-b*.4,0,255)
    # letra revelada pela borda da xicara
    def rev(y0,y1):return np.clip((top-34-yy)/50,0,1)
    if n<72:im=poe(im,letra('Nada acontece nesta cena.','fin',76),372,(255,255,255),1,k=rev(0,0),som=.5)
    if 72<=n<144:
        im=poe(im,letra('Tinha alguma coisa','ser',104),385,(228,228,222),1,k=rev(0,0))
        a=sm(107,113,n);im=poe(im,letra('no café.','ser',104),497,(228,228,222),a,k=rev(0,0)) if a>0 else im
    if n>=144:
        e=1-(1-np.clip((n-144)/9,0,1))**3;dx=-900*(1-e)
        P=lambda p:[(a+dx,b) for a,b in p]
        im=barra(im,P([(80,250),(700,250),(676,340),(56,340)]),(16,14,14));im=barra(im,P([(700,250),(850,250),(826,340),(676,340)]),(245,245,245))
        g='1' if n>=162 else '0'
        k=max(0,1-(n-162)/8) if n>=162 else 0
        if k>0:im=barra(im,P([(296,250),(372,250),(348,340),(272,340)]),(245,245,245),k)
        T=lambda t,x,tam,cor,y:poe(im,letra(t,'bar',tam,'lm'),y,cor,1,x=x-20+dx)
        im=T('XÍCARA',110,66,(255,255,255),296);im=T(g,316,66,((16,)*3 if k>.42 else (255,)*3),296);im=T('x',384,66,(255,255,255),296);im=T('0',446,66,(255,255,255),296);im=T('PIRES',518,66,(255,255,255),296);im=T("89'",735,66,(16,14,14),296)
        if n>=169:
            a=1-(1-np.clip((n-168)/6,0,1))**3;im=barra(im,[(80-300*(1-a),352),(330-300*(1-a),352),(316-300*(1-a),402),(66-300*(1-a),402)],(245,245,245));im=poe(im,letra('REPLAY','bar',42,'lm'),378,(16,14,14),1,x=124-300*(1-a))
        if n>=177:
            t=(n-177)/3;z=1+.14*(1-min(t,1))**2 if t<1 else 1+.02*sm(181,234,n)
            im=poe(im,letra('QUE POUSO!','bar',216),560,(255,255,255),min(1,.35+t*.65),som=.35,z=z)
    return np.clip(im,0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='v':
        S=[]
        for n in map(int,sys.argv[3:]):q=cv2.resize(quadroN(n),(270,480),interpolation=3);cv2.putText(q,str(n),(4,472),0,.5,(0,255,255),1);S.append(q)
        cv2.imwrite(f'v_{sys.argv[2]}.png',np.hstack(S))
    else:
        import subprocess
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(quadroN(n).tobytes())
        p.stdin.close();p.wait()
