# 3B salão v2: cabelo e pincel filmados; animação = arco de luz, brilhos e letras
import sys;from monta import *
cv2.setNumThreads(2);X='../sr/x/';L_=np.float32([.11,.59,.30])
CENA=[(0,72),(72,106),(106,140),(140,208),(208,310),(310,450)]
def pos(f):   # quadro de vídeo -> (pasta, posição na filmagem); passo fracionado igual em todos = nitidez constante
    if f<72:return 'h',2.25+f*.5
    if f<106:return 'v',1.25+(f-72)*.5
    if f<140:return 'w',4.25+(f-106)*.37
    if f<208:return 'h',114.25+(f-140)*.5
    if f<310:return 'h',206.25+(f-208)*.5
    return 'h',42.25+(f-310)*.5
yy,xx=np.mgrid[:H,:W].astype('f4')
@functools.lru_cache(6)
def cru(d,i):
    if d!='h':return np.float32(cv2.imread(f'{X}{d}2/{i:04d}.png'))/255
    I=np.float32(cv2.imread(f'{X}h/{i:04d}.png'))/255;a=np.float32(cv2.imread(f'{X}a/{i:04d}.png',0))/255
    m=mangas(I);perto=G(cv2.dilate(cv2.resize(m,(W//4,H//4),interpolation=3),cv2.getStructuringElement(2,(29,29))),2);perto=np.clip(cv2.resize(perto,(W,H))*1.3,0,1);J=G(I,1.);Y=J@L_
    fio=sm_(Y,.42,.56)*(1-sm_((J[...,2]-J[...,1])-(J[...,1]-J[...,0]),.045,.09));m=np.maximum(np.clip(G(cv2.dilate(m,np.ones((9,9))),2)*1.2,0,1),perto*(1-G(np.float32(fio),1.5)));a=a*(1-m)*(1-pele(J,a,i));a=inteira(vaos(I,a,i));return np.dstack([I,lateral(a) if i<213 else a])   # sem braços: só o cabelo no arco
def pele(J,a,i):
    """ponta de dedo na beirada do cabelo: rosada, enquanto o fio é bege"""
    if i>=213:return 0.
    J=G(J,2.);p=np.uint8(((J[...,2]-J[...,1])-(J[...,1]-J[...,0])>.035)&(a>.1)&((xx<330)|(xx>740))&(yy>600)&(yy<930));p=cv2.morphologyEx(p,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)))
    n,l,st,_=cv2.connectedComponentsWithStats(p);fora=cv2.dilate(np.uint8(a<.3),np.ones((13,13)));o=np.zeros((H,W),'f4')
    for j in range(1,n):   # só pedaço grande e encostado no lado de fora
        if 120<st[j,4]<9000 and (fora[l==j]>0).mean()>.25:o[l==j]=1
    return np.clip(G(cv2.dilate(o,cv2.getStructuringElement(2,(11,11))),2.)*1.15,0,1) if o.any() else 0.
def lateral(a):
    """alisa a silhueta na altura dos braços: tira dentes de até ~90 px sem mexer nos fios de dentro"""
    from scipy.ndimage import grey_closing as fe,gaussian_filter1d as g1
    y0,y1=470,1090;b=a[y0:y1]>.5;w=np.arange(y0,y1);w=(sm_(w,490,540)*(1-sm_(w,1000,1080)))[:,None].astype('f4');X_=np.arange(W,dtype='f4')[None]
    if not b.any(1).all():return a
    e=b.argmax(1).astype('f4');d=(W-1-b[:,::-1].argmax(1)).astype('f4')
    e=g1(fe(e,size=91,mode='nearest'),14)+3;d=-g1(fe(-d,size=91,mode='nearest'),14)-3
    c=np.clip((X_-e[:,None])/5+.5,0,1)*np.clip((d[:,None]-X_)/5+.5,0,1);a=a.copy();a[y0:y1]*=1-w*(1-c);return a
def inteira(a):
    """só a peça principal do recorte: farelos soltos e contornos fracos somem"""
    a=np.clip((a-.14)/.82,0,1);b=cv2.morphologyEx(np.uint8(a>.25),cv2.MORPH_OPEN,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(b)
    if n<2:return a
    k=np.uint8(l==1+st[1:,4].argmax());k=cv2.dilate(k,cv2.getStructuringElement(2,(17,17)));return a*np.clip(G(k.astype('f4'),2.5)*1.1,0,1)
def mangas(I):
    """os dois braços: manga vinho (vermelho acima, azul acima do verde); a porta marrom fica de fora"""
    J=G(I,2.5);B,V,R=J[...,0],J[...,1],J[...,2];m=sm_((R-np.maximum(V,B))/(R+.03),.13,.22)*sm_(B-V,-.012,.004)*sm_(R,.10,.16);y=yy;m=m*sm_(y,430,480)*(1-sm_(y,1070,1150))*np.maximum(1-sm_(xx,400,470),sm_(xx,640,700))
    b=np.uint8(m>.45);b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((7,7)));b=cv2.morphologyEx(np.pad(b,40),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41)))[40:-40,40:-40]
    n,l,st,_=cv2.connectedComponentsWithStats(b);b=np.isin(l,[q for q in range(1,n) if st[q,4]>2500]).astype('f4');return np.clip(G(cv2.erode(b,np.ones((3,3))),1.6),0,1)
