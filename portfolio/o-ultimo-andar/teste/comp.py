import cv2,numpy as np,sys,os,subprocess,glob
from functools import lru_cache
from mundo import mundo,sm,eo,WW,WH
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;E=1.55
yy,xx=np.mgrid[0:H,0:W].astype('f4')
out=lambda x:np.clip(1-np.exp(-np.maximum(x,0)*E),0,1)**(1/2.2)*255
inv=lambda v:-np.log(1-np.clip(v,0,.985)**2.2)/E
_n=lambda f:np.load(f)
LUZ=_n('b/luz.npy');PORTA=_n('b/porta.npy')            # 1350x2400, BGR linear
KB=np.load('b/K.npy',mmap_mode=None) if os.path.exists('b/K.npy') else None   # (3,h*w,45)
KS=(1152,648);NX,NZ=5,9
CX,CY=540.,1027.;OX,OY0,OY1=305.,640.5,1656.;DX=310.   # vao da porta e folhas em pixels
def aberto(n):
    '''0 fechada, 1 aberta; e mundo que esta do outro lado'''
    for m,a,b,c,d in ROT:
        if a<=n<d:
            v=eo((n-a)/(b-a))
            if n>=c:v=1-sm(c,d-1,n)**1.15
            return m,float(v),n-a
    return None,0.,0
#        mundo  abre  aberta fecha fechada
ROT=[('lava',118,131,164,176),('show',178,183,187,192),('onda',193,198,202,207),('neve',208,221,255,266),('ceu',268,282,318,330)]
FIM=372
def cam(n):
    z=1.0;tx=ty=0.
    if n<120:z=1.0+.02*sm(60,118,n)+.55*np.exp(-max(n-70,0)/2.6)
    k=[('lava',118,176),('neve',208,266),('ceu',268,330)]
    for m,a,b in k:
        if a<=n<b:z=1.02+(.30 if m!='ceu' else .42)*sm(a+4,b-14,n)*(1-sm(b-13,b,n)) if m!='ceu' else 1.02+.40*sm(a+4,b-2,n)*(1-sm(b-12,b+4,n))
    if 331<=n:z=1.02+.0*n
    mov=60<=n<118 or 176<=n<208 or 266<=n<268 or n>=330
    if mov:tx+=1.1*np.sin(n*2.3)+.7*np.sin(n*5.1);ty+=1.3*np.sin(n*3.7)
    for a in(118,178,193,208,268):
        if n>=a:ty+=9*np.exp(-(n-a)/3.2)*np.cos((n-a)*1.5)*(1 if a in(118,208,268) else .5)
    if 124<=n<176:tx+=1.6*np.sin(n*4.1);ty+=1.8*np.sin(n*3.1)
    return z,tx,ty
def mzoom(z,tx,ty,s=1.):   # imagem renderizada na escala s -> tela
    return np.float32([[z/s,0,540*(1-z)+tx],[0,z/s,1120*(1-z)+ty]])
W_=lambda a,M,fl=1,b=1:cv2.warpAffine(a,M,(W,H),flags=fl,borderMode=b)
@lru_cache(4)
def _coef(n):
    m,a,k=aberto(n)
    q=inv(mundo(m,k)).astype('f4');q=q*GAN[m]
    x=np.arange(WW)-WW/2+.5;q=q*(np.abs(x)<a*WW/2+1)[None,:,None]
    b=cv2.GaussianBlur(cv2.resize(q,(NX*8,NZ*8),interpolation=cv2.INTER_AREA),(0,0),3.4);c=cv2.resize(b,(NX,NZ),interpolation=cv2.INTER_AREA)[::-1]   # linha 0 = chao
    return c.reshape(-1,3)
AR=dict(lava=.07,neve=.045,ceu=.09,show=.14,onda=.12)
GAN=dict(lava=1.5,neve=.62,ceu=1.0,show=1.6,onda=.9)
def luz_mundo(n):
    c=_coef(n);r=np.stack([KB[i]@c[:,i] for i in range(3)],-1).reshape(*KS,3);return r/6.*2.3
FD=ImageFont.truetype('fo/Antonio.ttf',60);FD.set_variation_by_axes([600])
def visor(n):
    t,seta=andar(n);p=Image.new('L',(170,78));d=ImageDraw.Draw(p);d.text((104 if seta else 85,38),t,font=FD,fill=255,anchor='mm');a=np.array(p).astype('f4')/255;b=np.zeros_like(a)
    if seta:
        f=(n*.09)%1;o=int(8*(1-f));pts=np.array([(26,52),(42,30),(58,52)]);cv2.polylines(b,[(pts-[0,6-o])*8],False,1.,7,cv2.LINE_AA,3)
    return a,b
