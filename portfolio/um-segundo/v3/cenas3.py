import cv2;cv2.setNumThreads(1)
# "Um segundo", versao 2: 834 quadros, 30 fps, em cima da musica do Vitor (95 bpm, batida = 18,947 quadros, 11 compassos)
import faz,velho as V,time
from velho import *
from scipy.interpolate import PchipInterpolator as PI
N=834;B=1800/95
T=lambda c,t=1:int(round((c*4+t-1)*B))                                  # compasso (0 a 10) e tempo (1 a 4, aceita .5)
P=lambda c,s=0:int(round((c*16+s)*B/4))                                # compasso e passo (16 por compasso): e nele que a musica 3 acentua
GOLPE={0:.9,3:.35,4:1.,7:.4,8:1.,10:.7,12:1.,15:.45}                    # forca de cada golpe da bateria (medida na musica)
HITS=[(P(c,q),v) for c in(0,1,2,7,8,9,10) for q,v in GOLPE.items()]+[(P(3),.9)]
soco=lambda f,tau=2.4:sum(v*math.exp(-(f-h)/tau) for h,v in HITS if -.3<=f-h<14)
CEU,ONDA,PARA,SOBE=P(4,6)-5,P(5,2),P(6,2),P(6,9)                         # notas soltas da queda: ceu, onda, tempo parado; SOBE = a subida antes da volta
mapa=lambda *p:PI([a for a,_ in p],[b for _,b in p],extrapolate=False)
_p=V._p
MUDO=lambda *a,**k:np.zeros((20,20),'f4')
VI=np.float32([255,70,140])                                             # roxo da marca em luz
def sem(fn,*a):
    """roda uma cena antiga sem as letras dela"""
    o,q=faz.letra,V.letra;faz.letra=V.letra=MUDO
    try:return fn(*a)
    finally:faz.letra,V.letra=o,q