def vaos(I,a,i):
    """cabelo aberto: nos vãos, só fio e blusa ficam; parede, móvel e mão saem"""
    if not 213<=i<=246:return a
    J=G(I,1.);B,V,R=J[...,0],J[...,1],J[...,2];Y=J@L_;fio=np.maximum(sm_(R-B,-.015,.055),sm_(Y,.76,.86))*sm_(Y,.40,.56)*(1-sm_((R-V)-(V-B),.05,.11));blusa=sm_((R-np.maximum(V,B))/(R+.03),.13,.22)*(1-sm_(Y,.36,.46))
    fora=np.maximum(1-sm_(xx,250,350),sm_(xx,700,800))*sm_(yy,560,660)*(1-sm_(yy,1500,1650));k=np.clip(np.maximum(fio,blusa),0,1);k=1-(1-k)*sv((i-217)/7);mg=np.float32(sm_((R-np.maximum(V,B))/(R+.03),.10,.18)*(1-sm_(Y,.38,.5))*(1-sm_(yy,960,1060)));mg=np.clip(G(cv2.dilate(mg,np.ones((13,13))),3)*1.2,0,1)*np.maximum(1-sm_(xx,180,260),sm_(xx,820,880));esc_=np.float32((1-sm_(Y,.44,.54))*sm_(xx,900,940)*sm_(yy,560,600)*(1-sm_(yy,980,1060)))*(1-sv((i-220)/3));mg=np.maximum(mg,np.clip(G(cv2.dilate(cv2.morphologyEx(esc_,cv2.MORPH_OPEN,np.ones((3,3))),np.ones((17,17))),3)*1.2,0,1));a=a*(1-mg);return a*(1-fora*(1-G(cv2.morphologyEx(G(np.float32(k),2.4),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(15,15))),5.5)))
DF=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);DF.setFinestScale(0)
@functools.lru_cache(3)
def mov(d,i):
    p,q=[cv2.cvtColor(np.uint8(np.clip(cv2.resize(cru(d,k)[...,:3],None,fx=.5,fy=.5,interpolation=3),0,1)*255),6) for k in(i,i+1)]
    A_,B_=DF.calc(p,q,None),DF.calc(q,p,None);s=cru(d,i).shape[1::-1];u=lambda o:cv2.resize(G(o,1.5),s,interpolation=1)*2;return u(A_),u(B_)
def pega(d,t):
    i=int(t);k=t-i;A_,B_=cru(d,i),cru(d,i+1);F,R=mov(d,i);h,w=A_.shape[:2];y,x=np.mgrid[:h,:w].astype('f4');rm_=lambda I,o:cv2.remap(I,x+o[...,0],y+o[...,1],cv2.INTER_CUBIC,borderMode=1)
    a=rm_(A_,-(1-k)*k*F+k*k*R);b=rm_(B_,(1-k)**2*F-k*(1-k)*R);dif=G(abs(a[...,:3]-b[...,:3]).mean(2),2)[...,None];wa=1-k;wa=wa+(float(k<.5)-wa)*np.clip(dif*9-.5,0,1)   # onde não concorda, vale o quadro mais perto
    return np.clip(a*wa+b*(1-wa),0,1)