def andar(n):
    if n<112:return str(int(1+11*sm(70,114,n))),True
    if n<176:return '12',False
    if n<192:return '33',n<178
    if n<207:return '56',n<193
    if n<266:return '88',n<208
    if n<332:return '142',n<268
    return '142' if n<336 else '?',True
rg=np.random.default_rng(5)
# particulas que entram na cabine: x,y (m), profundidade, velocidade
BR=[dict(t=rg.uniform(120,166),x=rg.uniform(-.5,.5),y=rg.uniform(.2,1.7),v=rg.uniform(.05,.13),dx=rg.normal(0,.022),dy=rg.uniform(.004,.038),r=rg.uniform(1.6,4.6),f=rg.uniform(0,6),l=rg.uniform(14,34)) for _ in range(150)]
NV=[dict(t=rg.uniform(204,258),x=rg.uniform(-.55,.55),y=rg.uniform(.3,2.0),v=rg.uniform(.035,.085),dx=rg.normal(0,.010),dy=rg.uniform(-.018,.004),r=rg.uniform(2.,5.5),f=rg.uniform(0,6),l=rg.uniform(28,60)) for _ in range(420)]
def parts(im,n,z,tx,ty):
    L=np.zeros((H,W,3),'f4');S1=np.zeros_like(L);S2=np.zeros_like(L)
    def pos(p,k):
        d=2.72-p['v']*k
        if d<.25:return None
        g=.0011*k*k if p in BR else .00012*k*k;X=p['x']+p['dx']*k+.012*np.sin(k*.35+p['f']);Y=p['y']+p['dy']*k-g;s=500*2.72/d;return 540+X*s,1027-(Y-1.3)*s,s/500
    for lst,kind in((BR,0),(NV,1)):
        for p in lst:
            k=n-p['t']
            if not 0<k<p['l']:continue
            h_=.30 if kind==0 else .13;a,b=pos(p,k-h_),pos(p,k+h_)
            if a is None or b is None:continue
            c=(1-sm(p['l']*.6,p['l'],k))*sm(0,3,k);r=p['r']*(a[2]**.85)
            q=lambda e:(int(((e[0]-540)*z+540+tx)*16),int(((e[1]-1120)*z+1120+ty)*16))
            if kind==0:
                r=min(r*.42,5.);fl=.65+.35*np.sin(k*1.9+p['f']);col=np.array([.08,.50,2.6])*c*fl*1.7;A,B=np.array(q(a)),np.array(q(b))
                for f_,w_ in((0.,.5),(.35,.8),(.7,1.)):cv2.line(L,tuple(int(v) for v in A+(B-A)*f_),q(b),tuple(map(float,col*w_)),max(1,int(round(r*w_))),cv2.LINE_AA,4)
            else:
                r=r*.62;col=np.array([.74,.71,.68])*c*(.95 if r<5 else .95*(5/r)**1.3);D=S1 if r<5 else S2
                cv2.line(D,q(a),q(b),tuple(map(float,col)),max(1,int(round(r*1.5))),cv2.LINE_AA,4)
    if S1.max()>0 or S2.max()>0:im=im+cv2.GaussianBlur(S1,(0,0),1.1)+cv2.GaussianBlur(S2,(0,0),4.2)
    if L.max()<=0:return im
    return im+L+cv2.resize(cv2.GaussianBlur(cv2.resize(L,(270,480),interpolation=3),(0,0),3.5),(W,H))*1.5
def _fbm(seed,N=512):
    g=np.random.default_rng(seed);r=np.zeros((N,N),'f4')
    for o,(k,w) in enumerate(((4,1.),(8,.55),(16,.32),(32,.18),(64,.09))):
        q=g.normal(0,1,(k,k)).astype('f4');q=np.tile(q,(3,3));q=cv2.resize(q,(N*3,N*3),interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N];r+=q*w
    r=(r-r.min())/(r.max()-r.min());return r