def pal(x,t,fo,tm,alvo,y,f,t0,t1,X=CX,cor=BR,mask=None,sombra=.55,d=1,sai=4,som=True):
    """a palavra chega por baixo, borrada, e fica nitida exatamente na batida t0; sai acelerando ate t1"""
    if f<t0-4 or f>=t1:return x
    off=lambda g:d*(130*(1-lin(g,t0-4,t0))**2.4-150*lin(g,t1-sai,t1)**2.2);v=abs(off(f+.45)-off(f-.45))
    e=letra(t,fo,tm);s=min(alvo/e.shape[1]*(1+.0009*max(0,f-t0)),1010/e.shape[1]);m=poe(e,X,y+off(f),s)*min(1,(f-t0+5)/3.5)*(1-lin(f,t1-sai,t1+.5))
    if v>3:k=int(v)|1;m=cv2.blur(cv2.blur(m,(1,k)),(1,max(1,k//2)|1))
    if mask is not None:m=m*mask
    return soma(x,m,cor,sombra)
def entre(n,t):
    """quadro em tempo fracionado, com fluxo optico entre vizinhos (camera lenta sem fantasma)"""
    q=Q(n);t=min(max(t,0),len(q)-1);a=int(t);u=t-a;A=np.array(q[a])
    if u<.03 or a+1>=len(q):return A
    Z=np.array(q[a+1]);e=.25;pa,pb=[cv2.cvtColor(cv2.resize(i,None,fx=e,fy=e,interpolation=3),6) for i in(A,Z)];D=cv2.DISOpticalFlow_create(1);f1=D.calc(pa,pb,None);f2=D.calc(pb,pa,None);h,w=A.shape[:2]
    yy,xx=np.mgrid[0:h,0:w].astype('f4');F1=cv2.resize(cv2.GaussianBlur(f1,(0,0),1.5),(w,h))/e;F2=cv2.resize(cv2.GaussianBlur(f2,(0,0),1.5),(w,h))/e
    return cv2.addWeighted(cv2.remap(A,xx-u*F1[...,0],yy-u*F1[...,1],1,borderMode=1),1-u,cv2.remap(Z,xx-(1-u)*F2[...,0],yy-(1-u)*F2[...,1],1,borderMode=1),u,0)
# ---------- 1. o olho abre: "um segundo" (compasso 0)
G0=mapa((-2,0),(0,0),(T(0,2),12),(48,29),(57,33),(T(1),48))
def olho(f):
    g=float(G0(f));x,yc,ca=sem(faz.ini,g);al=1-ease(lin(g,40,46))
    if al<=0:return x,ca
    zs=[Rini(float(G0(min(76,max(0,f+d)))))/318 for d in np.linspace(-.4,.4,1 if g<31 else 14)] if g>30 else [1.]
    for t,fo,tm,alvo,y0,dx,t0 in(('segundo','mont',230,860,1335,0,T(0,2)),('um','italb',230,330,1172,-250,None)):
        if t0 is not None and f<t0-4:continue
        e=letra(t,fo,tm);o=130*(1-lin(f,t0-4,t0))**2.4 if t0 else 0;m=0
        for z in zs:m=m+poe(e,CX+dx*z,yc+(y0+o-770)*z,alvo/e.shape[1]*z)
        m=m/len(zs)*al*(min(1,(f-t0+5)/3.5) if t0 else 1)
        if o>4:m=cv2.blur(m,(1,int(o*.55)|1))
        x=soma(x,m)
    return x,ca
# ---------- 2. rajada: um circulo no mesmo lugar, uma imagem por batida, depois duas (compassos 1 e 2)
RJ2=[(P(1,0),'eclipse',.10,'luz','mont'),(P(1,4),'lua',.12,'céu','italb'),(P(1,8),'turbina',2.5,'força','mont'),(P(1,10),'roda',1.0,'força','italb'),
(P(1,12),'buraco',1.6,'brilho','mont'),(P(1,14),'fogos',.4,'brilho','italb'),(P(2,0),'relogio',.10,'tempo','mont'),(P(2,4),'balanco',-.1,'tempo','italb'),
(P(2,8),'gazania',.8,'vida','mont'),(P(2,10),'girassol',.8,'vida','italb'),(P(2,12),'gota',.4,'tudo','mont'),(P(2,14),'lente',.6,'tudo','italb')]
F2=T(3);LARG=dict(luz=820,céu=800,tempo=930,força=960,brilho=940,vida=860,tudo=900)
def raio2(f):
    u=lin(f,T(1),F2);return (350+62*u)*(1+.058*soco(f+.25,2.2))
def ang2(j,u):
    t0=RJ2[j][0];D=(RJ2[j+1][0] if j+1<len(RJ2) else F2)-t0;n=RJ2[j][1]
    if n in('relogio','balanco','fogos'):a=8
    else:a=20
    return RJ2[j][2]*(u-D/2)-(a*math.exp(-max(u,-.5)/1.7) if j else 0)+(a*.8*math.exp(-(D-u)/1.4) if n!='lente' else 0)
def rajada2(f):
    j=max(i for i,r in enumerate(RJ2) if r[0]<=f);t0,nm,gi,pa_,fo=RJ2[j];k=f-t0;p=f't2/{nm}_{k:02d}.jpg';im=cv2.imread(p if os.path.exists(p) else f't2/{nm}_00.jpg')
    da=abs(ang2(j,k+.45)-ang2(j,k-.45));n=int(np.clip(da*1.6,5,22));ac=np.zeros((H,W,3),'f4')
    for u in np.linspace(k-.45,k+.45,n):
        R=raio2(t0+max(u,0))*(1+.10*math.exp(-max(u,-.3)/1.1))
        if nm=='lente':R*=1+.75*(max(u,0)/9)**2.6
        a=math.radians(ang2(j,u));c,q=R/R0*math.cos(a),R/R0*math.sin(a);o=CV/2;ac+=cv2.warpAffine(im,np.float32([[c,-q,CX-c*o+q*o],[q,c,CY-q*o-c*o]]),(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
    ac/=n;e,sat=GR[nm];ac=ac*e if e>=1 else 255*np.clip(ac/255,0,1)**(1+(1-e)*2.4);l=ac@np.float32([.114,.587,.299]);x=np.clip(l[...,None]*(1-sat)+ac*sat,0,330);R=raio2(f)
    # anel: marcas brancas finas e um arco roxo que avanca uma casa por batida
    s=2;im=Image.new('L',(W*s,H*s));d=ImageDraw.Draw(im);r=R+34
    for i in range(60):
        a=math.radians(i*6-90);L_=24 if i%5==0 else 10;c,q=math.cos(a),math.sin(a);d.line([(CX+c*r)*s,(CY+q*r)*s,(CX+c*(r+L_))*s,(CY+q*(r+L_))*s],230 if i%5==0 else 120,4 if i%5==0 else 3)
    m=np.array(im.resize((W,H),Image.BOX),'f4')/255*.8;x=x*(1-m[...,None])+250*m[...,None]
    pr=(j+eo(cl((k+1)/6)))/12*360 if f<F2-2 else 360                    # uma hora por imagem
    im=Image.new('L',(W*s,H*s));d=ImageDraw.Draw(im);rr=(R+12)*s
    if pr>1:d.arc([CX*s-rr,CY*s-rr,CX*s+rr,CY*s+rr],-90,-90+pr,255,9*s//2)
    m=np.array(im.resize((W,H),Image.BOX),'f4')/255;gl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=3),(0,0),6),(W,H))
    x=x+VI*(gl*.9)[...,None];x=x*(1-m[...,None])+np.float32([255,96,150])*m[...,None]
    # palavra: branca fora do circulo; dentro, ela inverte a luz da imagem
    e=letra(pa_,fo,430);sc=min(LARG[pa_]/e.shape[1],400/e.shape[0])*(1+.14*math.exp(-k/1.5))*(1+.002*k);m=poe(e,CX,CY+R*.80,min(sc,1030/e.shape[1]));dd=np.clip(R-DC+.5,0,1)
    esc_=nm in('lua','turbina','gazania');sb=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=3),(0,0),6),(W,H))*.5;x=x*(1-sb[...,None]*(1-m[...,None]))
    fo_=m*(1-dd);x=x*(1-fo_[...,None])+BR*fo_[...,None];de=m*dd;inv=x*.08+np.float32([12,8,9]) if esc_ else np.minimum(x*.22+215,250);x=x*(1-de[...,None])+inv*de[...,None]
    return x,.004*math.exp(-k)
