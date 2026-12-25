import cv2;cv2.setNumThreads(1)
# "Um segundo", video completo: 864 quadros, 30 fps, 150 bpm (batida = 12 quadros, compasso = 48)
import faz
from faz import *
BR=np.float32([236,242,246])
lin=lambda f,a,b:cl((f-a)/(b-a))
eo=lambda u:1-(1-u)**3
ei=lambda u:u**3
def soma(x,m,cor=BR,sombra=.55,sg=26):
    if sombra:
        sb=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=3),(0,0),sg/4),(W,H))*sombra;x=x*(1-sb[...,None]*(1-m[...,None]))
    return x*(1-m[...,None])+np.float32(cor)*m[...,None]
def zoom(im,cx,cy,Ss,ang=0,X=CX,Y=CY,das=None,borda=cv2.BORDER_REFLECT_101,dx=0,dy=0):
    """media de varias escalas = borrao de zoom; im maior que a tela e reduzido antes"""
    e=1.
    while max(Ss)/e<.5:
        im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=3);cx,cy=cx/2,cy/2;e/=2
    ac=0;n=len(Ss);das=das or [0]*n;dys=np.linspace(-.5,.5,n)*dy if n>1 else [0];dxs=np.linspace(-.5,.5,n)*dx if n>1 else [0]
    for s,da,ox,oy in zip(Ss,das,dxs,dys):
        s=s/e;a=math.radians(ang+da);c,q=s*math.cos(a),s*math.sin(a)
        ac=ac+cv2.warpAffine(im,np.float32([[c,-q,X+ox-c*cx+q*cy],[q,c,Y+oy-q*cx-c*cy]]),(W,H),flags=cv2.INTER_CUBIC if s>1 else 1,borderMode=borda).astype('f4')
    return np.clip(ac/n,0,255)