FB1,FB2=_fbm(3),_fbm(9)
def nevoa(im,n,z,cor):
    if not 270<n<368:return im
    k=n-270;hz=1027.;o=np.zeros((H,W),'f4')
    for h0,am,sd in((.05,.55,0),(.20,.42,1),(.38,.28,2)):      # tres laminas de nevoa acima do piso
        d=500*2.72*(1.30-h0)*z/np.maximum((yy-1120)/1.+1120-hz,30);X=(xx-540)*d/(500*2.72*z);Z=2.72-d      # metros
        fr=k*.075;mz=np.clip((fr-(2.72-d))/.7,0,1)*np.clip((3.2-d)/.45,0,1)
        u=((X*.33+.5+.012*np.sin(k*.05+sd))*512).astype('f4');v=((d*.30+k*.0065+sd*.31)*512).astype('f4');w1=cv2.remap(FB1,u%511,v%511,1,borderMode=cv2.BORDER_WRAP);w2=cv2.remap(FB2,((u*1.7+w1*120+k*.9)%511).astype('f4'),((v*1.6+w1*90)%511).astype('f4'),1,borderMode=cv2.BORDER_WRAP)
        o+=np.clip(w1*.6+w2*.6-.42,0,1)*2.2*am*mz*(yy>1330)
    o=cv2.GaussianBlur(o*np.clip((yy-1330)/330,0,1)**.8,(0,0),6)*(1-sm(332,362,n)*.75);o=np.clip(o,0,.9)[...,None];lu_=1. if n<322 else 1-.86*float(sm(322,334,n))
    return im*(1-o*.75)+cor*o*.95*lu_
# ---------- botoeira
BO=[_n(f'b/bot{i}.npy') if os.path.exists(f'b/bot{i}.npy') else None for i in(0,1)]
def botao(n):
    ap=n>=27;u=eo((n+4)/40);z=1.0+.10*u+(1.1*((max(n-34,0))/8.)**2.4);k=n-27;y=(7*np.exp(-k/2.2)*np.cos(k*1.7) if k>=0 else 0);x=BO[1 if ap else 0]
    M=np.float32([[z/1.15,0,540-(540)*z],[0,z/1.15,(960)-(960 if n<34 else 960)*z+y]])
    r=0;v=.0 if n<34 else (z-1)*.10
    for j in range(1 if n<34 else 10):
        zz=z*(1+((j+.5)/10-.5)*v) if n>=34 else z;M=np.float32([[zz/1.15,0,540-540*zz],[0,zz/1.15,935-935*zz+y]]);r=r+W_(x,M,1 if n<34 else 1)
    r=r/(1 if n<34 else 10);p=1+(.12*np.sin(n*.42) if not ap else .9*np.exp(-k/4.));return r*(1 if not ap else 1.0)
