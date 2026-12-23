import sys;sys.path.insert(0,'../pa')
from base import *
from mapa import *
import glob,json,os
CE={c[0]:c for c in CENAS};AM=np.float32([10,214,255])/255;ASC=.78*1.6*2;LUM=np.float32([.114,.587,.299])
MET={n:json.load(open(p)) for n in CE for p in [f'ex/{n}/m.json' if os.path.exists(f'ex/{n}/m.json') else f'ex0/{n}/m.json'] if os.path.exists(p)}
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
lin=lambda p:np.float32(cv2.imread(p))/255
Yg,Xg=np.mgrid[:H,:W].astype('f4');Yg/=H;Xg/=W
@functools.lru_cache(4)
def quadro(n,i):
    m=MET[n];i=min(max(i,m['i0']),m['i1'])
    p=f'ex/{n}/{i:04d}.jpg'
    if not os.path.exists(p):p=f'ex0/{n}/{i:04d}.jpg'                       # provisório, sem ampliação
    if not os.path.exists(p):p=sorted(glob.glob(f'ex/{n}/0*.jpg'))[-1]
    return lin(p)
DIS=None
def meio(a,b,t):
    """quadro intermediário por fluxo óptico: câmera lenta sem tranco"""
    global DIS
    DIS=DIS or cv2.DISOpticalFlow_create(1);h,w=a.shape[:2];e=480/w;g=[np.uint8(cv2.resize(x,None,fx=e,fy=e,interpolation=3).clip(0,1)@LUM*255) for x in(a,b)]
    f=cv2.resize(G(DIS.calc(g[0],g[1],None),2),(w,h))/e;r=cv2.resize(G(DIS.calc(g[1],g[0],None),2),(w,h))/e;y,x=np.mgrid[:h,:w].astype('f4')
    A=cv2.remap(a,x-f[...,0]*t,y-f[...,1]*t,1,borderMode=1);B=cv2.remap(b,x-r[...,0]*(1-t),y-r[...,1]*(1-t),1,borderMode=1);return A*(1-t)+B*t
def pos(n,k,curva=None):
    """k: quadro dentro da cena -> (índice fracionário na filmagem, recorte)"""
    _,_,a,b,t0,t1,(r0,r1),_=CE[n];u=k/(b-a);v=curva(u) if curva else u;m=MET[n];return (t0+(t1-t0)*v)*m['fp'],[r0[i]+(r1[i]-r0[i])*u for i in range(3)]
def matriz(n,r,z=1.,cx=.5,cy=.5,rot=0.):
    m=MET[n];e=W/(r[2]*m['esc']);M=np.vstack([mat(0,0,e,0,(r[0]-m['x0'])*m['esc'],(r[1]-m['y0'])*m['esc']),[0,0,1]]);Z=np.vstack([mat(cx*W,cy*H,z,rot,cx*W,cy*H),[0,0,1]]);return (Z@M).astype('f4')
def cena(n,k,z=1.,cx=.5,cy=.5,rot=0.,curva=None,liso=True):
    q,r=pos(n,k,curva);i=int(q);t=q-i;M=matriz(n,r,z,cx,cy,rot);w=lambda a:cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_CUBIC if M[0,0]>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    a=quadro(n,i)
    if liso and .12<t<.88:a=meio(a,quadro(n,i+1),t)
    elif t>=.88:a=quadro(n,i+1)
    im=np.clip(w(a),0,1)
    if n in('riscos','luz','capo') or (CE[n][7]==0 and M[0,0]>1.3):im=im+(im-G(im,2.2))*.45                      # definição nos recortes de 1080p
    return im,M,q
