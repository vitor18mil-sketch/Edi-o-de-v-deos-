from motor import *
import sys
from concurrent.futures import ProcessPoolExecutor
N=168
_q={}
def Q(n):
    if n not in _q:_q[n]=np.load(f'q/{n}.npy',mmap_mode='r')
    return _q[n]
PU={int(a[0]):a[1:] for a in np.load('q/pupila.npy')} if os.path.exists('q/pupila.npy') else {}
def suave(k):
    v=[PU[j][:2] for j in range(max(26,int(k)-3),min(75,int(k)+4)) if j in PU];return np.mean(v,0)
def eye(k):
    """quadro do olho em tempo fracionado, com fluxo optico entre os dois vizinhos"""
    a=int(k);u=k-a;A=np.array(Q('olho_todo')[a])
    if u<.02:return A
    B=np.array(Q('olho_todo')[min(a+1,75)]);e=.2;pa,pb=[cv2.cvtColor(cv2.resize(x,None,fx=e,fy=e,interpolation=3),6) for x in(A,B)]
    D=cv2.DISOpticalFlow_create(1);f1=D.calc(pa,pb,None);f2=D.calc(pb,pa,None);h,w=A.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype('f4')
    F1=cv2.resize(cv2.GaussianBlur(f1,(0,0),2),(w,h))/e;F2=cv2.resize(cv2.GaussianBlur(f2,(0,0),2),(w,h))/e
    a1=cv2.remap(A,xx-u*F1[...,0],yy-u*F1[...,1],1,borderMode=1);b1=cv2.remap(B,xx-(1-u)*F2[...,0],yy-(1-u)*F2[...,1],1,borderMode=1);return cv2.addWeighted(a1,1-u,b1,u,0)
def enq(im,cx,cy,Rs,yc,n=1,drot=0):
    """Rs: raios da iris nos subquadros"""
    ac=0
    if max(Rs)<553:                       # reduz com filtro antes
        e=max(Rs)/553;im=cv2.resize(im,None,fx=e,fy=e,interpolation=3);cx,cy=cx*e,cy*e;base=max(Rs)
    else:base=553
    for R in Rs:
        s=R/base;ac=ac+cv2.warpAffine(im,np.float32([[s,0,CX-cx*s],[0,s,yc-cy*s]]),(W,H),flags=cv2.INTER_CUBIC if s>1.05 else 1,borderMode=cv2.BORDER_REFLECT_101).astype('f4')
    return np.clip(ac/len(Rs),0,255)
def luz(im,ex,pos,forca,base=.0):
    """a luz roxa varre a pele; fora dela fica quase preto"""
    x=im/255;x=x**1.35;l=(x@np.float32([.114,.587,.299]))[...,None];g=np.exp(-(((XX*.9+YY*.42)-pos)/330)**2)[...,None]
    quente=x*ex;L=l*2.1*g*forca;L=L/(1+.75*L);rox=np.float32([1.42,.30,.60])*L;quente=quente*(1-.55*g*min(1,forca));return np.clip((quente+rox)*255,0,330)
def Rini(f):
    if f<30:return 292+26*ease(f/30)
    u=(f-30)/18;return 318*(1640/318)**(u**2.3)
def ini(f):
    k=14+5.6*f/17 if f<17 else 20+(f-17) if f<=25 else min(28+(f-25)*.45,38)
    im=eye(k);p=suave(max(k,28));ic=np.float32([p[0]+52,p[1]-3]);u=ease(cl((f-30)/17));c=ic*(1-u)+np.float32(p)*u;yc=770+(CY-770)*ease(cl((f-28)/19))
    Rs=[Rini(max(0,f+d)) for d in np.linspace(-.4,.4,1 if f<31 else 9)];x=enq(im,c[0],c[1],Rs,yc)
    ab=ease(cl((f-15)/14));pos=1160-1260*ease(cl((f-3)/37));x=luz(x,.24+.68*ab,pos+350,1.3*(1-.72*ab))
    if f>41:
        z=ease(cl((f-41)/7));d=np.hypot(XX-CX,YY-yc);pu=Rini(f)*.262;x*=(1-z*np.clip((d-pu)/220,0,1)*.55)[...,None]
    # letras: "um segundo" entra em duas batidas e atravessa a camera no mergulho
    zs=Rini(f)/318 if f>30 else 1;al=1-ease(cl((f-40)/6))
    def lt(t,fo,tm,alvo,y0,dx,t0,esp=0):
        nonlocal x
        if f<t0:return
        a=letra(t,fo,tm,esp);s=alvo/a.shape[1];q=f-t0;ent=1+.16*math.exp(-q/2.2) if t0 else 1;m=0;ns=1 if f<32 else 18
        for d in np.linspace(-.4,.4,ns):
            z=(Rini(f+d)/318 if f>30 else 1);m=m+poe(a,CX+dx*z,yc+(y0-770)*z,s*ent*z)
        m=m/ns*al*(min(1,(q+1)/2) if t0 else 1);sb=cv2.GaussianBlur(m,(0,0),26)*.55;x=x*(1-sb[...,None]*(1-m[...,None]));x=x*(1-m[...,None])+np.float32([236,242,246])*m[...,None]
    lt('segundo','mont',230,860,1335,0,12);lt('um','ital',230,300,1180,-262,0)
    return x,yc,(0 if f<36 else .0035*((f-36)/12)**2)