# ---------- 3. o planeta dentro do olho (compasso 3) e o mergulho (compasso 4)
G3=mapa((T(3),0),(T(3)+8,7),(T(4)-4,45),(CEU-11,82),(CEU+4,101))
def planeta(f):
    q=float(G3(min(f,CEU+5)));im=eye(min(75,40+min(q,60)*.55));p=suave(min(75,40+min(q,60)*.55));mv=ease(lin(q,44,84));yc=770+(CY-770)*mv
    qq=[max(0,float(G3(min(CEU+6,max(T(3),f+d))))) for d in np.linspace(-.45,.45,13 if(q<9 or q>50) else 1)];Rs=[RA(z) for z in qq];R=RA(q);c=(p[0]+52,p[1]-3)
    x=enq(im,c[0],c[1],Rs,yc) if R<1500 else np.zeros((H,W,3),'f4');cru=x.copy();x=luz(x,.86,300+q*22,.42);a=min(1,(q+1)/3)
    te=entre('terra60',(f-T(3))*.5);t=zoom(te,960,536,[r*.985/465 for r in Rs],0,CX,yc,borda=cv2.BORDER_CONSTANT);d=np.hypot(XX-CX,YY-yc);m=np.clip((R*.985-d)/16,0,1);tp=yc-R*.60+.10*R*((XX-CX)/R)**2+.05*(XX-CX);m=m*np.clip((YY-tp)/26,0,1)
    sm=np.clip((YY-tp)/150,.25,1);hl=np.clip((cru.min(2)-150)/70,0,1)*(1-mv);m=(m*a*(1-hl))[...,None];x=x*(1-m)+(t*sm[...,None]*1.12+x*.16*(1-mv))*m
    fim=T(4)+1;x=pal(x,'cabe o','italb',200,330,1112,f,P(3,2),fim,X=290,sombra=.6);x=pal(x,'mundo','mont',260,800,1228,f,P(3,5),fim,sombra=.6);x=pal(x,'inteiro.','italb',260,560,1392,f,P(3,8),fim,X=640,sombra=.6)
    x=x+np.float32([255,238,236])*math.exp(-(f-T(3))/1.8)*.38
    return x,.004*math.exp(-q/2)+.003*lin(q,60,96)