def zoom(im,z,cx=.5,cy=.42,dx=0,dy=0):
    return cv2.warpAffine(im,np.float32([[z,0,W*cx*(1-z)+dx],[0,z,H*cy*(1-z)+dy]]),(W,H),flags=2,borderMode=1)
@functools.lru_cache(1)
def placa():
    """salão vazio, sem a moça: média dos quadros onde o fundo aparece"""
    n=np.zeros((H//4,W//4,3),'f4');s=np.zeros((H//4,W//4,1),'f4')
    for i in range(3,211,13):
        c=cru('h',i);a=cv2.dilate(cv2.resize(np.maximum(c[...,3],mangas(c[...,:3])),(W//4,H//4),interpolation=3),np.ones((13,13)));k=(a<.03).astype('f4')[...,None];n+=cv2.resize(c[...,:3],(W//4,H//4),interpolation=3)*k;s+=k
    e=lambda g,m:(G(n,g)*m,G(s[...,0],g)[...,None]*m);T_=[(n,s),e(6,.02),e(30,.001),e(90,1e-4)];p=sum(t[0] for t in T_)/(sum(t[1] for t in T_)+1e-6);return cv2.resize(G(p,2.5),(W,H),interpolation=2)
@functools.lru_cache(4)
def arco(z):
    p=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(p);x0,x1,y0=108,972,150;d.rounded_rectangle((x0*2,y0*2,x1*2,H*2+900),x1-x0,outline=255,width=14);o=np.float32(p.resize((W,H),3))/255;return o,G(o,5),G(o,26),G(o,90)
def fundo(luz,z):
    """luz: mapa HxW ou número = quanto o arco está aceso"""
    b=placa();Y=(b@L_)[...,None];b=Y**1.15*np.float32([.30,.27,.46])*1.05+b*np.float32([.12,.08,.14]);l=luz if np.ndim(luz) else np.full((H,W),luz,'f4');lb=G(l,60) if np.ndim(luz) else l
    a,b1,b2,b3=arco(1);b=b*(.55+.45*lb[...,None]);b=b+((a*.95+b1*.9)*l+(b2*1.6+b3*2.2)*lb)[...,None]*OUR*np.float32([.74,.92,1.])*.94+a[...,None]*np.float32([.10,.13,.20])*(1-l[...,None])   # apagado: só o metal
    e=np.exp(-(((Xg-.5)/.42)**2+((Yg-.36)/.30)**2))*lb;return zoom(b+e[...,None]*np.float32([.10,.13,.26]),z)
def cabelo_m(I,a):
    mx=I.max(2);v=(I[...,2]-I[...,1])/(mx+1e-3);y=yy/H;c=1-sm_(G(v,2),.26,.40);return G(np.float32(c*np.clip(a*1.1,0,1)*(1-sm_(y,.855,.885))),2.2)
def loiro(I):
    """textura intacta: gama fecha as sombras entre os fios, tom mel; tira só o azulado das pontas"""
    I=np.clip(I,0,1);c=I**1.7*np.float32([.70,.89,1.07])*1.01;az=np.clip((I[...,0]-I[...,2]*.90)*7,0,.85)[...,None];g=(c@L_)[...,None]*np.float32([.72,.94,1.20]);return c*(1-az)+g*az
def apagado(I):
    Y=(I@L_)[...,None];return Y**1.35*np.float32([.17,.25,.36])+I*Y*np.float32([.05,.07,.08])
_r=np.random.default_rng(5);_fi=cv2.resize(cv2.GaussianBlur(_r.normal(0,1,(1,W)).astype('f4'),(0,0),9),(W,H));_fi/=_fi.std()
def linha(c):return c+46*np.sin(xx/170+.6)+_fi*20
def moca(f,t,c,sentido=1,lz=1.,ex=0.,zf=1.,dy=0,zm=1.):
    """c = altura da linha de luz (None = toda acesa). sentido 1: aceso acima; -1: a luz vai embora por baixo"""
    d=pega('h',t);I,a=d[...,:3],d[...,3];h=cabelo_m(I,a)[...,None];Y=(I@L_)[...,None];roupa=I*np.float32([.50,.42,.60])
    if c is None:cab=loiro(I);q=np.ones((H,W),'f4');b=None
    else:
        lin=linha(c);q=1-sm_(yy,lin-190,lin+70)
        if sentido<0:q=1-q
        cab=apagado(I)*(1-q[...,None])+loiro(I)*q[...,None];b=np.exp(-((yy-lin+40)/95)**2);cab=cab+b[...,None]*Y**2.2*np.float32([.08,.24,.42])*.62
    if np.ndim(ex):cab=cab*(1+.24*ex[...,None]*np.clip(Y*2-.7,0,1))   # brilho que passa: só levanta o que já é claro
    fg=roupa*(.62+.38*np.float32(q)[...,None] if c is not None else 1.)*(1-h)+cab*h;k=np.clip(a,0,1)
    if zm!=1 or dy:fg,k,h=[zoom(v,zm,cy=.12,dy=dy) for v in(fg,k,h[...,0])];h=h[...,None]
    bg=fundo(lz,zf);k=k[...,None];im=bg*(1-k)+fg*k
    if b is not None:im=im+G(np.float32(b*h[...,0]),70)[...,None]*OUR*.16
    return im
def pincel(f):
    d,t=pos(f);I=pega(d,t);h0=I.shape[0]*W/I.shape[1];u=(f-72)/34 if d=='v' else (f-106)/34
    cx,cy,z,fx,fy=(.42,.30,1.10,.42,.34) if d=='v' else (.50,.40,1.12,.50,.38);z*=1+.035*u;s=z*W/I.shape[1]
    I=np.clip(cv2.warpAffine(I,np.float32([[s,0,W*.5-W*cx*z],[0,s,H*.36-h0*cy*z]]),(W,H),flags=3 if s<1 else 2,borderMode=1),0,1)
    Y=(I@L_)[...,None];c=np.clip(I*.45+Y*np.float32([.50,.58,.74])*.60,0,1);c=c*c*(3-2*c)*.7+c*.3;c=c+(c-G(c,1.4))*.35
    al=sm_(G(Y[...,0],1.),.52,.80)[...,None];c=c*(1-.62*al)+al*np.float32([.02,.045,.10])+sm_(Y[...,0],.90,1.)[...,None]*np.float32([.10,.30,.45])
    if d=='w':   # furinho claro no meio da luva: fecha
        q=np.uint8(G(Y[...,0],1.)>.16);n,lb,st,_=cv2.connectedComponentsWithStats(q)
        for j in range(1,n):
            x,y,w,h,ar=st[j]
            if 60<ar<3000 and y+h<520 and x>700:
                m=cv2.dilate(np.uint8(lb==j),np.ones((15,15)));an=(cv2.dilate(m,np.ones((9,9)))>0)&(m==0);m=G(np.float32(m),2.)[...,None]
                if np.percentile(Y[...,0][an],80)<.16:c=c*(1-m)+np.median(c[an],0)*m
    foco=np.exp(-(((Xg-fx)/.46)**2+((Yg-fy)/.25)**2))[...,None];return c*(.60+1.25*foco)+foco*Y*np.float32([.01,.06,.12])
# faíscas: nascem na linha de luz e sobem devagar; poeira dourada leve nas cenas do arco
_s=np.random.default_rng(12);LZ=lambda f:300+1420*sv((f-143)/56)
FS=[(f,_s.uniform(200,880),_s.normal(-10,55),_s.uniform(16,42),_s.uniform(.9,2.7),_s.uniform(0,6.3),_s.normal(0,.35),_s.uniform(-1.1,-.15)) for f in range(146,200) for _ in range(4)]
PO=[(_s.uniform(0,W),_s.uniform(0,H),_s.uniform(1.4,5.),_s.uniform(0,6.3),_s.uniform(.25,.7),_s.normal(0,.25)) for _ in range(26)]
def pontos(im,f):
    o=np.zeros((H,W),'f4');p=np.zeros((H,W),'f4')
    if 146<=f<208:
        for f0,x,d,v,r,fa,vx,vy in FS:
            k=f-f0
            if 0<=k<=v:cv2.circle(o,(int((x+vx*k)*8),int((LZ(f0)+46*np.sin(x/170+.6)+d+vy*k)*8)),int(r*8),float(np.sin(np.pi*k/v)*(.6+.4*np.sin(k*.9+fa))),-1,cv2.LINE_AA,3)
    a_=.0 if f<72 else sv((f-160)/40) if f<208 else 1.
    if a_:
        for x,y,r,fa,v,vx in PO:cv2.circle(p,(int(((x+vx*f)%W)*8),int(((y-v*f)%H)*8)),int(r*8),float((.35+.25*np.sin(f*.05+fa))*a_),-1,cv2.LINE_AA,3)
        p=G(p,2.6)*.5
    return im+(G(o,.8)+G(o,6)*1.6+p)[...,None]*OUR*np.float32([.72,.9,1.05])
def aviso(im,t,k):   # efeito de cor simulado, dito na tela
    return pal(im,t,34,W/2,1404,k,None,wg=700,arq='mon.ttf',al='c',dur=12)
def quadro(f):
    esc=lambda im,a,y0,y1:im*(1-a*sm_(Yg,y0,y1)[...,None]);d,t=pos(f)
    if f<72:
        # gancho: o cabelo está aceso e a luz vai embora, da raiz às pontas
        c=-160+2280*sv((f-3)/30);lz=np.float32(sm_(yy,c-260,c+200));im=moca(f,t,c,-1,lz,zm=1+.03*f/72,zf=1+.012*f/72)
    elif f<140:im=pincel(f)
    elif f<208:c=LZ(f);im=moca(f,t,c,1,np.float32(1-sm_(yy,c-300,c+160)),zm=1.0+.03*(f-140)/68,zf=1+.012*(f-140)/68)
    elif f<310:
        u=(f-208)/102;v=(f-222)/52;fx=None
        if 0<v<1:fx=np.exp(-((yy+(xx-540)*.35-(150+1500*v))/150)**2)*np.sin(np.pi*v)**.5
        im=moca(f,t,None,1,1.,ex=np.float32(fx) if fx is not None else 0.,zm=1.0+.035*u,zf=1+.014*u)
    else:u=(f-310)/140;im=moca(f,t,None,1,1.,zm=.92+.03*u,dy=470,zf=1+.012*u)
    im=pontos(im,f)
    for c0,g in((140,.12),(208,.14),(310,.20)):
        if c0<=f<c0+9:q_=g*(1-(f-c0)/9)**2;im=im*(1+q_*.55)+OUR*q_*.16
    im=halo(np.clip(im,0,None),.15);m_=im.max(2,keepdims=True);c_=np.where(m_>.86,.86+.14*np.tanh((m_-.86)/.30),m_);im=im*(c_/np.maximum(m_,1e-4)*.5+np.minimum(1,1/np.maximum(m_,1e-4))*.5)
    im=im*(1-.30*np.clip(((Xg-.5)**2*2.2+(Yg-.48)**2*1.5),0,1)[...,None])
    if f<72:im=esc(im,.60,.40,.58);im=frase(im,[[('Seu',-14,0),('cabelo',-9,0)],[('perdeu',-3,0),('a',2,0)],[('luz?',7,1)]],f,64,y=1010,s=146,le_=1.06);im=aviso(im,'efeito de luz simulado',f-10)
    elif f<140:im=esc(im,.60,.52,.68);im=frase(im,[[('No',77,0),('seu',82,0),('tom.',87,1)]],f,131,y=1290,s=160)
    elif f<208:im=esc(im,.42,.52,.80);im=frase(im,[[('A',146,0),('luz',151,1),('volta.',157,0)]],f,199,y=1310,s=165);im=aviso(im,'efeito de luz simulado',f-146)
    elif f<310:im=esc(im,.74,.44,.62);im=frase(im,[[('Luz',212,1),('sem',217,0),('deixar',222,0)],[('de',230,0),('ser',234,0),('você.',239,1)]],f,300,y=1190,s=121)
    else:
        im=esc(im,.66,.50,.64);x=W/2;im=pal(im,'STUDIO',44,x+9,378,f-331,c='#FBF3E8',wg=600,arq='mon.ttf',esp=18,al='c');im=pal(im,'Luz & Fio',168,x,548,f-337,c='#F0BE82',it=1,al='c',dur=26)
        im=pil(im,'MANDA “LUZ” NA DM',58,1150,OUR,'#210C0E',f-354,A=112);im=reflexo(im,(f-398)/26);im=pal(im,'Descobre qual técnica',46,x,1268,f-364,wg=600,arq='mon.ttf',al='c');im=pal(im,'combina com seu fio.',46,x,1324,f-367,wg=600,arq='mon.ttf',al='c');im=logo(im,f-376)
    im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.78)
    return np.uint8(np.clip(grao(im,f),0,1)*255+.5)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro(f),[1,96])