CORTE=42;PULA=30;VF=FIM-PULA
def quadro(v):
    if v<CORTE:n=v;x=botao(v);im=out(x)
    else:
        n=v+PULA
        z,tx,ty=cam(n);M=mzoom(z,tx,ty,1.15);m,a,k=aberto(n);mov=60<=n<118 or 176<=n<208 or 266<=n<268 or n>=330
        g=1.
        if mov:g=.80+.20*np.sin(n*.9)*np.sin(n*.37)
        if m:g=1-.72*a if m!='show' else 1-.4*a
        if n in(177,192,207):g*=.45
        if n>=331:g*=1-.97*sm(332,338,n)*(1 if n not in(335,) else .3)
        lz=W_(LUZ,M)*g;pt=W_(PORTA,M)*g
        X0=540+(-OX)*z+tx;X1=540+OX*z+tx;Y0=1120+(OY0-1120)*z+ty;Y1=1120+(OY1-1120)*z+ty
        V=(np.clip(xx-X0+.5,0,1)*np.clip(X1-xx+.5,0,1)*np.clip(yy-Y0+.5,0,1)*np.clip(Y1-yy+.5,0,1))[...,None]
        x=lz
        if m:
            x=x+cv2.warpAffine(luz_mundo(n).astype('f4'),mzoom(z,tx,ty,.6),(W,H),flags=cv2.INTER_CUBIC,borderMode=1)
            q=mundo(m,k).astype('f4');zz=1+(z-1)*.62;s=(X1-X0)/WW*zz/z*1.0;s=max(s,(X1-X0)/WW);cxx=(X0+X1)/2;cyy=(Y0+Y1)/2;w=W_(q,np.float32([[s,0,cxx-WW/2*s],[0,s,cyy-WH/2*s]]),cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA);w=inv(w)
            x=x*(1-V)+w*V;hb=cv2.resize(cv2.GaussianBlur(cv2.resize(w*V*float(a),(270,480),interpolation=3),(0,0),26),(W,H));x=x+hb*AR[m]
        else:
            x=x*(1-V)
            if mov and n<331:   # luz dos andares passando pela fresta
                v=(yy*.0011+n*.31)%1;fr=np.exp(-((xx-540-tx)/(1.7*z))**2)*(.25+1.6*np.clip(np.sin(v*6.283),0,1)**3);x=x+(fr[...,None]*np.float32([.8,.9,1.])*2.2)*V
        if a<1:   # folhas da porta
            d=DX*a*z;fo=0;al=0
            for sg in(-1,1):
                T=np.float32([[1,0,sg*d],[0,1,0]]);q=cv2.warpAffine(pt,T,(W,H),flags=1,borderMode=1);bx=540+tx+sg*d
                mk=np.clip((bx-xx)*(1 if sg<0 else -1)+.5-.6*z,0,1)*(V[...,0]);x=x*(1-mk[...,None])+q*mk[...,None]
                if m and a>.01:   # fio de luz do mundo na quina da folha
                    e=np.exp(-np.maximum((bx-xx)*(1 if sg<0 else -1),0)/(5*z))*mk;c=_coef(n).max(0);x=x+e[...,None]*c*.55
        if n>=344:
            f=float(sm(344,371,n));lg=(1.2+5.5*f)*z;dx=np.abs(xx-540-tx);fr=(1/(1+np.exp((dx-lg)/1.1)))*V[...,0];x=x+fr[...,None]*np.float32([5.,1.6,2.6])*f*(.9+.1*np.sin(n*2.1));x=x+(np.exp(-dx/(60*z))*np.exp(-((yy-1150)/620)**2)*f*.16)[...,None]*np.float32([1.,.05,.30]);ch=np.clip((yy-Y1)/500,0,1)*(yy>Y1);x=x+(np.exp(-(dx/((14+70*ch)*z))**2)*np.exp(-ch*2.6)*(yy>Y1)*f*.5)[...,None]*np.float32([1.,.10,.34])
        # visor, botao proibido
        va,vb=visor(n);vm=np.zeros((H,W),'f4');vv=np.zeros((H,W),'f4');MV=np.float32([[z,0,(540-85-540)*z+540+tx],[0,z,(538-39-1120)*z+1120+ty]]);vm=cv2.warpAffine(va,MV,(W,H),flags=1);vv=cv2.warpAffine(vb,MV,(W,H),flags=1)
        ap=1. if n<332 or n>=336 else .2;gl=lambda u,s:cv2.resize(cv2.GaussianBlur(cv2.resize(u,(270,480),interpolation=3),(0,0),s),(W,H))
        BL=np.float32([1.,.93,.90]);RO=np.float32([2.6,.18,.62]);x=x+((vm*1.7+gl(vm,3)*.5)[...,None]*BL+(vv*1.5+gl(vv,3)*1.2)[...,None]*RO)*ap
        bx,by=(922-540)*z+540+tx,(890-1120)*z+1120+ty;rr=np.hypot(xx-bx,yy-by);pul=1. if n<331 else 1.3+.7*np.sin((n-331)*.6);x=x+((np.exp(-((rr-15*z)/(2.2*z))**2)*1.6+np.exp(-(rr/(46*z))**2)*.22)*pul)[...,None]*RO
        x=nevoa(x,n,z,np.float32([.52,.66,.80])*.95);x=parts(x,n,z,tx,ty)
        b=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(x-.9,0),(270,480),interpolation=3),(0,0),9),(W,H));x=x+b*.16
        im=out(x)
    vg=1-.22*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1.3)**1.5;im=im*vg[...,None]
    im=im+cv2.GaussianBlur(np.random.default_rng(n).normal(0,1,(H,W)).astype('f4'),(0,0),.7)[...,None]*2.
    return np.clip(im,0,255).astype('u1')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='v':
        r=[cv2.resize(quadro(int(n)),(432,768),interpolation=3) for n in sys.argv[3:]]
        for q,n in zip(r,sys.argv[3:]):cv2.putText(q,n,(6,24),0,.7,(0,255,255),2)
        cv2.imwrite(f'v_{sys.argv[2]}.png',np.hstack(r))
    if c=='r':
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-threads','2',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(quadro(n).tobytes())
        p.stdin.close();p.wait()