# ---------- 4. queda: nuvens em camadas, mar alto, espuma, onda (compasso 4 ate o 5)
PU2=[(CEU-1,.45,.42,2),(CEU+3,-.5,.30,0),(CEU+7,.40,-.45,1),(CEU+11,-.35,.55,2)]
def queda2(f):
    ds=np.linspace(-.42,.42,17);z1=lambda g:.55*math.exp(.0195*(g-CEU+4));z2_=lambda g:.56*math.exp(.030*(g-352)*(1-.35*lin(g,366,384)))*math.exp(.0085*max(0,g-369)**2);z2=lambda g:z2_(360+(g-360)*19/(ONDA-360));x=None
    if f<361:
        a=esc(zoom(Q('mar1')[0],930,980,[z1(f+d) for d in ds],(f-336)*.35),1.05,(1.02,.98,.96),1.08);x=a
    if f>=360:
        b=esc(zoom(Q('mar2')[0][:,::-1],1400,1500,[z2(f+d) for d in ds],8-(f-352)*.35),1.08,(1.10,1.0,.92),1.15)
        x=b
    x=nuvens2(x,f)
    return veu(x,f,360,ds)
def veu(x,f,meio,ds,disco=None):
    if abs(f-meio)<10:                                                       # atravessa uma nuvem grande: e ela que esconde a troca de altura
        k=lin(f,meio-10,meio+10);al=math.sin(math.pi*k)**3.0;nu=np.array(Q('mar1')[0][250:1150,560:1420]);c=esc(zoom(nu,430,430,[1.6*math.exp(.06*(f+d-meio+11)) for d in ds],(f-meio)*.8+(180 if meio<350 else 0)),.9,(1.02,1.,1.),.7)
        l=(c@np.float32([.114,.587,.299]))/255;m=np.clip((l-(.95-1.0*al))/.30,0,1)*min(1,al*1.6);m=cv2.GaussianBlur(m.astype('f4'),(0,0),5);m=(m if disco is None else m*disco)[...,None];x=x*(1-m)+(255*(np.clip(c/255,0,1)**1.9)*.93)*m
    return x
def nuvens2(x,f):
    Tt=tufos()
    for t0,px,py,i in PU2:
        q=f-t0
        if q<0 or q>16:continue
        c,a=Tt[i%len(Tt)];al=min(1,q/4)*min(1,(17-q)/5)*.95;h,w=a.shape;ac=0;am=0
        for d in np.linspace(-.42,.42,11):
            zz=1/(1.06-(q+d)/16.5)**1.25;s_=zz*620/w;M=np.float32([[s_,0,CX+px*620*zz-s_*w/2],[0,s_,CY+py*980*zz-s_*h/2]]);am=am+cv2.warpAffine(a,M,(W,H),flags=1);ac=ac+cv2.warpAffine(c*a[...,None],M,(W,H),flags=1)
        am=am/11*al;ac=ac/11*al;x=x*(1-am[...,None])+ac*np.float32([1.,.97,.98])
    return x
