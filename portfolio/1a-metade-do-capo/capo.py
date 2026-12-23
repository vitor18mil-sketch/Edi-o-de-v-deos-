# capô: metade fosca (simulada) x metade espelho (filmagem), fita colada no meio e descolando em 3D
from base import *
_c=None
def prep():
    global _c
    if _c:return _c
    if __import__('os').path.exists('pr/capo/c.npz'):
        z=np.load('pr/capo/c.npz');_c=tuple(z[k].astype('f4') for k in 'abSepl');return _c
    a=np.float32(cv2.imread('pr/capo/150.png'))/255                     # 3840x2160
    y=a@np.float32([.114,.587,.299]);h,w=y.shape
    luz=np.clip((y-.55)/.35,0,1).astype('f4')
    # lado fosco: reflexo espalhado, preto levantado, risco circular aceso perto da luz
    b=G(a,34)*.62+G(a,90)*.55;b=b*.95+np.float32([.060,.056,.058]);mancha=cv2.resize(ruido(h//24,w//24,3,5),(w,h));b*=(1+.55*mancha*3)[...,None].clip(.72,1.35)
    esp=np.clip(G(luz,40)*3.2+G(luz,120)*2.4,0,1.3)
    r=np.random.default_rng(11);S=np.zeros((h,w),'f4');lp=np.argwhere(luz[::8,::8]>.6)*8
    for cam in range(4):                                                       # riscos finos, concêntricos em volta da luz
        t=np.zeros((h,w),'uint8')
        for _ in range(11000):
            cy,cx=lp[r.integers(len(lp))];ra=abs(r.normal(0,230))+30;a0=r.uniform(0,360);cv2.ellipse(t,(int(cx+r.normal(0,30)),int(cy+r.normal(0,30))),(int(ra),int(ra*r.uniform(.75,1.))),r.uniform(-30,30),a0,a0+min(40,r.uniform(20,110)/ra*57),int(r.uniform(25,190)*r.random()+15),1,cv2.LINE_AA)
        S+=np.float32(t)/255*.42
    S=G(S,.6)*1.5
    po=(r.random((h,w))>.99985).astype('f4');po=G(po,1.1)*4
    _c=(a,b,S,esp,po,luz);np.savez('pr/capo/c.npz',**dict(zip('abSepl',[x.astype('f2') for x in _c])));return _c
# fita na coordenada do capô (2x): eixo de cima p/ baixo e largura em perspectiva
EIXO=np.float32([[1780,90],[1690,700],[1545,1450],[1360,2330]]);LG=(66,118)      # meia largura em cima / embaixo
def eixo(s):
    k=np.clip(s,0,1)*3;i=min(int(k),2);f=k-i;P=np.vstack([2*EIXO[:1]-EIXO[1:2],EIXO,2*EIXO[-1:]-EIXO[-2:-1]]);p0,p1,p2,p3=P[i:i+4]
    return .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3)
NS=260;SS=np.linspace(-.03,1.0,NS);PT=np.array([eixo(s)+(EIXO[1]-EIXO[0])*0 if s>=0 else eixo(0)+(EIXO[0]-EIXO[1])*(-s*3) for s in SS],'f4')
TG=np.gradient(PT,axis=0);TG/=np.linalg.norm(TG,axis=1,keepdims=True);NM=np.stack([-TG[:,1],TG[:,0]],1);LW=np.interp(SS,[0,1],LG).astype('f4')
CP=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]
_t=None
def textura():
    global _t
    if _t is None:
        f=fita(CP[-1]/2,110,77,rasgo=1);_t=f                                    # comprimento ao longo do eixo x da textura
    return _t
def malha(img,P3,verso,al=1.,dst=1.):
    """desenha a fita como tira de quadriláteros; P3: (NS,2 bordas,2) na imagem; verso: sombreamento por fatia (neg = lado da cola)"""
    tx=textura();th,tw=tx.shape[:2];h,w=img.shape[:2]
    for i in range(NS-1):
        q=np.float32([P3[i,0],P3[i,1],P3[i+1,1],P3[i+1,0]])
        x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2;x0c,y0c=max(0,x0),max(0,y0);x1c,y1c=min(w,x1),min(h,y1)
        if x1c-x0c<2 or y1c-y0c<2:continue
        u0,u1=i/(NS-1)*(tw-1),(i+1)/(NS-1)*(tw-1);src=np.float32([[u0,th-1],[u0,0],[u1+1.2,0],[u1+1.2,th-1]])
        try:M=cv2.getPerspectiveTransform(src,q-np.float32([x0c,y0c]))
        except Exception:continue
        s=cv2.warpPerspective(tx,M,(x1c-x0c,y1c-y0c),flags=1,borderMode=0)
        m=np.zeros((y1c-y0c,x1c-x0c),'uint8');cv2.fillConvexPoly(m,np.round((q-np.float32([x0c,y0c]))*16).astype(int),255,cv2.LINE_AA,4);m=np.float32(m)[...,None]/255
        k=verso[i];a=s[...,3:]*m*al
        if k>=0:c=s[...,:3]*m*k
        else:c=(np.float32([.93,.72,.80])*.80*(-k)*s[...,3:]*.75+s[...,:3]*.25*(-k))*m
        r=img[y0c:y1c,x0c:x1c];img[y0c:y1c,x0c:x1c]=r*(1-a)+c*al
    return img