# ---------- carro apagado (simulado): reflexo espalhado, preto lavado, poeira e marcas d'água presas na lataria ----------
@functools.lru_cache(1)
def poeira():
    r=np.random.default_rng(3);h,w=3000,2600;a=cv2.resize(ruido(h//40,w//40,2,1),(w,h),interpolation=2);a/=a.std();b=cv2.resize(ruido(h//8,w//8,1.2,2),(w,h));b/=b.std();c=G(r.normal(0,1,(h,w)).astype('f4'),.8);c/=c.std()
    p=np.clip(.62+.17*a+.10*b+.07*c,0,1.3);o=np.zeros((h,w),'f4')
    n1=ruido(h,w,5,41);n1/=n1.std();n2=ruido(h,w,5,42);n2/=n2.std();yy,xx=np.mgrid[:h,:w].astype('f4')
    for _ in range(1500):                                                    # pingos secos: miolo fraco, borda irregular
        x,y,s=r.integers(60,w-60),r.integers(60,h-60),r.uniform(3,13);t=np.zeros((60,60),'f4');cv2.ellipse(t,(30,30),(int(s),int(s*r.uniform(.6,1))),r.uniform(0,180),0,360,1.,-1,cv2.LINE_AA);t=G(t,1.6);o[y-30:y+30,x-30:x+30]+=(t*.55+np.clip(t-G(t,2.6),0,1)*.8)*r.uniform(.25,1.)
    for _ in range(150):                                                     # escorridos de chuva suja
        x,y,L=r.integers(20,w-20),r.integers(0,h-700),r.uniform(120,620);cv2.line(o,(int(x),int(y)),(int(x+r.normal(0,9)),int(y+L)),float(r.uniform(.12,.5)),int(r.integers(2,7)),cv2.LINE_AA)
    o=cv2.remap(G(o,1.),xx+n1*4,yy+n2*4,1,borderMode=1)*np.clip(.55+.5*a,.05,1.3)
    s=(r.random((h,w))>.9993).astype('f4');s=G(s,1.)*3.2
    return np.dstack([p,o,s])
PNEU={'rua1':(80,(430,1800),(350,350)),'rua2':(180,(190,1790),(330,350))}
def sem_letras(im,n,q,M):
    if n not in PNEU:return im
    f0,c,r=PNEU[n];k0=f0-CE[n][2];q0,r0=pos(n,k0);z0=1.0+.05*k0/97 if n=='rua1' else 1.02+.05*k0/73;M0=matriz(n,r0,z0);h=np.load(f'ex/{n}_h.npy');ix=lambda q:min(max(int(round(q))-MET[n]['i0'],0),len(h)-1);T=M@h[ix(q)]@np.linalg.inv(M0@h[ix(q0)])
    m=np.zeros((H,W),'f4');cv2.ellipse(m,c,r,0,0,360,1.,-1);m=G(cv2.warpPerspective(m,T.astype('f4'),(W,H)),12);y=im@LUM;K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33));o=G(cv2.morphologyEx(im.astype('f4'),cv2.MORPH_OPEN,K),4)
    m=m*(1-sm(G(cv2.dilate(cv2.erode(y,K),K),6),.22,.34));return im*(1-m[...,None])+(o+(im-G(im,1.5))*.0)*m[...,None]