def treme(x,f,t0,amp=26,tau=3.5):
    q=f-t0
    if q<0 or q>16:return x
    a=amp*math.exp(-q/tau);r=np.random.default_rng(f);dx,dy=a*math.sin(q*2.6+1)*.6,a*math.cos(q*2.9);s=1+a/500
    return cv2.warpAffine(x,np.float32([[s,0,CX*(1-s)+dx],[0,s,960*(1-s)+dy]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101)
def esc(im,g,tint=(1,1,1),sat=1.):
    x=(im/255)**g;l=x@np.float32([.114,.587,.299]);return np.clip((l[...,None]*(1-sat)+x*sat)*np.float32(tint)*255,0,330)
def pal(x,t,fonte,tam,alvo,y,f,t0,t1,X=CX,cor=BR,gr=0,mask=None,sombra=.55,soco=.2,saida=4):
    """palavra que entra na batida e sai rapido; mask esconde o que esta atras de algo"""
    if f<t0 or f>=t1:return x
    e=letra(t,fonte,tam);
    if gr:e=cv2.dilate(e,cv2.getStructuringElement(2,(gr,gr)))
    q=f-t0;s=alvo/e.shape[1];s=min(s*(1+soco*math.exp(-q/1.6))*(1+.0012*q),1010/e.shape[1]);m=poe(e,X,y,s)*min(1,(q+1)/2)*min(1,(t1-f)/saida)
    if mask is not None:m=m*mask
    return soma(x,m,cor,sombra)
# ---------- 1. planeta na iris e mergulho (144-240)
def RA(q):return (338+250*math.exp(-q/3.6)-6*q/50)*math.exp(3.0*ei(lin(q,48,98)))
def cen_iris(f):
    q=f-144;im=eye(min(75,40+q*.55));p=suave(min(75,40+q*.55));mv=ease(lin(q,44,84));yc=770+(CY-770)*mv
    n=9 if(q<9 or q>54) else 1;Rs=[RA(max(0,q+d)) for d in np.linspace(-.45,.45,n)];R=RA(q);c=(p[0]+52,p[1]-3)
    x=enq(im,c[0],c[1],Rs,yc) if R<1500 else np.zeros((H,W,3),'f4');cru=x.copy();x=luz(x,.86,300+q*22,.42)
    a=min(1,(q+1)/3);te=np.array(Q('terra60')[min(59,q)]);t=zoom(te,960,536,[r*.985/465 for r in Rs],0,CX,yc,borda=cv2.BORDER_CONSTANT)
    d=np.hypot(XX-CX,YY-yc);m=np.clip((R*.985-d)/16,0,1);tp=yc-R*.60+.10*R*((XX-CX)/R)**2+.05*(XX-CX);m=m*np.clip((YY-tp)/26,0,1)
    som=np.clip((YY-tp)/150,.25,1);hl=np.clip((cru.min(2)-150)/70,0,1)*(1-mv);m=(m*a*(1-hl))[...,None]
    x=x*(1-m)+(t*som[...,None]*1.12+x*.16*(1-mv))*m
    k=(R/332 if q>40 else 1);sai=1-lin(q,58,68)
    def lt(t,fo,tm,alvo,y,xx,t0,gr=0):
        nonlocal x
        if q<t0 or sai<=0:return
        e=letra(t,fo,tm);e=cv2.dilate(e,cv2.getStructuringElement(2,(gr,gr))) if gr else e
        z=q-t0;s=alvo/e.shape[1]*(1+.20*math.exp(-z/1.8))*(1+.0007*z);ks=[r/332 for r in Rs[::2]] if q>48 else [1]
        m=sum(poe(e,CX+(xx-CX)*k,yc+(y-770)*k,s*k) for k in ks)/len(ks)*min(1,(z+1)/2)*sai;x=soma(x,m,BR,.6)
    lt('cabe o','ital',200,310,1112,280,3);lt('mundo','mont',260,780,1222,CX,7);lt('inteiro.','mao',420,600,1400,610,12,7)
    x=x+np.float32([255,238,236])*math.exp(-q/1.6)*.72
    return x,.005*math.exp(-q/2)+.003*lin(q,60,96)
# ---------- 2. queda pelas nuvens (232-288)
_p={}
def tufos():
    if 0 not in _p:
        g=Q('puf')[0];g=g.astype('f4')/255;a=np.clip((g[...,2]-.52)/.30,0,1)          # nuvem = vermelho alto sobre o azul
        n,l,st,ce=cv2.connectedComponentsWithStats((cv2.GaussianBlur(a,(0,0),6)>.12).astype('u1'));v=[]
        for i in sorted(range(1,n),key=lambda i:-st[i][4])[:6]:
            x,y,w,h=st[i][:4]
            if x<4 or y<4 or x+w>1916 or y+h>1000:continue
            k=(cv2.GaussianBlur((l==i).astype('f4'),(0,0),3));v.append(((g[y:y+h,x:x+w]**.85*255),(a*k)[y:y+h,x:x+w]))
        _p[0]=v
    return _p[0]
PUF=[(226,.0,-.35,0),(231,.5,.3,1),(235,-.55,.45,2),(240,.35,-.6,0),(245,-.4,-.25,1),(249,.1,.35,2),(253,-.25,.1,0),(257,.3,.05,1),(261,-.45,.6,2),(265,.55,-.4,0)]
def nuvens(x,f):
    T=tufos()
    for t0,px,py,i in PUF:
        q=f-t0
        if q<0 or q>16:continue
        c,a=T[i%len(T)];z=1/(1.04-q/16)**1.25;al=min(1,q/4)*min(1,(17-q)/4)*.93;h,w=a.shape;ac=0;am=0
        for d in(-.4,-.13,.13,.4):
            zz=1/(1.06-(q+d)/16.5)**1.25;s=zz*300/w;M=np.float32([[s,0,CX+px*540*zz-s*w/2],[0,s,CY+py*900*zz-s*h/2]]);am=am+cv2.warpAffine(a,M,(W,H),flags=1);ac=ac+cv2.warpAffine(c*a[...,None],M,(W,H),flags=1)
        am=am/4*al;ac=ac/4*al;x=x*(1-am[...,None])+ac*np.float32([1.0,.97,.98])
    return x
def queda(f):
    v=lambda g:.52*math.exp(.052*(g-232));w=lambda g:.90*math.exp(.030*(g-262))
    ds=np.linspace(-.4,.4,17);x=None
    if f<268:
        n=esc(zoom(Q('nuv')[0],1240,2300,[v(f+d) for d in ds],(f-232)*.5),1.08,(1.06,.97,.92),1.05)
    if f<258:x=n
    if f>=258:
        c=rua_cor(zoom(cv2.rotate(np.array(Q('ruaG')[0]),cv2.ROTATE_90_CLOCKWISE),1080,1900,[1.05*w(f+d) for d in ds],-26+(f-262)*1.6,das=list(ds*1.6)))
        if f<268:
            a=ease(lin(f,258,268));r=np.clip((a*1500-DC)/260+a,0,1)[...,None];x=n*(1-r)+c*r
        else:x=c
    return x
# ---------- 3. a cidade dobra (278-342)
HZ=750                                                                  # horizonte na filmagem (px do recorte)
def predio(j,flip):
    s=np.array(Q('sky')[min(65,max(0,j))]).astype('f4')
    k=((s[...,1]>s[...,2]*1.35)&(s[...,1]>70)).astype('f4');k=np.clip(cv2.GaussianBlur(k,(0,0),3)*3,0,1)[...,None];s=s*(1-k)+(s[...,2:3]*np.float32([.9,1,1.1]))*k   # apaga letreiro verde
    return s[:,::-1][::-1] if flip else s
def dobra(f):
    q=f-288;j=int(np.clip(q+12,0,65));z=1.0+.0016*max(q,0)+1.5*ei(lin(f,320,342));gir=1.6*math.sin(q/22)-22*ei(lin(f,322,344));h,w=Q('sky')[0].shape[:2]
    k0=1.06;G=215-10*lin(q,0,40)                                         # meia fresta de ceu entre as duas cidades
    n=7 if f<289 else 5 if (289<=f<=303 or f>326) else 1;A=B=AB=0
    for d in (np.linspace(-.45,.45,n) if n>1 else (0,)):
        ss=(1-ease(lin(f+d,278,287)))*2100;zz=z*(1+(d*.05 if f>326 else 0));a=math.radians(gir);c,sn=zz*math.cos(a),zz*math.sin(a)
        C=np.float32([[c,-sn,CX-c*CX+sn*960],[sn,c,960-sn*CX-c*960],[0,0,1]])
        M=np.float32([[k0,0,CX-k0*w/2],[0,k0,960+G-k0*HZ-ss],[0,0,1]]);A=A+cv2.warpPerspective(predio(j,False),C@M,(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
        # a segunda cidade nasce deitada no horizonte e sobe por cima, como folha dobrada
        u=lin(f+d,289,300);u=u**1.8;u=u+.035*math.sin(max(0,f+d-300)*1.1)*math.exp(-max(0,f+d-300)/3) if f+d>300 else u
        if u<=0:continue
        yb=960-G+k0*(HZ-0)*0;alt=k0*(h-HZ);cu=HZ*k0;fi=u*math.pi/2;yt=960-G-alt*math.sin(fi)*(1.0);lg=.30+.70*u**1.5;x0=k0*w/2
        # quadrilatero: borda de baixo = ceu alem do horizonte (fixa), borda de cima = chao perto de quem ve
        src=np.float32([[0,0],[w,0],[w,h-HZ],[0,h-HZ]]);dst=np.float32([[CX-x0*lg,yt],[CX+x0*lg,yt],[CX+x0*(.30+.70*u),960-G],[CX-x0*(.30+.70*u),960-G]])
        P_=cv2.getPerspectiveTransform(src,dst);im=predio(65-j//2,True);im=np.hstack([im[:,::-1],im,im[:,::-1]]);al=np.ones((h,3*w),'f4');src=np.float32([[0,0],[3*w,0],[3*w,h-HZ],[0,h-HZ]]);wl=lambda v:3*(v+(1-v)*(.62+.38*u));dst=np.float32([[CX-x0*wl(1),yt],[CX+x0*wl(1),yt],[CX+x0*wl(0),960-G],[CX-x0*wl(0),960-G]]);P_=cv2.getPerspectiveTransform(src,dst);al[:90]*=np.linspace(0,1,90)[:,None] if u<.98 else 1;al[-int(HZ*.62):]*=np.linspace(1,0,int(HZ*.62))[:,None]**.7
        B=B+cv2.warpPerspective(im*al[...,None],C@P_,(W,H),flags=1);AB=AB+cv2.warpPerspective(al,C@P_,(W,H),flags=1)
    lum3=np.float32([.114,.587,.299]);g3=lambda v:esc(v,.80,(1.20,.90,1.02),1.25)
    A=A/n;x=g3(A)
    ceuA=np.clip((A@lum3-74)/26,0,1)
    if not isinstance(AB,int):
        AB=np.clip(AB/n,0,1);Bn=B/n;b=Bn/np.maximum(AB,.02)[...,None];b=g3(b);ceuB=np.clip((Bn/np.maximum(AB,.02)[...,None]@lum3-74)/26,0,1)
        ra=np.clip((960-G+30-YY)/200,0,1) if z<1.05 else np.clip((960-(G-30)*z-YY)/(200*z),0,1)      # longe da fresta a cidade de cima e solida
        op=AB*np.maximum(ra,1-ceuB);x=x*(1-op[...,None])+b*op[...,None];ceu=ceuA*(1-op)
    else:ceu=ceuA
    ceu=cv2.GaussianBlur(ceu.astype('f4'),(0,0),1.5)
    lz=np.exp(-((YY-960)/(260*z))**2)*lin(f,284,292)*(.8+.9*math.exp(-abs(f-300)/4)*(f>=299));x=x*(1-.35*(lz*ceu)[...,None])+np.float32([255,62,140])*(.50*lz*(ceu*.85+.15))[...,None]
    return x,ceu
# ---------- 4. tunel de cidade (336-392): raio contra cilindro, parede = filmagem de cima
def rua_cor(a):
    x=(a/255.)**.80;l=x@np.float32([.114,.587,.299]);v=np.clip((x[...,1]-x[...,2])*3,0,1)[...,None]           # luz verde vira azul violeta, farol fica quente
    y=np.stack([l*1.75,l*.72,l*1.02],-1);return np.clip((x*(1-v)*np.float32([.9,1,1.15])+y*v)*1.25*255,0,330)
TP=1080                                                                 # largura do ladrilho = 1/4 da volta
def parede():
    if 't' in _p:return _p['t']
    p='q/parede.npy'
    if not os.path.exists(p):
        v=lambda n:cv2.resize(cv2.rotate(np.array(Q(n)[0]),cv2.ROTATE_90_CLOCKWISE),(TP,1920),interpolation=3)
        a=np.array(Q('ruaG')[0]);a=cv2.resize(cv2.rotate(a,cv2.ROTATE_90_CLOCKWISE),(TP,1920),interpolation=3);a=np.clip(rua_cor(a),0,255);b=np.clip(esc(v('ruas'),.95,(.9,1.02,1.25),1.35),0,255);c=np.clip(esc(v('brasa'),.85,(.85,1,1.3),1.15),0,255);S=[a,a[::-1],a,b,b[::-1],c,c[::-1]];o=500;y=S[0]
        for i,s in enumerate(S[1:]):
            if i in(0,1,3,5):y=np.vstack([y,s]);continue
            u=np.linspace(0,1,o)[:,None,None];l=(s[:o]@np.float32([.114,.587,.299]))[...,None]/255;k=np.clip(u*1.9-.9+l*.9,0,1).astype('f4');k=k*k*(3-2*k);y=np.vstack([y[:-o],y[-o:]*(1-k)+s[:o]*k,s[o:]])
        np.save(p,np.clip(y,0,255).astype('u1'))
    y=np.load(p,mmap_mode='r');L=[np.array(y)]
    for _ in range(4):L.append(cv2.resize(L[-1],None,fx=.5,fy=.5,interpolation=3))
    _p['t']=L;return L
def tunel(f):
    L=parede();HT=L[0].shape[0];un=TP/(math.pi/2);zt=(HT-300)/un;foc=700;ac=0;n=11;jj=np.random.default_rng(f).uniform(-.5,.5,(H,W)).astype('f4')
    zc=lambda g:.1+(zt-3.0)*(.62*lin(g,330,392)+.38*lin(g,330,392)**2.4)
    for d in np.linspace(-.3,.3,n):
        g=f+d;ang=math.radians(-45+8*math.sin((g-330)/16)+50*ei(lin(g,345,392)));px,py=(XX-CX)/foc,(YY-CY)/foc;cv=.050*math.sin((g-330)/12);ch=.030*math.cos((g-330)/15);z=np.full((H,W),2.,'f4');ox,oy=.12*math.sin(g/11),.30
        for _ in range(4):
            kk=np.minimum(z,10)*.5;ex,ey=px-cv*kk,py-ch*kk;a_=ex*ex+ey*ey+1e-6;b_=ex*ox+ey*oy;z=np.minimum((-b_+np.sqrt(b_*b_+a_*(1-ox*ox-oy*oy)))/a_,40)
        hx,hy=ox+ex*z,oy+ey*z;th=np.arctan2(hx,-hy)+ang;u=(th/(math.pi/2)*TP)%(2*TP);u=np.where(u>TP,2*TP-u,u);vv=np.clip((zc(g)+z+jj*(zc(f+.3)-zc(f-.3))/(n-1)*1.3)*un,0,HT-2)
        lv=np.clip(np.maximum(np.log2(np.maximum(un*z*z/foc/4.5,1)),1.7*lin(g,358,370)),0,3.99);s=0
        for k in range(5):
            w=np.clip(1-abs(lv-k),0,1)
            if w.max()<=0:continue
            s=s+cv2.remap(L[k],((u+.5)/2**k-.5).astype('f4'),((vv+.5)/2**k-.5).astype('f4'),1,borderMode=1).astype('f4')*w[...,None]
        fog=np.exp(-np.maximum(z-1.2,0)/5.2)[...,None];q=lin(g,350,388);gl=np.float32([190,60,110])*(1-q)+np.float32([35,125,255])*q
        nuc=np.exp(-(ex*ex+ey*ey)/(.006+.10*lin(g,374,390)**2))[...,None]
        ac=ac+s*fog*1.25+gl*(1-fog)*(.5+.6*q)+np.float32([170,225,255])*nuc*(.35+1.2*q)
    return np.clip(ac/n,0,330)
# ---------- 5. fogo, giro de 180 graus, tinta (384-520)
def fogo_im(f):
    k=int(np.clip(f-384,0,len(Q('fogo'))-1));a=np.array(Q('fogo')[k]).astype('f4')
    if 'nf' not in _p:_p['nf']=cv2.resize(np.random.default_rng(3).normal(0,1,(40,24)).astype('f4'),(1920,3200),interpolation=cv2.INTER_CUBIC)+.5*cv2.resize(np.random.default_rng(4).normal(0,1,(120,72)).astype('f4'),(1920,3200),interpolation=cv2.INTER_CUBIC)
    o=int(k*24)%2000;nz=_p['nf'][o:o+1080];yy=np.arange(1080,dtype='f4')[:,None];l=a.max(2)/255
    m=np.clip(((yy-70)/400)*1.9-.55+nz*.24+(l-.6)*.35,0,1);m=m*m*(3-2*m)*np.clip((yy-8)/60,0,1);a=a*m[...,None]
    return cv2.GaussianBlur(a,(0,0),1.6)
def centro(k):
    if 'c' not in _p:
        v=[]
        for a in Q('fogo'):
            l=cv2.resize(a,(192,108),interpolation=3).max(2).astype('f4');l[:20]*=.5;l=np.clip(l-120,0,None);v.append((l*np.arange(192)).sum()/max(l.sum(),1)*10)
        _p['c']=np.convolve(np.pad(v,12,'edge'),np.ones(25)/25,'valid')
    return _p['c'][int(np.clip(k,0,len(_p['c'])-1))]
def fogo(f):
    q=f-384;k=int(np.clip(q,0,79));s=1.46+.75*math.exp(-q/4)+.95*ei(lin(q,26,52));g=zoom(fogo_im(f),centro(k),1080,[s*(1+d) for d in np.linspace(-.02,.02,7 if q<6 else 1)],0,CX,1990,borda=cv2.BORDER_CONSTANT)
    g=esc(g,.92,(1,1,1),1.0)
    e=np.array(Q('fais')[k%60]);ss=1.8*(1+.012*q);fa=zoom(e,960,540,[ss*(1+d) for d in np.linspace(0,.03,5)],0,CX,900)
    fa=esc(fa,1.0)*(.95 if q<50 else 1)
    fundo=np.float32([10,22,60])*np.clip(np.exp(-((XX-CX)/620)**2-((YY-1500)/900)**2),0,1)[...,None]
    base=fundo+fa*.85
    if 4<=q<46:                                                          # palavra acesa, atras da chama, com calor
        e=letra('queima','arq',300);sl=960/e.shape[1]*(1+.2*math.exp(-(q-4)/1.6))*(1+.0012*q);m=poe(e,CX,690,min(sl,1010/e.shape[1]))
        rr=np.random.default_rng(5);nz=[cv2.resize(rr.normal(0,1,(24,14)).astype('f4'),(W,H*2),interpolation=cv2.INTER_CUBIC) for _ in range(2)];o=int(q*26)%H
        am=5+9*lin(q,28,46);m=cv2.remap(m,XX+nz[0][o:o+H]*am,YY+nz[1][o:o+H]*am,1);al=min(1,(q-3)/2)*min(1,(46-q)/5)
        te=cv2.GaussianBlur(np.maximum(g,fa),(0,0),6);bl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480),interpolation=3),(0,0),9),(W,H))
        com=lin(q,24,46);nn=(nz[0][o:o+H]*.5+.5+(YY-690)/260);come=np.clip((nn-(2.2-3.6*com))/.25,0,1);m=m*(1-come*(com>0));base=base+np.float32([20,95,235])*(bl*.75*al)[...,None];cor=np.float32([150,215,255])+te*.35
        base=base*(1-(m*al)[...,None])+cor*(m*al)[...,None]
    a=(g.max(2)/255);a=np.clip(a*1.25-.06,0,1)[...,None]
    if 4<=q<46:a=a*(1-.62*m*al)[...,None];g=g*(1-.45*m*al)[...,None]
    return np.clip(base*(1-a*.85)+g*1.05,0,330)
def tinta_im(f):
    k=int(np.clip((f-444)*(1.0 if f<470 else 1.0)+8+max(0,f-466)*.45,0,89));im=np.array(Q('tinta')[k]);s=1.02+.0034*max(0,f-450)+.9*ei(lin(f,496,532));x=zoom(im,540,960+90*lin(f,470,530),[s*(1+d) for d in np.linspace(-.01,.01,5 if f>500 else 1)],0,CX,960)
    return esc(x,.80,(1.08,.92,1.25),1.0)
def roda(x_fn,ang,n):
    ac=0
    for d in np.linspace(-.5,.5,n):ac=ac+x_fn(d)
    return ac/n
def giro(f):
    """a tela roda 180 graus: a chama, de cabeca para baixo, vira tinta caindo"""
    A=lambda g:180*ease(lin(g,430,456));da=A(f+.45)-A(f-.45);n=max(1,min(13,int(da/1.2)));u=ease(lin(f,436,450))
    def gira(im,a0):
        ac=0
        for d in np.linspace(-.5,.5,n):
            a=math.radians(A(f)+a0+d*da*.8);s=1+.32*math.sin(math.radians(A(f)))**2;c,q=s*math.cos(a),s*math.sin(a);ac=ac+cv2.warpAffine(im,np.float32([[c,-q,CX-c*CX+q*960],[q,c,960-q*CX-c*960]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT_101)
        return ac/n
    x=0
    if u<1:
        g=fogo(f);h=lin(f,430,446);l=g.max(2,keepdims=True);az=np.stack([l[...,0],g[...,1]*.45,g[...,0]*.6],-1);g=g*(1-h)+az*h;x=x+gira(g.astype('f4'),0)*(1-u)
    if u>0:x=x+gira(tinta_im(f).astype('f4'),180)*u
    return x*(1+.15*math.sin(math.pi*u))
# ---------- 6. onda dentro da tinta, tempo para (490-576)
def tempo_onda(f):                                                      # anda rapido, freia e para em 572
    g=min(f,572);u=lin(g,540,572);return min(99,(min(g,540)-490)*1.25+ (32*(u-u*u/2))*1.25)
def onda(f,letra_=True):
    t=tempo_onda(f);k=int(t);im=np.array(Q('onda')[min(99,k)]).astype('f4')
    if t-k>.05 and k<99:im=im*(1-(t-k))+np.array(Q('onda')[k+1])*(t-k)
    s=.74+.0006*(min(f,572)-490)+.12*math.exp(-max(0,f-504)/9);x=zoom(im.astype('f4'),756,1344,[s],0,CX,960)
    l=(x@np.float32([.114,.587,.299]))/255;c=(x/255)**1.12;ver=np.clip((c[...,1]-c[...,2])*6,0,1)[...,None]
    c=c*(1-ver)+np.stack([c[...,1]*1.45+.03,c[...,1]*.95,c[...,2]*.45],-1)*ver;x=np.clip(c*np.float32([1.06,.98,.94])*255,0,330)
    if letra_:
        esp=np.clip((l-.50)/.13,0,1);esp=cv2.GaussianBlur(esp.astype('f4'),(0,0),1.5)           # espuma passa na frente da letra
        d=np.clip((YY-1010)/160,0,1);fr=1-esp*d
        if 526<=f<563:
            e=letra('inunda','italb',420);q=f-526;m=poe(e,CX,1000,min(960/e.shape[1]*(1+.2*math.exp(-q/1.6))*(1+.0012*q),1010/e.shape[1]))
            am=4+30*lin(q,26,37);m=cv2.remap(m,XX+am*np.sin(YY/46+q*.5).astype('f4'),YY+am*.5*np.sin(XX/60+q*.4).astype('f4'),1)*min(1,(q+1)/2)*min(1,(37-q)/5);x=soma(x,m*fr,BR,.6)
        if f>=564:x=pal(x,'para.','mont',330,880,960,f,564,900,sombra=.6)
    return x
def tinta_onda(f):
    t=tinta_im(f);u=lin(f,500,528)
    if u<=0:return t
    o=onda(f);l=cv2.GaussianBlur(t.max(2)/255,(0,0),4)
    if 'esp' not in _p:
        g=np.random.default_rng(8);_p['esp']=sum(cv2.resize(g.normal(0,1,(a*2,a)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)*p for a,p in((9,.5),(26,.32),(80,.2),(240,.13)))
    e=_p['esp'];b=(cv2.resize(l,(W//4,H//4),interpolation=3)>.14).astype('u1');ds=cv2.resize(cv2.GaussianBlur(cv2.distanceTransform(1-b,cv2.DIST_L2,5),(0,0),4),(W,H))*4
    fi=np.where(ds<6,l,.14-ds/620)+e*.085;thr=.95-min(u/.6,1)-.78*max(0,(u-.6)/.4);a=np.clip((fi-thr)/.055,0,1);a=a*a*(3-2*a)
    bd=np.exp(-((fi-thr-.03)/(.055+.07*u))**2)*np.clip(.6+e*.9,0,1)*min(1,(1-u)*4)          # espuma no contorno
    x=t*(1-a[...,None])+o*a[...,None];return x*(1-.8*bd[...,None])+np.float32([255,246,236])*(bd*.85)[...,None]
# ---------- 7. cenas suspensas (576-700)
CART=[532,34,476,404,342,318,274, 176,52,62,74,88,100,110,116, 121,127,134,214,246,300,364,440]    # meio (7), cima (8), baixo (8)
def cheio():
    if 'ch' not in _p:_p['ch']=(cv2.imread('g/0572.png').astype('f4'),np.ones((1920,1080),'f4'))
    return _p['ch']
FQ=0
VIVO={268:(236,.75,302),64:(34,.32,60),410:(408,.35,446),86:(77,.2,93),500:(462,.6,524)}
def cartao(i):
    if i in VIVO:                                                       # cartao com a cena rodando
        a0,v,b=VIVO[i];p=f'g/{min(b,int(a0+(FQ-600)*v)) if FQ>600 else a0:04d}.png';b=np.ones((1280,720),'f4');b[:3]=b[-3:]=0;b[:,:3]=b[:,-3:]=0;kk=('v',i)
        if _p.get(kk,(0,))[0]!=p:_p[kk]=(p,cv2.resize(cv2.imread(p),(720,1280),interpolation=3).astype('f4'),b)
        return _p[kk][1:]
    if i==345:                                                          # o ceu continua se aproximando
        kk=('v',i)
        if _p.get(kk,(0,))[0]!=FQ:
            a=cv2.imread('g/0350.png');z=.667*(1+.0045*max(0,FQ-598));b=np.ones((1280,720),'f4');b[:3]=b[-3:]=0;b[:,:3]=b[:,-3:]=0;_p[kk]=(FQ,cv2.warpAffine(a,np.float32([[z,0,360-540*z],[0,z,500-750*z]]),(720,1280),flags=1,borderMode=1).astype('f4'),b)
        return _p[kk][1:]
    k=('k',i)
    if k not in _p:
        a=cv2.imread(f'g/{i:04d}.png');a=cv2.resize(a,(720,1280),interpolation=3).astype('f4');b=np.ones((1280,720),'f4');b[:3]=b[-3:]=0;b[:,:3]=b[:,-3:]=0;_p[k]=(a,b)
    return _p[k]
def proj(P,cam,F=1500.,vy=800.):
    """camera olha para -z a partir de cam=(x,y,z), com giro em y e inclinacao"""
    x,y,z,ay,ax=cam;p=P-np.float32([x,y,z]);c,s=math.cos(ay),math.sin(ay);X_=c*p[:,0]+s*p[:,2];Z_=-s*p[:,0]+c*p[:,2];c,s=math.cos(ax),math.sin(ax);Y_=c*p[:,1]-s*Z_;Z_=s*p[:,1]+c*Z_
    d=np.maximum(-Z_,.05);return np.stack([CX+F*X_/d,vy-F*Y_/d],1),-Z_
VEL=lambda g:.0062*max(0,g-6)+7.5*ei(lin(g,70,132))
def cena(f,n=1):
    """torre de cenas: tres aneis de cartoes, cada um gira para um lado; no fim tudo vira um redemoinho"""
    q=f-576;u=lin(q,0,96);v=lin(q,92,130);ap=eo(lin(q,0,26));aber=eo(lin(q,0,16));x=np.zeros((H,W,3),'f4')+np.float32([14,8,10])
    vy=960-90*ap;L_=np.exp(-((XX-CX)/330)**2-((YY-vy)/1100)**2)+.5*np.exp(-DC2(int(vy))/700**2);x=x+np.float32([62,46,58])*(L_*.75*aber)[...,None]
    x=x+np.float32([205,232,255])*(np.exp(-DC2(int(vy))/(30+560*ei(v))**2)*1.6*ei(v))[...,None]
    dist=1.5+2.25*eo(lin(q,0,40))+.30*u-.9*ei(v);cx_=.42*math.sin(q/44)*ap;cy=.30*math.sin(q/36)*ap;R=1.62*(1-.90*ei(v))
    cam=(cx_,cy,dist,-math.atan2(cx_,dist+1.62),math.atan2(cy,dist+1.62));vel=VEL
    T={};mz=.5 if n>6 else 1;fim_=1-ease(lin(f,692,701))
    itens=[(572,0,0.)]+[(c,0,(k+1)*2*math.pi/8) for k,c in enumerate(CART[:7])]+[(c,1,(k+.5)*2*math.pi/8) for k,c in enumerate(CART[7:15])]+[(c,-1,(k+.5)*2*math.pi/8) for k,c in enumerate(CART[15:])]
    for j,(c,an,th) in enumerate(itens):
        for d in(np.linspace(-.4,.4,n) if n>1 else (0,)):
            g=q+d;sg=1 if an==0 else -1.25;a=th+sg*vel(g);k=(1-.88*ei(v));w,h=.54*k,.96*k;t0=2+1.0*((j*7)%12);ent=1 if j==0 else eo(lin(g,t0,t0+16))
            esp=1+(1-ent)*1.3;cx=R*math.sin(a)*esp;cz=R*math.cos(a)*esp-1.62;yy=an*(2.06*k+(1-ent)*1.5);P=np.float32([[cx-w*math.cos(a),yy+h,cz+w*math.sin(a)],[cx+w*math.cos(a),yy+h,cz-w*math.sin(a)],[cx+w*math.cos(a),yy-h,cz-w*math.sin(a)],[cx-w*math.cos(a),yy-h,cz+w*math.sin(a)]])
            T.setdefault(j,[]).append((cz,c,P,math.cos(a),ent))
    for j in sorted(T,key=lambda j:np.mean([t[0] for t in T[j]])):
        C_=0;A_=0;czm=np.mean([t[0] for t in T[j]])
        for cz,c,P,ct,ent in T[j]:
            pt,dp=proj(P,cam,vy=vy)
            if dp.min()<.22 or pt[:,0].max()<-60 or pt[:,0].min()>W+60 or pt[:,1].max()<-60 or pt[:,1].min()>H+60:continue
            im,al=cartao(c);src=np.float32([[0,0],[720,0],[720,1280],[0,1280]])
            if j==0 and q<12:im,al=cheio();src=src*1.5
            elif abs(pt[1]-pt[0]).max()*mz<330:im,al,src=cv2.resize(im,None,fx=.5,fy=.5,interpolation=3),cv2.resize(al,None,fx=.5,fy=.5,interpolation=3),src/2
            M=cv2.getPerspectiveTransform(src,(pt*mz).astype('f4'));fr=max(0.,min(1.,(czm+3.24)/3.24));lz=(.10+.90*fr**1.3)*(.55+.45*abs(ct));lz=1-(1-lz)*aber
            C_=C_+cv2.warpPerspective(im,M,(int(W*mz),int(H*mz)),flags=1)*lz*ent*fim_;A_=A_+cv2.warpPerspective(al,M,(int(W*mz),int(H*mz)),flags=1)*ent*fim_
        if isinstance(A_,int):continue
        nn=len(T[j]);C_,A_=C_/nn,A_/nn
        if mz<1:C_,A_=cv2.resize(C_,(W,H)),cv2.resize(A_,(W,H))
        foco=max(0,-czm-.15)*3.0*(1-v)*aber
        if foco>1.2:C_,A_=[cv2.resize(cv2.GaussianBlur(cv2.resize(z,(W//2,H//2),interpolation=3),(0,0),foco/2),(W,H)) for z in(C_,A_)]
        bq=cv2.resize(A_,(W//4,H//4),interpolation=3);bd=np.clip(cv2.resize(cv2.GaussianBlur(bq,(0,0),4),(W,H))-A_,0,1)
        x=x*(1-.45*bd[...,None]*aber)*(1-np.clip(A_,0,1)[...,None])+C_+np.float32([150,120,140])*(bd*.30*aber*max(.2,1+czm/3))[...,None]
    r=np.random.default_rng(9);N=110;P=np.stack([r.uniform(-2.4,2.4,N),r.uniform(-2.6,2.6,N),r.uniform(-3,1.6,N)],1).astype('f4');pt,dp=proj(P,cam,vy=vy);po=np.zeros((H//2,W//2),'f4')
    for (a,b),d in zip(pt,dp):
        if d>.5 and 0<a<W and 0<b<H:cv2.circle(po,(int(a*4),int(b*4)),int(min(8,max(1.0,abs(d-dist)*1.6))*8),float(min(.8,.5/max(1,abs(d-dist)*1.2))),-1,cv2.LINE_AA,3)
    x=x+np.float32([225,215,225])*(cv2.resize(cv2.GaussianBlur(po,(0,0),1),(W,H))*.5*aber*(1-v))[...,None]
    if False:
        gd=np.clip((YY-1060)/210,0,1)*min(1,(q-17)/8)*min(1,(92-q)/6);x=x*(1-.86*gd[...,None])
        x=pal(x,'Se dá para','ital',190,540,1290,f,594,668,X=CX-90,soco=.12,sombra=.3);x=pal(x,'imaginar,','mont',220,800,1412,f,606,668,X=CX,soco=.16,sombra=.3)
    return x
_dc={}
def DC2(y):
    if y not in _dc:_dc[y]=(XX-CX)**2+(YY-y)**2
    return _dc[y]
# ---------- 8. galaxia vira iris, olho fecha (696-768)
def RG(f):return 90+1500*eo(lin(f,694,716)) if f<716 else 1590*(338/1590)**ease(lin(f,716,738))-14*lin(f,738,768) if f<750 else (338-14*lin(f,738,768))*(1-ease(lin(f,746,768)))+291.6*ease(lin(f,746,768))
def galaxia(f):
    g=f-600;k=46+(f-696)*.40 if f<755 else 3+(f-755) if f<=763 else 11+(f-763)*.75
    im=eye(min(75,k));vz=ease(lin(f,750,767));p=np.float32(suave(min(75,k)) if f<755 else [989,2087])*(1-vz)+np.float32(suave(28))*vz;yc=800-30*lin(f,716,738)
    n=9 if f<740 else 1;Rs=[RG(f+d) for d in np.linspace(-.45,.45,n)];R=RG(f);c=(p[0]+52,p[1]-3);x=np.zeros((H,W,3),'f4')
    if f>=714:
        x=enq(im,c[0],c[1],Rs,yc);cru=x.copy();dz=ease(lin(f,755,767));q=min(48,f-720);x=luz(x,(.86-.62*dz),(300+max(0,q)*26)*(1-dz)+1512*dz,.42+.88*dz)
    G=np.array(Q('gal')[min(71,int((f-694)*.9))]);an=lambda g:-200*(1-eo(lin(g,694,744)))-6*(g-694)*.12
    das=[an(f+d)-an(f) for d in np.linspace(-.45,.45,n)];s=[r/900 for r in Rs]
    t=esc(zoom(G,1080,1080,s,an(f),CX,yc,das=das,borda=cv2.BORDER_CONSTANT),.98,(1.22,1.02,.90),1.22);lt=np.clip(((t@np.float32([.114,.587,.299]))/255-.38)/.45,0,1)[...,None];t=t*(1-lt*np.float32([.34,.06,-.16]))
    d=np.hypot(XX-CX,YY-yc);a=1-ease(lin(f,746,756));lim=np.clip((R*(.985 if f>716 else 1.08)-d)/(16+R*.05*(f<716)),0,1);io=ease(lin(f,716,730))
    tp=yc-R*.60+.10*R*((XX-CX)/R)**2+.05*(XX-CX);pl=np.clip((YY-tp)/26,0,1);m=lim*(1-io+io*pl)*a
    if f>=714:
        hl=np.clip((cru.min(2)-150)/70,0,1)*io;m=m*(1-hl);som=1-io+io*np.clip((YY-tp)/150,.25,1);x=x*(1-m[...,None])+(t*som[...,None]*1.1+x*.18)*m[...,None]
    else:x=t*m[...,None]
    if f<712:                                                            # clarao do nucleo, vem das cenas que se juntaram
        x=x+np.float32([205,232,255])*(np.exp(-DC2(800)/(420*(1-lin(f,696,716))+30)**2)*1.5*(1-lin(f,696,714)))[...,None]
    sai=min(1,(766-f)/5)
    if f>=720 and sai>0:x=pal(x,'dá para','ital',190,440,1165,f,720,766,X=330,soco=.14,sombra=.85,saida=5)
    if f>=726 and sai>0:x=pal(x,'editar.','mont',260,840,1300,f,726,766,X=CX,soco=.2,sombra=.8,saida=5)
    return x
# ---------- 9. logo e volta ao comeco (768-864)
def logo_im():
    if 'l' not in _p:
        a=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',-1).astype('f4');b=np.argwhere(a[...,3]>8);y0,x0=b.min(0);y1,x1=b.max(0)+1;_p['l']=a[y0:y1,x0:x1]
    return _p['l']
def assina(f):
    q=f-768;x,_,_=ini(0);back=ease(lin(f,848,863));x0=ini_limpo(0);esc_=.16+.84*back;ap=1-ease(lin(q,0,8));x=x0*max(esc_,ap*1.0)
    lz=np.exp(-((XX-CX)/470)**2-((YY-760)/430)**2)*(1-back)*eo(lin(q,2,16));x=x*(1-.5*lz[...,None])+np.float32([150,30,78])*(lz*.55)[...,None]
    a=logo_im();al=eo(lin(q,3,10))*(1-ease(lin(f,845,852)));w=780;s=w/a.shape[1]*(1+.10*math.exp(-max(0,q-3)/2.5))*(1+.0004*q);e=max(s,.02)
    M=np.float32([[s,0,CX-s*a.shape[1]/2],[0,s,730-s*a.shape[0]/2]])
    if s<.6:
        b=cv2.resize(a,None,fx=s,fy=s,interpolation=3);M=np.float32([[1,0,CX-b.shape[1]/2],[0,1,730-b.shape[0]/2]])
    else:b=a
    pre=b.copy();pre[...,:3]*=b[...,3:]/255;pr=cv2.warpAffine(pre,M,(W,H),flags=1);am=(pr[...,3]/255*al)[...,None];x=x*(1-am)+pr[...,:3]*al
    def tx(t,fo,tm,h,y,t0,cor=BR,xx=CX):
        nonlocal x
        k=eo(lin(q,t0,t0+6))*(1-ease(lin(f,845,852)))
        if k<=0:return
        e=letra(t,fo,tm);m=poe(e,xx,y+14*(1-k),h/e.shape[1])*k;x=x*(1-m[...,None])+np.float32(cor)*m[...,None]
    tx('@vitorantonio.edita','mont',110,700,1080,5);tx('Orçamento na DM','mont',150,800,1240,8)
    k=eo(lin(q,12,16))*(1-ease(lin(f,845,852)));p=np.clip(13-np.hypot(XX-(CX+432),YY-1262),0,1)*k;x=x*(1-p[...,None])+np.float32([10,214,255])*p[...,None]
    if back>0:                                                          # "um" ja aparece, igual ao quadro 0
        x=x*(1-back)+ini(0)[0]*back if back>.55 else x
    return x
def ini_limpo(f):
    """o olho fechado do quadro 0, sem a palavra"""
    if 'i' not in _p:
        o=faz.letra;faz.letra=lambda t,fo,tm,esp=0,cont=0:np.zeros((20,20),'f4');_p['i']=ini(f)[0];faz.letra=o
    return _p['i'].copy()
def quadro(f):
    import time;t0=time.time();r=quadro_(f)
    if os.environ.get('T'):print(f,'%.1fs'%(time.time()-t0),end=' ',flush=True)
    return r
def quadro_(f):
    cv2.setNumThreads(1);ca=0.
    if f<48:x,_,ca=ini(f)
    elif f<144:
        x,R,k=rajada(f);m,p=anel(R,f,.85);x=x*(1-m[...,None])+255*m[...,None];x=x*(1-p[...,None])+np.float32([10,214,255])*p[...,None];x=palavra(x,f,R);ca=.004*math.exp(-k)
        if f==48:x=x*1.25
    elif f<226:x,ca=cen_iris(f)
    elif f<278:
        x=queda(f)
        if f<243:
            y,ca=cen_iris(min(f,239));a=lin(f,225,242);l=(y@np.float32([.114,.587,.299]))/255;r=np.clip((a*1750-DC)/620+(l-.45)*.8*math.sin(math.pi*a),0,1);r=(r*r*(3-2*r))[...,None];x=y*(1-r)+x*r
        x=nuvens(x,f);ca=.004
    elif f<342:
        x,ceu=dobra(f)
        if f<288:
            n=0;base=nuvens(queda(f),f).astype('f4')
            for d in np.linspace(-.45,.45,7):n=n+cv2.warpAffine(base,np.float32([[1,0,0],[0,1,ease(lin(f+d,278,287))*2100]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
            n=n/7;e=ease(lin(f,278,287));m=np.clip((YY-(e*2100-40))/120,0,1)[...,None];x=x*(1-m)+n*m
        if f>=300:x=pal(x,'dobra','alta',430,820,960,f,300,330,sombra=.35)
        if f>=332:
            t=tunel(f);a=ease(lin(f,331,342));r=np.clip((a*1500-DC)/260+a*.5,0,1)[...,None];x=x*(1-r)+t*r
        x=treme(treme(x.astype('f4'),f,288,20),f,300,36);ca=.004*math.exp(-abs(f-288)/4)+.003*lin(f,326,342)
    elif f<392:
        x=tunel(f)
        if f>=384:
            a=ease(lin(f,383,392));x=np.maximum(x*(1-a),fogo(f)*min(1,a*1.6))
            x=x+np.float32([120,205,255])*math.exp(-(f-384)/2.2)*.9
            x=treme(x.astype('f4'),f,384,30)
        ca=.004
    elif f<430:x=treme(fogo(f).astype('f4'),f,384,30)
    elif f<458:x=giro(f)
    elif f<500:x=tinta_im(f)
    elif f<530:x=tinta_onda(f)
    elif f<576:x=onda(f)
    elif f<708:
        n=3 if f<600 else 1 if f<640 else 5 if f<668 else 23;x=cena(f,n)
        if f>=696:a=ease(lin(f,695,707));x=x*(1-a)+galaxia(f)*a+np.maximum(x,galaxia(f))*0
        ca=.003*lin(f,672,700)
    elif f<768:x=galaxia(f);ca=.003*(1-lin(f,716,740))
    else:x=assina(f)
    if f>=768 and f>=862 and False:pass
    y=acaba(np.ascontiguousarray(x.astype('f4')),f,ca);cv2.imwrite(f'g/{f:04d}.png',np.clip(y*255,0,255).astype('u1'),[16,1]);return f
if __name__=='__main__':
    a=[]
    for v in sys.argv[1:]:
        p=[int(z) for z in v.split('-')];a+=range(p[0],p[1]+1,p[2] if len(p)>2 else 1) if len(p)>1 else [p[0]]
    a=a or list(range(864));parede()
    with ProcessPoolExecutor(4) as x:
        for _ in x.map(quadro,[f for f in a if f<576]):pass
        for _ in x.map(quadro,[f for f in a if f>=576]):pass