# ---------- 5. a onda; no compasso 6 o tempo para
TO=mapa((ONDA-15,0),(ONDA+53,68),(PARA-3,79.5),(PARA,80));LP=T(7)-PARA
def gotas(x,f):
    """respingo fino parado no ar, claro como a espuma; a camera anda e as camadas se separam (parallax)"""
    if 'got' not in _p:
        r=np.random.default_rng(21);n=900;gz=r.uniform(.3,2.6,n);k=r.uniform(-1,1,n);_p['got']=np.stack([-.55*k+r.normal(-.05,.30,n),1.05*k+r.normal(.1,.28,n),gz,r.lognormal(0,.45,n)],1)   # nasce ao longo da borda da espuma
    al=lin(f,PARA-14,PARA+2)*(1-lin(f,T(7)-4,T(7)+2))
    if al<=0:return x
    q=f-PARA;cam=.16*ease(lin(q,-14,LP))+.50*ei(lin(q,SOBE-PARA,LP+2));cx_=.20*(ease(lin(q,-14,LP))-.5);m=np.zeros((H,W),'f4')
    for gx,gy,gz,gr in _p['got']:
        z=gz-cam
        if z<.14:continue
        X_,Y_=CX+(gx-cx_)*980/z*.62,960+gy*900/z*.72
        if not(-40<X_<W+40 and -40<Y_<H+40):continue
        r=min(2.6,.62*gr/z);c_=abs(1/z-1/1.0)*1.5;R_=max(.7,math.hypot(r,c_));v=min(1,1.15*(r/R_)**1.5*min(1,(r/.7)))*(.45+.55*min(1,gr))
        if R_>16:v*=.5
        x0,x1,y0,y1=int(max(0,X_-R_-2)),int(min(W,X_+R_+3)),int(max(0,Y_-R_-2)),int(min(H,Y_+R_+3))
        if x1<=x0 or y1<=y0:continue
        yy,xx=np.mgrid[y0:y1,x0:x1].astype('f4');d=np.hypot(xx-X_,yy-Y_);m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],np.exp(-(d/(R_*.75))**2)*v)
    m=(m*al*.7)[...,None];return x*(1-m)+np.float32([246,240,232])*m
def onda2(f):
    t=float(TO(min(PARA,max(ONDA-15,f))));im=entre('onda',t).astype('f4');q=f-PARA
    s=.74+.0009*(min(f,PARA)-ONDA+15)+.50*math.exp(-max(0,f-ONDA)/5.);gz=0
    if q>0:s=s*(1+.17*ease(lin(q,8,LP+6))+.35*ei(lin(q,SOBE-PARA,LP+2)))
    ds=[1+d for d in np.linspace(-.02,.02,9)] if f<ONDA+7 else [1+d*ei(lin(q,SOBE-PARA,LP+2)) for d in np.linspace(-.03,.03,9)] if q>SOBE-PARA else [1]
    x=zoom(im,756,1344,[s*d for d in ds],2.2*math.sin(max(0,q)/40) if q>0 else 0,CX,960)
    l=(x@np.float32([.114,.587,.299]))/255;c=(x/255)**1.16;ver=np.clip((c[...,1]-c[...,2])*6,0,1)[...,None];c=c*(1-ver)+np.stack([c[...,1]*1.38+.03,c[...,1]*.98,c[...,2]*.45],-1)*ver;x=np.clip(c*np.float32([1.04,.98,.95])*255,0,330)
    ly=(x@np.float32([.114,.587,.299]))[...,None];bc=np.clip((ly/255-.36)/.26,0,1)*.62;x=x*(1-bc)+ly*np.float32([1.07,1.0,.95])*bc
    if q<0:
        esp=cv2.GaussianBlur(np.clip((l-.50)/.13,0,1).astype('f4'),(0,0),1.5);fr=1-esp*np.clip((YY-1210)/160,0,1);x=pal(x,'inunda','italb',420,880,1190,f,P(5,5),PARA-5,mask=fr,sombra=.95)
    if q>SOBE-PARA-6:                                                     # a luz do fogo chega antes das chamas, junto com a subida da musica
        k=lin(q,SOBE-PARA-6,LP)**1.5*(.86+.14*math.sin(f*1.7)*math.sin(f*.61));gl=np.exp(-((XX-CX)/900)**2-((YY-2080)/760)**2)*k;x=x*(1-.25*gl[...,None])+(np.float32([14,78,215])*(.35+.65*np.clip(ly/200,0,1)))*gl[...,None]
    if q>-6:
        if q>=0:x=x*(1-.16*ease(lin(q,0,12)))
        x=gotas(np.ascontiguousarray(x.astype('f4')),f);x=pal(x,'para.','mont',330,820,1190,f,PARA,T(7)-2,sombra=.95)
    return x