def Rfim(f):
    a=338+250*math.exp(-(f-120)/3.6)-8*(f-120)/48;v=ease(cl((f-146)/22));return a*(1-v)+291.6*v
def fim(f):
    q=f-120
    k=40+q*.55 if f<155 else 3+(f-155) if f<=163 else 11+(f-163)*.75
    im=eye(k);vz=ease(cl((f-150)/17));p=np.float32(suave(k) if f<155 else [989,2087])*(1-vz)+np.float32(suave(28))*vz
    yc=770;c=(p[0]+52,p[1]-3);Rs=[Rfim(max(120,f+d)) for d in np.linspace(-.4,.4,7 if q<9 else 1)];R=Rfim(f);x=enq(im,c[0],c[1],Rs,yc);cru=x.copy()
    dz=ease(cl((f-155)/12));x=luz(x,.86-.62*dz,(300+q*26)*(1-dz)+1512*dz,.42+.88*dz)
    a=min(1,(q+1)/3)*(1-ease(cl((f-146)/9)))
    if a>0:
        te=np.array(Q('terra60')[min(59,q)]).astype('f4');s=R*.985/465;t=cv2.warpAffine(te,np.float32([[s,0,CX-960*s],[0,s,yc-536*s]]),(W,H),flags=cv2.INTER_CUBIC)
        d=np.hypot(XX-CX,YY-yc);m=np.clip((R*.985-d)/16,0,1);tp=yc-R*.60+.10*R*((XX-CX)/R)**2+.05*(XX-CX);m=m*np.clip((YY-tp)/26,0,1)
        som=np.clip((YY-tp)/150,.25,1);hl=np.clip((cru.min(2)-150)/70,0,1);m=(m*a*(1-hl))[...,None]
        x=x*(1-m)+(t*som[...,None]*1.12+x*.16)*m
    def lt(t,fo,tm,alvo,y,xx,t0,gr=0,cor=(236,242,246)):
        nonlocal x
        if f<t0:return
        e=letra(t,fo,tm);
        if gr:e=cv2.dilate(e,cv2.getStructuringElement(2,(gr,gr)))
        s=alvo/e.shape[1];q=f-t0;m=poe(e,xx,y,s*(1+.20*math.exp(-q/1.8))*(1+.0007*q))*min(1,(q+1)/2)*sai;sb=cv2.GaussianBlur(m,(0,0),26)*.6
        x=x*(1-sb[...,None]*(1-m[...,None]));x=x*(1-m[...,None])+np.float32(cor)*m[...,None]
    sai=1-ease(cl((f-162)/5));lt('cabe o','ital',200,310,1142,280,123);lt('mundo','mont',260,800,1258,CX,127);lt('inteiro.','mao',420,640,1450,610,132,7)
    fl=math.exp(-q/1.6);x=x+np.float32([255,238,236])*fl*.72
    return x,yc,.005*math.exp(-q/2)
def quadro(f):
    cv2.setNumThreads(1)
    if f<48:x,yc,ca=ini(f);tom=x
    elif f<FIM:
        x,R,k=rajada(f);m,p=anel(R,f,.85);x=x*(1-m[...,None])+255*m[...,None];x=x*(1-p[...,None])+np.float32([10,214,255])*p[...,None];x=palavra(x,f,R);ca=.004*math.exp(-k)
        if f==48:x=x*1.25
    else:x,yc,ca=fim(f)
    y=acaba(x.astype('f4'),f,ca);cv2.imwrite(f'g/{f:04d}.png',np.clip(y*255,0,255).astype('u1'),[16,1]);return f
if __name__=='__main__':
    a=[int(v) for v in sys.argv[1:]] or list(range(N))
    with ProcessPoolExecutor(4) as x:
        for _ in x.map(quadro,a):pass