def chapada():return np.stack([PT-NM*LW[:,None],PT+NM*LW[:,None]],1)
def enrolada(frente,R=150.):
    """a fita solta de baixo para cima; frente = comprimento já solto. Devolve malha 3D projetada e sombra"""
    tot=CP[-1];L=tot-frente;P=chapada();k=np.ones(NS,'f4');z=np.zeros(NS,'f4')
    i0=np.searchsorted(CP,max(L,0))
    for i in range(NS):
        d=CP[i]-L
        if d<=0:continue
        an=d/R
        if an<np.pi*.86:s_,zz,inc=R*np.sin(an),R*(1-np.cos(an)),an
        else:
            a=np.pi*.86;r=d-R*a;s_=R*np.sin(a)+np.cos(a)*r;zz=R*(1-np.cos(a))+np.sin(a)*r+.00022*r*r;inc=a
        base=np.array([np.interp(L+s_,CP,PT[:,0]),np.interp(L+s_,CP,PT[:,1])]) if L+s_>0 else PT[0]+TG[0]*(L+s_)
        lw=np.interp(L+s_,CP,LW)*(1+zz/2600);n=NM[min(max(np.searchsorted(CP,L+s_),0),NS-1)]
        base=base+np.float32([.30,-.62])*zz                                           # altura sobe na tela
        P[i]=[base-n*lw,base+n*lw];z[i]=zz;c=np.cos(inc);k[i]=(.62+.38*max(0,np.cos(inc-.5))) if inc<np.pi*.5 else -(.62+.38*abs(np.cos(inc)))
    return P,k,z,i0
def cena(tela,luzx=.5,frente=None,limpa=0.,solta=0.,sem_fita=False,parx=0.):
    """tela: 3x3 capô->tela (superfície). luzx: posição da luz varrendo. limpa 0..1: brilho avançando no lado fosco. parx: reflexo anda diferente da superfície"""
    a,b,S,esp,po,luz=prep();h,w=a.shape[:2]
    X=np.float32([[1,0,parx],[0,1,parx*.25],[0,0,1]]);wp=lambda i,M,f=cv2.INTER_AREA:cv2.warpPerspective(i,M.astype('f4'),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    A=wp(a,tela@X);Bz=wp(b,tela@X);E=wp(esp,tela@X);Sr=wp(S,tela);Po=wp(po,tela)
    gx=np.arange(W,dtype='f4')[None]/W;gy=np.arange(H,dtype='f4')[:,None]/H;v=np.exp(-((gx+.35*gy-luzx)/.20)**2)
    Bz=Bz*(1+.35*v[...,None])+((Sr*(.05+.85*E+.6*v*(.2+E))*.60+Po*.22)[...,None])*np.float32([1.03,.98,1.0])
    A=A*(1+.30*v[...,None])+v[...,None]*.018
    # máscara do lado fosco (esquerda da fita)
    pt=cv2.perspectiveTransform(np.vstack([PT[:1]-TG[:1]*900,PT,PT[-1:]+TG[-1:]*600])[None],tela.astype('f4'))[0];pol=np.vstack([[-4000,pt[0,1]],pt,[-4000,pt[-1,1]]]).astype('f4')
    m=np.zeros((H,W),'uint8');cv2.fillPoly(m,[np.round(np.clip(pol,-9000,9000)*8).astype(int)],255,cv2.LINE_AA,3);m=G(np.float32(m)/255,1.1)
    bri=0
    if limpa>0:
        fr=1.25-1.65*limpa;d=(gx+.22*gy)-fr;l=np.clip(d/.035+.5,0,1);m=m*(1-l);bri=np.exp(-(d/.035)**2)*np.float32(limpa<1)*(m*0+1)
    o=A*(1-m[...,None])+Bz*m[...,None]
    if limpa>0:o=o+(np.exp(-(d/.010)**2)*.8*np.float32(limpa<1)*np.clip((pt[:,0].max()/W-gx)/.14,0,1)*min(1.,limpa/.14))[...,None]+(bri*.40*(np.clip((pt[:,0].max()/W-gx)/.14,0,1)*min(1.,limpa/.14)))[...,None]*np.float32([1.15,.75,.95])
    if sem_fita:return o,pt
    # fita: desenha na tela
    pr=lambda P:cv2.perspectiveTransform(P.reshape(1,-1,2).astype('f4'),tela.astype('f4'))[0].reshape(-1,2,2)
    if frente is None:P=chapada();k=np.ones(NS,'f4');z=None
    else:P,k,z,i0=enrolada(frente)
    if solta>0:P=P+np.float32([900,-5200])*ent(solta)
    P2=pr(P)
    sm=np.zeros((H,W),'f4')
    off=np.float32([7,9]) if z is None else np.stack([10+z*.42,12+z*.50],1)[:,None].astype('f4')
    Q=np.clip(P2+off,-9000,9000)
    for i in range(0,NS-1,2):
        j=min(i+2,NS-1);cv2.fillConvexPoly(sm,np.round(np.float32([Q[i,0],Q[i,1],Q[j,1],Q[j,0]])).astype(int),1.)
    sm=G(sm,9 if z is None else 20)*(.60 if z is None else .52);o=o*(1-sm[...,None]*(1-.0*solta))
    g=np.clip(.86+.22*np.interp(P2[:,:,1].mean(1)/H*.35+P2[:,:,0].mean(1)/W-luzx,[-.3,0,.3],[0,1,0]),.8,1.15)
    return malha(o,P2,k*g),pt
def janela(cx,cy,z,rot=0,keyst=0.):
    """capô(2x) -> tela: centro (cx,cy) no meio da tela, z=escala, leve perspectiva"""
    T=np.float32([[1,0,-cx],[0,1,-cy],[0,0,1]]);c,s=np.cos(np.radians(rot)),np.sin(np.radians(rot));R=np.float32([[c*z,-s*z,0],[s*z,c*z,0],[0,keyst*1e-4,1]]);return np.float32([[1,0,W/2],[0,1,H/2],[0,0,1]])@R@T