# ---------- 6. a batida volta e a agua pega fogo (compasso 7)
def fogo2(f,letra_=True):
    k=max(0,f-T(7)+10);q=f-T(7);s=1.50+.45*math.exp(-max(0,q+4)/5)+.10*lin(q,0,60)+(.13*soco(f,3.) if q>0 else 0)
    im=fogo_im(384+k);g_=zoom(im,centro(k),1080,[s*(1+d) for d in np.linspace(-.03,.03,9 if q<8 else 1)],0,CX,1990,borda=cv2.BORDER_CONSTANT);g_=esc(g_,.92*(1+(.16*soco(f,3.) if q>0 else 0)))
    e=np.array(Q('fais')[min(len(Q('fais'))-1,k)]);ss=1.8*(1+.003*k);fa=esc(zoom(e,960,540,[ss*(1+d) for d in np.linspace(0,.03,7)],0,CX,900),1.)
    base=np.float32([10,22,60])*np.clip(np.exp(-((XX-CX)/620)**2-((YY-1500)/900)**2),0,1)[...,None]+fa*.85
    if letra_:
        qz=np.zeros((H,W,3),'f4');m=pal(qz,'queima','mont',300,850,800,f,T(7,2),T(9)+30,cor=(255,255,255),sombra=0)[...,0]/255
        if m.max()>0:
            bl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480),interpolation=3),(0,0),9),(W,H));base=base+np.float32([20,95,235])*(bl*.7)[...,None];base=base*(1-m[...,None])+(np.float32([205,235,250]))*m[...,None]
    a=np.clip(g_.max(2)/255*1.25-.06,0,1)[...,None]
    if letra_ and m.max()>0:mm=np.maximum(m,.55*cv2.GaussianBlur(m,(0,0),14));a=a*(1-.86*mm)[...,None];g_=g_*(1-.80*mm)[...,None]
    return np.clip(base*(1-a*.85)+g_*1.05,0,330)
def acende(f):
    """as chamas filmadas sobem na frente da agua parada; o escuro da noite vem atras delas"""
    u=lin(f,T(7)-9,T(7)+9);w=onda2(min(f,T(7)-1));g=fogo2(f,False);h=(1920-YY)/1920;L=cv2.GaussianBlur(np.clip(g.max(2)/255*1.5-.22,0,1).astype('f4'),(0,0),1.5)
    th=-.12+2.05*u**1.2;so=np.clip((th-h)/.30,0,1);so=so*so*(3-2*so);cha=L*so;es=np.clip((th-.28-h)/.55,0,1);es=es*es*(3-2*es)
    w=w*(1-.30*so[...,None])+np.float32([10,60,190])*(np.clip(1-abs(h-th+.12)/.40,0,1)**1.5*.55*math.sin(math.pi*min(1,u)))[...,None]      # luz do fogo na agua
    x=w*(1-es[...,None])+g*es[...,None];x=x*(1-cha[...,None])+g*cha[...,None]
    return x+np.float32([60,150,255])*(math.exp(-abs(f-T(7))/2.)*.16)