def carro_mask(im):
    y=G(cv2.resize(im@LUM,(W//3,H//3),interpolation=3),3);m=1-sm(y,.50,.72);return cv2.resize(m,(W,H))
def fosco(im,n,q,M,k):
    """k: 0 brilhando .. 1 apagado (número ou mapa)"""
    h=np.load(f'ex/{n}_h.npy');i=min(max(int(round(q))-MET[n]['i0'],0),len(h)-1);T=M@h[i]@np.float32([[1,0,-500],[0,1,-400],[0,0,1]])
    d=cv2.warpPerspective(poeira(),T.astype('f4'),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT);m=carro_mask(im);y=(im@LUM)[...,None]
    b=G(im,15)*.55+G(im,44)*.45;by=(b@LUM)[...,None];b=by+(b-by)*.45;b=.055+b*.66;det=(im-G(im,6))*.80                        # reflexo sem nitidez; frisos continuam
    luz=np.clip(by*1.35+.16,0,1);po=np.float32([.60,.665,.71])*luz
    a=np.clip((d[...,:1]-.30)*.72,.03,.62);o=(b+det)*(1-a)+po*a+(d[...,1:2]*.20+d[...,2:]*.20)*luz
    kk=(k*m)[...,None] if isinstance(k,np.ndarray) else (k*m)[...,None];return im*(1-kk)+o*kk
def brilhante(im):
    """a mesma filmagem com contraste de pintura polida"""
    y=(im@LUM)[...,None];m=carro_mask(im)[...,None];o=.5+(im-.5)*1.32-.085+(im-G(im,24))*.16;o=np.clip(o,0,2);return im*(1-m*.9)+o*m*.9
# ---------- cor ----------
def antes(im):
    y=(im@LUM)[...,None];o=y+(im-y)*.62;o=o*np.float32([.93,.99,1.035])*1.03+.012;return o
def depois(im,ex=1.,sat=.8,roxo=.07,cont=1.14):return cor(im,ex,sat,roxo,cont)
def grao(im,f,s=.013):
    r=np.random.default_rng(f%7+90);g=cv2.resize(r.normal(0,1,(H//2,W//2)).astype('f4'),(W,H));return im+g[...,None]*s*(1.1-np.clip(im@LUM,0,1)[...,None]*.7)
# ---------- texto ----------
_sb={}
def sp_som(tx,t,w,arq):
    k=(tx,t,w,arq)
    if k not in _sb:_sb[k]=sombra(texto(tx,t,w,arq=arq),16,.62,6)
    return _sb[k]
def caixa(L,A,c=ROXO,r=10):
    k=('cx',int(L),int(A),tuple(c),r)
    if k not in _sb:
        im=Image.new('L',(int(L)*2+8,int(A)*2+8),0);ImageDraw.Draw(im).rounded_rectangle((4,4,int(L)*2+4,int(A)*2+4),r*2,fill=255);a=np.float32(im)/255;_sb[k]=np.dstack([a*c[0],a*c[1],a*c[2],a])
    return _sb[k]
def lg(tx,t,arq='mon',w=800):return texto(tx,t,w,arq=arq).shape[1]/2-60
def legenda(im,linhas,f,fim,x=72,y=1210,t=88,ap=None):
    """linhas: [[(palavra, quadro em que é falada, destaque?), ...], ...]; cada palavra entra quando a voz diz"""
    if f>=fim+3:return im
    s=0 if f<fim else cl((f-fim+1)/3);esp=t*.27
    for j,l in enumerate(linhas):
        X=x;Y=y+j*t*1.24-46*ent(s)
        for tx,f0,d in l:
            L=lg(tx,t);k=f-f0+2
            if k>0:
                q=sai(k/7);a=cl(k/2.5)*(1-s);dy=30*(1-q)
                if ap:a*=ap(f)
                if d:
                    c=caixa(L+34,t*1.12);u=sai(k/8);im=poe(im,c,mat(X-17,Y-t*.90+dy,.5,0,4,4,ex=.5*u),a)
                else:im=poe(im,sp_som(tx,t,800,'mon'),mat(X,Y+3+dy,.5,0,120,t*ASC+60),a)
                im=poe(im,texto(tx,t,800,arq='mon'),mat(X,Y+dy,.5,0,60,t*ASC),a)
            X+=L+(esp if not d else esp+16)
    return im
def etapa(im,num,tx,k,dur):
    """nome da etapa no corte: barra roxa cresce, palavra sobe por trás"""
    if k<0:return im
    s=cl((k-dur+4)/4);q=sai((k+1)/7);y=1290;h=78;im=poe(im,caixa(9,h,ROXO,2),mat(72,y-h+9,.5,0,4,4,ex=.5),q*(1-s));L=lg(tx,78,'arq',900) if 0 else larg(tx,78)
    sp=texto(tx,78);sh=sombra(sp,14,.6) if ('e',tx) not in _sb else _sb[('e',tx)];_sb[('e',tx)]=sh;dx=-46*(1-q)
    m=np.ones((H,W),'f4');m[:,98:]=0;im=poe(im,sh,mat(104+dx,y+4,.5,0,120,78*ASC+60),q*(1-s),mask=m);return poe(im,sp,mat(104+dx,y,.5,0,60,78*ASC),cl((k+1)/3)*(1-s),mask=m)
def aviso(im,tx='projeto demonstrativo • marca fictícia'):
    L=lg(tx,34,w=700);c=caixa(L+44,56,PRETO,28);x=(W-L)/2;im=poe(im,c,mat(x-22,1433,.5,0,4,4),.66);return poe(im,texto(tx,34,700,arq='mon'),mat(x,1473,.5,0,60,34*ASC),.97)
# ---------- transições ----------
def chicote(im,k,n,ang=0,f=150):
    """k<0 saindo, k>=0 entrando"""
    u=1-abs(k+.5)/n
    return borra(im,ang,f*u**1.6) if u>0 else im
def inp(im,m):
    a=cv2.inpaint(np.uint8(cv2.resize(im,(W//3,H//3),interpolation=3)*255),np.uint8(cv2.resize(m,(W//3,H//3))>.1)*255,6,cv2.INPAINT_TELEA);m=G(np.clip(m*1.5,0,1),3)[...,None];return im*(1-m)+np.float32(cv2.resize(a,(W,H)))/255*m
def soco(im,k,f=.10,n=6):
    if k>=n:return im
    q=1-sai((k+.6)/n);im=zoom(im,1+f*q);return zoomborra(im,f*q*.8,n=7) if k<4 else im
def clarao(im,k,a=.8,n=5):return im if k<0 or k>=n else im+a*(1-k/n)**2*np.float32([1,.93,.97])
def sol(im,k,x,y,f):
    d=np.sqrt((Xg-x)**2+((Yg-y)*16/9)**2);o=np.exp(-(d/.045)**2)*2.2+np.exp(-d/.10)*1.25+np.exp(-d/.42)*.62;an=np.arctan2((Yg-y)*16/9,Xg-x);o+=np.exp(-d/.26)*.30*np.clip(np.cos(an*7+.6)*np.cos(an*4+k*.02),0,1)
    im=im+o[...,None]*np.float32([.72,.93,1.06])*f
    for t,r,c in((.55,.035,(.5,.5,1)),(.95,.075,(1,.55,.75)),(1.25,.03,(.7,.9,1))):
        X=x+(.5-x)*2*t;Y=y+(.5-y)*2*t;e=np.sqrt((Xg-X)**2+((Yg-Y)*16/9)**2);im=im+(sm(-e,-r*1.1,-r*.9)*.085*f)[...,None]*np.float32(c)
    return im
def ret(im,x,y,k,tx,dx,dy):
    """marca de inspeção: mira que fecha no ponto + etiqueta com linha"""
    if k<0:return im
    q=sai((k+1)/9);r=58+70*(1-q);o=np.zeros((H,W),'f4');P=lambda a:tuple(int(round(v*8)) for v in a);a=cl((k+1)/3)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):
        c=(x+sx*r,y+sy*r)
        for d in((-sx*24,0),(0,-sy*24)):cv2.line(o,P(c),P((c[0]+d[0],c[1]+d[1])),1.,5,cv2.LINE_AA,3)
    im=im*(1-G(o,5)[...,None]*.5);im=im*(1-o[...,None]*a)+BRANCO*o[...,None]*a;L=lg(tx,36,w=700)
    if k>6:u=sai((k-6)/7);X=x-60;im=poe(im,caixa(L+40,60,ROXO,8),mat(X,y+dy-30,.5,0,4,4,ex=.5*u),1.);im=poe(im,texto(tx,36,700,arq='mon'),mat(X+20,y+dy+13,.5,0,60,36*ASC),cl((k-8)/4))
    return im
# ---------- conversa na tela do celular ----------
def _f(t,w,a='mon'):return fonte(t,w,arq=a)
FOTO=None
def tela(f):
    global FOTO
    w,h=600,1480;im=Image.new('RGB',(w,h),(238,233,248));d=ImageDraw.Draw(im);d.rectangle((0,0,w,176),fill=(250,249,252));d.line((0,176,w,176),fill=(218,212,230),width=2)
    d.ellipse((28,86,104,162),fill=(18,14,22));d.text((66,124),'GE',(255,255,255),font=_f(30,800),anchor='mm');d.text((122,110),'Garagem Espelho',(20,16,26),font=_f(33,800),anchor='lm');d.text((122,146),'online',(122,54,255),font=_f(24,600),anchor='lm')
    if FOTO is None and os.path.exists('foto.jpg'):FOTO=Image.open('foto.jpg').convert('RGB')
    def bolha(x0,y0,x1,y1,c,k,lado):
        q=mola(k/9,2.0,6) if k<14 else 1;q=max(0,q);ax=x1 if lado else x0;ay=y1;return (ax+(x0-ax)*q,ay+(y0-ay)*q,ax+(x1-ax)*q,ay+(y1-ay)*q),q
    k=f-949;sob=lambda a,b:sai(a/10)*b
    dy=-sob(f-1005,0) if f>=1005 else 0
    if k>=0:
        r,q=bolha(150,206,572,560,0,k,1);d.rounded_rectangle(r,28*q,fill=(122,54,255))
        if FOTO and r[2]-r[0]>40:g=FOTO.resize((max(1,int((r[2]-r[0])-20*q)),max(1,int((r[3]-r[1])-20*q))));mk=Image.new('L',g.size,0);ImageDraw.Draw(mk).rounded_rectangle((0,0,*g.size),20*q,fill=255);im.paste(g,(int(r[0]+10*q),int(r[1]+10*q)),mk)
    k=f-974
    if k>=0:
        r,q=bolha(196,578,572,652,0,k,1);d.rounded_rectangle(r,28*q,fill=(122,54,255));
        if q>.8:d.text(((r[0]+r[2])/2,(r[1]+r[3])/2),'Ele tá assim hoje',(255,255,255),font=_f(33,700),anchor='mm')
    k=f-990
    if 0<=k<24:
        d.rounded_rectangle((28,676,152,740),30,fill=(255,255,255))
        for i in range(3):b=6*max(0,np.sin((k-i*3)*.45));d.ellipse((56+i*28,700-b,70+i*28,714-b),fill=(150,140,165))
    k=f-1014
    if k>=0:
        r,q=bolha(28,676,470,800,0,k,0);d.rounded_rectangle(r,28*q,fill=(255,255,255))
        if q>.8:d.text((r[0]+26,r[1]+38),'Recebi a foto!',(20,16,26),font=_f(33,700),anchor='lm');d.text((r[0]+26,r[1]+84),'Vou olhar a pintura.',(20,16,26),font=_f(33,600),anchor='lm')
    d.rounded_rectangle((24,1330,576,1404),37,fill=(255,255,255));d.text((56,1367),'Mensagem',(160,152,172),font=_f(28,600),anchor='lm');return np.float32(np.asarray(im)[...,::-1])/255
FQ=np.load('ex/fone_q2.npy')
def fone(f):
    k=f-935;q,r=pos('fone',k);z=1.2+.3*(1-sai((k+1)/34))+.03*k/180;im,M,q=cena('fone',k,z,.36,.27);S=np.float32([[1,0,0],[0,1,104*sai((k+1)/34)],[0,0,1]]);im=cv2.warpPerspective(im,S,(W,H),borderMode=cv2.BORDER_REFLECT);M=S@M
    i=q-MET['fone']['i0'];j=min(int(i),len(FQ)-2);C=FQ[j]*(1-(i-j))+FQ[j+1]*(i-j);C=cv2.perspectiveTransform(C[None],M)[0];g=im.min(2)
    im=im*np.float32([1.0,.96,1.0]);im=cor(im,.92,.72,.075,1.10)
    T=cv2.getPerspectiveTransform(np.float32([[0,0],[600,0],[600,1480],[0,1480]]),C.astype('f4'));s=cv2.warpPerspective(tela(f),T,(W,H),flags=cv2.INTER_AREA,borderMode=1);D=np.zeros((H,W),'f4');cv2.fillConvexPoly(D,np.round(C*8).astype(int),1.,cv2.LINE_AA,3)
    m=sm(g,.42,.70)*G(cv2.dilate(D,np.ones((5,5))),1);b=np.clip(g/.84,0,1.08)[...,None];o=im*(1-m[...,None])+s*b*m[...,None]
    return o,C
# ---------- marca: carro final com emblema apagado, letreiro atrás do teto e reflexo no chão ----------
FF=sorted(glob.glob('../pa/pr/final/0*.jpg'));EMB=np.load('../pa/pr/emb.npy')
def carro(k,z=1.):
    i=min(k,len(FF)-1);a=lin(FF[i]);x,y=EMB[i];y0,y1,x0,x1=y-44,y+13,x-80,x+80
    t=G(a[y0-3:y0+1,x0:x1].mean(0)[None],6);b=G(np.minimum(np.median(a[y1-3:y1,x0:x1],1),np.median(a[y0-3:y0+1,x0:x1],1).mean(0))[-2:].min(0)[None,None].repeat(x1-x0,1),6);u=np.linspace(0,1,y1-y0,dtype='f4')[:,None,None];p=t*(1-u)+b*u
    g=np.zeros((y1-y0,x1-x0),'f4');g[4:,8:-8]=1;g=G(g,1.6)[...,None];a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-g)+p*g;m=np.float32(cv2.imread(FF[i].replace('/0','/m0').replace('.jpg','.png'),0))/255;return zoom(a,z,.5,.62),zoom(m,z,.5,.62)
def letreiro(im,m,k):
    q=sai((k+1)/12);ac=1. if k>9 else (1.,.15,.9,.3,1,.75,1,.9,1,1)[k];o=np.zeros((H,W,4),'f4')
    for tx,t,y in(('GARAGEM',150,690),('ESPELHO',159,850)):
        while larg(tx,t)>900:t-=1
        o=poe_rgba(o,texto(tx,t),mat(W/2,y+18*(1-q),.5,0,larg(tx,t)+60,t*ASC))
    a=o[...,3]*(1-np.clip(m*1.2,0,1));g=G(a,14)*.55+cv2.resize(G(cv2.resize(a,(W//4,H//4),interpolation=3),18),(W,H))*1.1;im=im+(g*ac)[...,None]*np.float32([1.,.28,.55])*.85;im=im*(1-a[...,None]*ac)+np.float32([1.,.97,.985])*a[...,None]*ac
    r=G(np.flipud(o[...,3]),5);T=np.float32([[1,0,0],[0,.55,1010]]);r=cv2.warpAffine(r,T,(W,H));r=cv2.blur(r,(3,61))*(1-np.clip(m*1.3,0,1))*sm(Yg,.80,.86);return im+(r*ac*.55)[...,None]*np.float32([1,.42,.62])
def poe_rgba(o,sp,M):
    s=cv2.warpAffine(sp,M.astype('f4'),(W,H),flags=cv2.INTER_AREA);return o*(1-s[...,3:])+s
_lg=None
def assina(im,x,y,h,a):
    global _lg
    if _lg is None:_lg=np.float32(cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',-1))/255;k=np.argwhere(_lg[...,3]>.05);_lg=_lg[k[:,0].min():k[:,0].max()+1,k[:,1].min():k[:,1].max()+1];_lg[...,:3]*=_lg[...,3:]
    tx='edição por';L=lg(tx,30,w=600);e=h/_lg.shape[0];w=L+22+_lg.shape[1]*e;x0=(W-w)/2;im=poe(im,caixa(w+56,h+34,PRETO,30),mat(x0-28,y-17,.5,0,4,4),.72*a);im=poe(im,texto(tx,30,600,arq='mon'),mat(x0,y+h/2+11,.5,0,60,30*ASC),a);s=cv2.resize(_lg,None,fx=e,fy=e,interpolation=cv2.INTER_AREA);return poe(im,s,mat(x0+L+22,y,1.),a)
# ---------- quadro ----------
SIM='projeto demonstrativo • antes e depois simulado'
def quadro_final(f):
    n=next(c[0] for c in CENAS if c[2]<=f<c[3]);a,b=CE[n][2],CE[n][3];k=f-a;av='projeto demonstrativo • marca fictícia';u=k/(b-a)
    if n=='rua1':
        im,M,q=cena(n,k,1.0+.05*u,.5,.5);im=sem_letras(im,n,q,M);d=(Xg*.8+Yg*.55)-(-.25+1.75*io((f-58)/18));bz=1-sm(d,-.10,.02) if f>=57 else np.zeros((H,W),'f4');dep=np.maximum(sm(np.float32(f),84,97)*0,0)
        A=antes(fosco(im,n,q,M,1.)) if f<78 else 0;B=depois(brilhante(im),1.06,.95,.035,1.10) if f>=57 else 0
        im=A if f<57 else B if f>=78 else A*(1-bz[...,None])+B*bz[...,None]
        if 57<=f<80:g=np.exp(-(d/.035)**2)*.75+np.exp(-(d/.16)**2)*.28;im=im+(g*(.35+carro_mask(im)*.65))[...,None]*np.float32([1.,.95,.98])
        im=halo(im,.22,.75);im=vinheta(im,.30);im=grad_baixo(im,.42);av=SIM
        im=legenda(im,[[('Você',3,0),('lembra',10,0)],[('de',22,0),('quando',25,0)]],f,30,t=112,y=1160);im=legenda(im,[[('seu',34,0),('carro',41,0)],[('brilhava',48,0)]],f,61,t=112,y=1160);im=legenda(im,[[('assim?',65,1)]],f,92,t=150,y=1230)
        if f>=93:im=chicote(im,f-97,4,90,130)
    elif n=='tempo':
        im,M,q=cena(n,k,1.04+.04*u,.6,.5,liso=False);w=sm(Xg,.30,.42)*(1-sm(Xg,.72,.80));im=im*(1-w[...,None])+borra(im,90,46)*w[...,None];im=antes(im)*np.float32([.86,.98,1.06]);im=vinheta(im,.35);im=grad_baixo(im,.45);im=chicote(im,k,4,90,130);im=legenda(im,[[('O',97,0),('tempo,',99,0)]],f,121,t=112,y=1230)
    elif n=='sol':
        im,M,q=cena(n,k,1.05+.12*sai((k+1)/16),.3,.3,liso=False);im=antes(im)*.92;im=sol(im,k,.27+.004*k,.20,.55+.75*sai((k+1)/9));im=vinheta(im,.3);im=grad_baixo(im,.6);im=soco(im,k,.08);im=legenda(im,[[('o',122,0),('sol',124,0)]],f,137,t=112,y=1230)
    elif n=='esponja':
        im,M,q=cena(n,k,1.16+.05*u,.5,.45,liso=False);im=antes(np.clip(im*1.35,0,None));y_=(im@LUM)[...,None];im=y_+(im-y_)*.85;im=vinheta(im,.35);im=grad_baixo(im,.5);im=soco(im,k,.09);im=legenda(im,[[('e',134,0),('a',137,0),('lavagem',140,0)],[('errada',156,0)]],f,171,t=104,y=1160)
    elif n=='rua2':
        im,M,q=cena(n,k,1.02+.05*u);t=(f-176)/46;im=sem_letras(im,n,q,M);rz=mancha();km=np.clip((t*1.5-rz*.9-(Yg*.0))/.28,0,1).astype('f4');A=antes(fosco(im,n,q,M,1.));B=depois(brilhante(im),1.06,.95,.035,1.10);km=km[...,None];im=B*(1-km)+A*km
        im=halo(im,.2*(1-cl(t)),.75);e=1-.94*sm(np.float32(f),224,241);im=vinheta(im,.32+.3*cl((f-215)/20))*e;im=grad_baixo(im,.45);av=SIM
        ap=lambda f:1-.80*sm(np.float32(f),196,226) if f<228 else .2*(1-cl((f-228)/8))
        im=legenda(im,[[('vão',172,0),('apagando',174,1)]],f,193,t=112,y=1160);im=legenda(im,[[('ele',196,0),('aos',200,0)],[('poucos.',206,0)]],f,238,t=112,y=1160,ap=lambda f:1-.85*sm(np.float32(f),212,234))
    elif n=='garagem':
        im,M,q=cena(n,k,1.10-.06*sai(u),.5,.5);L=(1.35,.35,.12,1.2,.45,1.3,1.05)[k] if k<7 else 1.;im=cor(im,2.35*L,.55,.16*L,1.10);im=halo(im,.45,.7);im=vinheta(im,.35);im=grad_baixo(im,.55)
        im=legenda(im,[[('Aqui,',245,0)]],f,262,t=112,y=1230);im=legenda(im,[[('cada',266,0),('carro',277,0)],[('passa',289,0),('por',296,0)]],f,298,t=104,y=1160)
        if f>=292:im=chicote(im,f-296,4,0,120)
    elif n=='riscos':
        im,M,q=cena(n,k,1.06+.05*u,.55,.42);im=depois(im,1.12,.5,.08,1.15);im=halo(im,.3,.7);im=vinheta(im,.4);im=grad_baixo(im,.5);im=chicote(im,k,4,0,120)
        im=ret(im,735-10*u,650,k-6,'riscos finos',0,-112);im=ret(im,330-10*u,905,k-19,'marca de lavagem',0,112)
        im=legenda(im,[[('por',296,0),('inspeção',301,1)]],f,314,t=104,y=1230);im=legenda(im,[[('antes',318,0),('de',327,0)],[('qualquer',334,0)]],f,343,t=104,y=1160)
    elif n=='luz':
        im,M,q=cena(n,k,1.02+.05*u,.4,.6);x=-.15+1.3*io(u*1.05);v=np.exp(-((Xg+.22*Yg-.11-x)/.10)**2);gl=im@LUM;e=np.abs(cv2.Sobel(G(gl,1.6),5,1,0))+np.abs(cv2.Sobel(G(gl,1.6),5,0,1));im=depois(im,1.12,.45,.07,1.15)
        im=im*(1+.9*v[...,None])+(np.clip(e*1.3,0,1)*v)[...,None]*np.float32([1.,.32,.62])*1.3+(v*.10)[...,None]*ROXO;im=halo(im,.4,.7);im=vinheta(im,.4);im=grad_baixo(im,.5);im=soco(im,k,.07)
        im=legenda(im,[[('produto',345,0)],[('encostar',359,0)]],f,367,t=104,y=1160);im=legenda(im,[[('na',371,0),('pintura.',374,0)]],f,386,t=104,y=1230)
    elif n=='espuma':
        im,M,q=cena(n,k,1.04+.06*u,.4,.6,liso=False);h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);v=G((((h[...,0]>40)&(h[...,0]<100)&(h[...,1]>.22)&(h[...,2]>.12)&(Yg<.42)&(Xg>.4)).astype('f4')),3);v=np.clip(cv2.dilate(v,np.ones((9,9)))*2,0,1)[...,None];im=inp(im,v[...,0])
        im=depois(im,.92,.55,.07,1.12);im=halo(im,.18,.8);im=vinheta(im,.38);im=grad_baixo(im,.45);im=clarao(soco(im,k,.14),k,.55,5);im=etapa(im,1,'ESPUMA',k-2,b-a-2)
    elif n=='mao':
        im,M,q=cena(n,k,1.03+.05*u,liso=False);im=depois(im,1.55,.8,.09,1.12);im=vinheta(im,.4);im=grad_baixo(im,.5);im=soco(im,k,.12);im=etapa(im,2,'LAVAGEM',k-2,b-a-2)
    elif n=='lixa':
        im,M,q=cena(n,k,1.03+.05*u,liso=False);im=depois(im+.10*np.sqrt(np.clip(im,0,1)),1.12,.8,.08,1.04);im=halo(im,.2,.75);im=vinheta(im,.4);im=grad_baixo(im,.5);im=soco(im,k,.12);im=etapa(im,3,'CORREÇÃO',k-2,b-a-2)
    elif n=='rua3':
        im,M,q=cena(n,k,1.02+.04*u);d=(Xg*.9+Yg*.35)-(-.12+1.55*io((f-522)/22));bz=1-sm(d,-.015,.005)
        A=antes(fosco(im,n,q,M,1.));B=depois(brilhante(im),1.06,.95,.035,1.10);im=A*(1-bz[...,None])+B*bz[...,None]
        if 520<f<547:g=np.exp(-(d/.007)**2)*.95+np.exp(-(d/.05)**2)*.32;im=im+g[...,None]*np.float32([1.05,.72,.90])
        im=halo(im,.2,.75);im=vinheta(im,.3);im=grad_baixo(im,.45);im=soco(im,k,.08);av=SIM
        im=legenda(im,[[('O',502,0),('resultado',512,0)]],f,520,t=108,y=1230);im=legenda(im,[[('não',524,0),('é',529,0)],[('milagre.',531,0)]],f,556,t=112,y=1160)
    elif n=='polir':
        im,M,q=cena(n,k,1.03+.05*u,.6,.4,liso=False);im=depois(im,1.05,.8,.07,1.14);im=vinheta(im,.4);im=grad_baixo(im,.5);im=soco(im,k,.12);im=legenda(im,[[('É',560,0),('técnica,',564,1)]],f,593,t=112,y=1230)
    elif n in('pincel','duto'):
        im,M,q=cena(n,k,1.04+.05*u,liso=False);im=depois(im,1.25 if n=='pincel' else 1.12,.7,.07,1.12);im=vinheta(im,.4);im=grad_baixo(im,.5);im=soco(im,k,.12);im=legenda(im,[[('etapa',593,0)],[('por',605,0),('etapa,',610,0)]],f,627,t=112,y=1160)
    elif n=='pano':
        im,M,q=cena(n,k,1.03+.06*u,.6,.5);im=depois(im,2.1,.6,.12,1.10);im=halo(im,.4,.7);im=vinheta(im,.38);im=grad_baixo(im,.5);im=soco(im,k,.06);im=legenda(im,[[('sem',632,0),('pressa.',645,0)]],f,673,t=112,y=1230)
    elif n=='console':
        im,M,q=cena(n,k,1.03+.06*u,liso=False);im=depois(im,1.15,.7,.07,1.14);im=halo(im,.35,.7);im=vinheta(im,.4);im=grad_baixo(im,.45);im=soco(im,k,.12);im=etapa(im,4,'INTERIOR',k-2,b-a-2)
    elif n=='capo':
        im,M,q=cena(n,k,1.03+.06*u,liso=False);im=depois(im,1.1,.45,.09,1.16);im=halo(im,.45,.65);im=vinheta(im,.4);im=grad_baixo(im,.45);im=soco(im,k,.12);im=etapa(im,5,'ACABAMENTO',k-2,b-a-2)
    elif n=='chave':
        im,M,q=cena(n,k,1.02+.05*u,.5,.3);im=im*np.float32([.93,.98,1.05]);im=depois(im,.84,.95,.04,1.12);im=vinheta(im,.45);im=grad_baixo(im,.6);im=soco(im,k,.07);im=legenda(im,[[('Você',755,0)],[('entrega',761,0)]],f,768,t=112,y=1160);im=legenda(im,[[('a',772,0),('chave,',775,0)]],f,792,t=112,y=1230)
    elif n=='pega':
        im,M,q=cena(n,k,1.04+.04*u,liso=False);im=im*np.float32([.90,.98,1.06]);im=depois(im,.80,.95,.04,1.16);im=vinheta(im,.45);im=grad_baixo(im,.6);im=soco(im,k,.09);im=legenda(im,[[('e',790,0),('busca',794,0)],[('o',804,0),('carro',809,0)]],f,822,t=112,y=1160)
    elif n=='farol':
        im,M,q=cena(n,k,1.02+.08*u,.45,.4,liso=False,curva=lambda u:u**.9);y_=(im@LUM)[...,None];im=y_*np.float32([1.05,.97,1.02])+(im-y_)*.15;im=np.clip(im-.045*cl(k/20),0,None)*1.05;im=cor(im,1.42,1.,.15,1.24);im=halo(im,.30,.76);im=vinheta(im,.35);im=grad_baixo(im,.55);im=soco(im,k,.08);im=im+.9*ent((k-42)/10)
        im=legenda(im,[[('com',818,0),('cara',825,0)],[('de',835,0),('novo.',839,1)]],f,866,t=112,y=1160)
    elif n=='marca':
        im,m=carro(k,1.0+.05*sai(u));Y=Yg;m=m*np.clip((Y-.46)/.03,0,1)*np.clip((.90-Y)/.03,0,1);im=cor(im,1.35,.55,.20,1.12);im=im+(np.exp(-((Yg-.50)/.16)**2)*(1-m)*.10)[...,None]*ROXO;im=im*(1-(.80*sai((k+1)/8)*sm(Yg,.27,.31)*(1-sm(Yg,.445,.47))*(1-m))[...,None]);im=letreiro(im,m,k);im=halo(im,.35,.75);im=vinheta(im,.32);im=clarao(im,k,1.,9)
        if f>=931:im=chicote(im,f-935,4,90,140)
    else:
        im,C=fone(f);im=vinheta(im,.42);im=im*(1-.62*cl(k/25)*(1-sm(Yg,.10,.30))[...,None]);im=im*(1-.55*cl((f-968)/12)*sm(Yg,.60,.72)[...,None]);im=chicote(im,k,4,90,140)
        for j,(tx,fs) in enumerate((('MANDA A FOTO',(938,945,949)),('DO SEU CARRO',(955,958,963)))):
            t=122
            while larg(tx,t)>W-150:t-=1
            q=sai((f-fs[0]+1)/8);al=cl((f-fs[0]+1)/3)
            if al>0:sp=texto(tx,t);y=352+j*104;sh=sp_som_arq(tx,t);im=poe(im,sh,mat(75,y+5+34*(1-q),.5,0,120,t*ASC+60),al);im=poe(im,sp,mat(75,y+34*(1-q),.5,0,60,t*ASC),al)
        q=f-971
        if q>=0:
            tx='AVALIAÇÃO PELO WHATSAPP';t=39;L=larg(tx,t);A=96;XB=76+(L+84)/2;pul=1+.045*np.exp(-((q-52)/5.)**2)+.03*np.exp(-((q-100)/5.)**2);e=max(0,mola(q/11,1.9,6))*pul if q<22 else pul;c=caixa(L+84,A,ROXO,52);sh=sombra(c,22,.6) if 'sp' not in _sb else _sb['sp'];_sb['sp']=sh
            im=poe(im,sh,mat(XB,1272,.5*e,0,c.shape[1]/2+60,c.shape[0]/2+60),cl(q/3));im=poe(im,c,mat(XB,1262,.5*e,0,c.shape[1]/2,c.shape[0]/2),cl(q/3));im=poe(im,texto(tx,t),mat(XB,1262+t*.355,.5*e,0,L+60,t*ASC),cl(q/3))
        im=assina(im,0,1350,40,sai((f-1005)/12)) if f>=1005 else im
    im=grao(im,f);return np.uint8(np.clip(aviso(im,av),0,1)*255+.5)
def sp_som_arq(tx,t):
    k=('a',tx,t)
    if k not in _sb:_sb[k]=sombra(texto(tx,t),18,.65,8)
    return _sb[k]
def grad_baixo(im,a):return im*(1-a*(np.exp(-((Yg-.66)/.12)**2))[...,None]*(1-.35*Xg[...,None]))
@functools.lru_cache(1)
def mancha():
    a=cv2.resize(ruido(H//60,W//60,1.6,8),(W,H),interpolation=2);b=cv2.resize(ruido(H//14,W//14,1.4,9),(W,H),interpolation=2);r=a/a.std()*.5+b/b.std()*.14-(Yg-.5)*1.1;r=(r-r.min())/(r.max()-r.min());return r
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    if sys.argv[2]=='p':L=range(int(sys.argv[3]),FIM,int(sys.argv[4]))
    else:L=[int(x) for x in sys.argv[2:]]
    for f in L:
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro_final(f),[1,96])