# ---------- 7. a camera recua: todas as cenas numa torre (compasso 8), redemoinho (fim do 8)
GT=mapa((T(7,4),0),(T(8),17),(T(8,3),50),(T(8,4),72),(T(9),118),(T(9)+6,127))
CART2=[297,194,482,369,64,268,345, 86,104,161,180,119,128,138,147, 410,203,213,222,285,316,86,570]
V.VIVO={268:(252,.6,297),64:(34,.32,60),410:(406,.35,446),86:(77,.2,93),500:(466,.6,517)}
PASSO=[(float(GT(T(8,k)-5)),float(GT(T(8,k)+1.5))) for k in(2,3,3.5,4)]            # a torre avanca uma cena por golpe: 2, 3, 3-e, 4
V.VEL=lambda g:.0032*max(0,g-6)+math.pi/4*sum(ease(lin(g,a,b)) for a,b in PASSO)+7.5*ei(lin(g,70,132))
def torre(f):
    g=float(GT(f));V.CART=CART2;V.FQ=f;v0=(float(GT(min(f+.4,T(9)+6)))-float(GT(max(f-.4,T(7,4)))))
    n=15 if any(a-1<g<b+1 for a,b in PASSO) else 1 if 30<g<62 else 7 if g<=30 else 23
    x=np.clip(acaba_(fogo2(f)),0,1)*255;_p['ch']=(x.astype('f4'),np.ones((H,W),'f4'));_p[('k',572)]=(cv2.resize(x.astype('f4'),(720,1280),interpolation=3),molde())
    x=sem(cena2,576+g,n,v0/.8)
    if T(8)-8<=f<T(9):
        gd=np.clip((YY-1040)/210,0,1)*lin(f,T(8)-8,T(8))*(1-lin(f,T(8,4),T(8,4)+7));x=x*(1-.84*gd[...,None]);fim=T(8,4)+1
        x=pal(x,'Se dá para','italb',190,520,1262,f,T(8),fim,X=CX-120,sombra=.3);x=pal(x,'imaginar,','mont',220,800,1392,f,T(8,2),fim,sombra=.3)
    return x
def molde():
    b=np.ones((1280,720),'f4');b[:3]=b[-3:]=0;b[:,:3]=b[:,-3:]=0;return b
def acaba_(x):
    return x/255
def cena2(f,n,vel_):
    return cena(f,n)
# ---------- 8. galaxia, a galaxia e a iris, o olho fecha (compasso 9)
GG=mapa((T(9)-5,694),(T(9)+12,713),(T(9)+22,722),(T(9,3)-1,738),(T(9,4)-13,746),(T(9,4)-1,767))
def gala(f):
    x=sem(galaxia,float(GG(f)));fim=T(9,4)-4
    x=pal(x,'dá para','italb',190,470,1150,f,T(9,1.5),fim,X=335,sombra=.85);return pal(x,'editar.','mont',260,800,1300,f,T(9,2),fim,sombra=.8)
# ---------- 9. logo (3 s) e volta ao comeco
V.ini_limpo=lambda f:sem(faz.ini,0)[0]
V.ini=lambda f:(olho(0)[0],770,0)
def marca(f):
    """a logo bate na caixa em que o olho fecha; o @ e a chamada entram nos dois golpes seguintes; na ultima caixa o olho comeca a voltar"""
    t0=T(9,4);q=f-t0;fora=1-ease(lin(f,P(10,12)+3,P(10,12)+10));back=ease(lin(f,P(10,12)+5,N-1));x=V.ini_limpo(0)*max(.16+.84*back,1-ease(lin(q,-1,6)))
    lz=np.exp(-((XX-CX)/470)**2-((YY-760)/430)**2)*(1-back)*eo(lin(q,-1,10));x=x*(1-.5*lz[...,None])+np.float32([150,30,78])*(lz*.55)[...,None]
    a=logo_im();al=eo(lin(q,-2,3))*fora;s=780/a.shape[1]*(1+.12*math.exp(-q/2.4))*(1+.0004*q);b=cv2.resize(a,None,fx=s,fy=s,interpolation=3) if s<.6 else a;s=1 if s<.6 else s
    pre=b.copy();pre[...,:3]*=b[...,3:]/255;pr=cv2.warpAffine(pre,np.float32([[s,0,CX-s*b.shape[1]/2],[0,s,730-s*b.shape[0]/2]]),(W,H),flags=1);am=(pr[...,3]/255*al)[...,None];x=x*(1-am)+pr[...,:3]*al
    for t,tm,h,y,t1 in(('@vitorantonio.edita',110,700,1080,P(9,14)),('Orçamento na DM',150,800,1240,P(10))):
        x=pal(x,t,'mont',tm,h,y,f,t1,P(10,12)+10,sombra=0,sai=8,d=.7)
    k=eo(lin(f,P(10)-1,P(10)+3))*fora;p=np.clip(13-np.hypot(XX-(CX+432),YY-1262),0,1)*k;x=x*(1-p[...,None])+np.float32([10,214,255])*p[...,None]
    w=ease(lin(f,P(10,12)+10,N-1));return x*(1-w)+olho(0)[0]*w if w>0 else x
FS=lambda f:.022 if f<T(1) else .0 if f<T(3) else .014 if f<T(7) else .020 if f<T(9,4) else .012
def bate(x,f):
    """a camera leva um tranco curto em cada golpe da bateria e volta com curva"""
    k=FS(f)
    if k==0 or soco(f)*k<.0006:return x
    a=0;D=(-.3,-.1,.1,.3)
    for d in D:
        z=1+k*soco(max(0,f+d));a=a+cv2.warpAffine(x,np.float32([[z,0,CX*(1-z)],[0,z,900*(1-z)]]),(W,H),flags=1,borderMode=cv2.BORDER_REPLICATE)
    return a/len(D)
def quadro(f):
    t0=time.time();cv2.setNumThreads(1);ca=0.
    if f<T(1):x,ca=olho(f)
    elif f<F2:x,ca=rajada2(f)
    elif f<CEU:
        x,ca=planeta(f)
        if f>CEU-10:R=float(RA(float(G3(min(f,CEU+3)))));x=veu(x,f,CEU,np.linspace(-.42,.42,17),np.clip((R*.985-DC)/40,0,1))
    elif f<ONDA:
        x=queda2(f);ca=.004
        if f<CEU+10:x=veu(x,f,CEU,np.linspace(-.42,.42,17))
    elif f<T(7)-9:
        x=onda2(f)
        x=treme(x.astype('f4'),f,ONDA,16)
    elif f<T(7)+10:x=treme(acende(f).astype('f4'),f,T(7),30)
    elif f<T(7,4):x=treme(fogo2(f).astype('f4'),f,T(7),30)
    elif f<T(9)+7:
        x=torre(f)
        if f>=T(9)-4:a=ease(lin(f,T(9)-5,T(9)+6));x=x*(1-a)+gala(f)*a
        ca=.003*lin(f,T(8,4),T(9))
    elif f<T(9,4):x=gala(f);ca=.003*(1-lin(f,T(9),T(9,3)))
    else:x=marca(f)
    x=bate(np.ascontiguousarray(x.astype('f4')),f);y=acaba(np.ascontiguousarray(x.astype('f4')),f,ca);cv2.imwrite(f"{os.environ.get('D','g')}/{f:04d}.png",np.clip(y*255,0,255).astype('u1'),[16,1])
    if os.environ.get('T'):print(f,'%.1fs'%(time.time()-t0),end=' ',flush=True)
    return f
if __name__=='__main__':
    a=[]
    for v in sys.argv[1:]:
        p=[int(z) for z in v.split('-')];a+=range(p[0],p[1]+1,p[2] if len(p)>2 else 1) if len(p)>1 else [p[0]]
    a=a or list(range(N))
    with ProcessPoolExecutor(4) as x:
        for _ in x.map(quadro,[f for f in a if f<T(7,4)]):pass
        for _ in x.map(quadro,[f for f in a if f>=T(7,4)]):pass
