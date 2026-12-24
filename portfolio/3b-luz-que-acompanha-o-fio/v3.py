# 3B salão v3: a filmagem entra INTEIRA (braços, mãos, corpo, parede). A máscara só tinge a parede e põe o arco atrás; nunca corta o cabelo.
import real as R,monta as M_;from real import *
def pos3(f):
    if f<72:return 'h',2.25+f*.5
    if f<140:return pos(f)
    if f<310:return 'h',114.25+(f-140)*.5            # uma tomada só: a luz volta e a frase entra sem corte
    return 'h',42.25+(f-310)*.5
R.pos=pos3
@functools.lru_cache(6)
def cru3(d,i):
    if d!='h':return np.float32(cv2.imread(f'{X}{d}2/{i:04d}.png'))/255
    I=np.float32(cv2.imread(f'{X}h/{i:04d}.png'))/255;a=np.float32(cv2.imread(f'{X}a/{i:04d}.png',0))/255
    return np.dstack([I,np.maximum(a,np.clip(G(cv2.dilate(mangas(I),np.ones((11,11))),1.5),0,1))])
R.cru=cru3
@functools.lru_cache(1)
def arco3():
    p=Image.new('L',(W*2,H*2),0);d=ImageDraw.Draw(p);x0,x1,y0=50,1030,112;d.rounded_rectangle((x0*2,y0*2,x1*2,H*2+900),x1-x0,outline=255,width=13);o=np.float32(p.resize((W,H),3))/255
    o=o*(1-sm_(yy,900,1330));return o,G(o,5),G(o,28),G(o,110)
def pincel3(f):
    """pincel com a cor da filmagem: só um pouco mais quente, luz de fundo e brilhos intactos"""
    d,t=pos(f);I=pega(d,t) if d=='v' else np.float32(cv2.imread(f'{X}k2/{f-100:04d}.png'))/255;h0=I.shape[0]*W/I.shape[1];u=(f-72)/34 if d=='v' else (f-106)/34
    cx,cy,z=(.44,.335,1.38) if d=='v' else (.52,.41,1.10);z*=1+.035*u;s=z*W/I.shape[1]
    I=np.clip(cv2.warpAffine(I,np.float32([[s,0,W*.5-W*cx*z],[0,s,H*.36-h0*cy*z]]),(W,H),flags=3 if s<1 else 2,borderMode=1),0,1)
    Y=(I@L_)[...,None];return (I*.85+Y*.15)**1.15*np.float32([.90,.98,1.10])*1.06
def desce(c,a,b):   # (cabelo: borda irregular que acompanha os fios; parede: borda lisa)
    c0=c+46*np.sin(xx/170+.6);return np.float32(sm_(yy,linha(c)-a,linha(c)+b)),np.float32(sm_(yy,c0-a-60,c0+b+60))
def cena(t,luz,zm,ex=None,arc=1.):
    """Um tratamento só, contínuo, na imagem inteira (depende apenas da cor do pixel e de mapas bem borrados):
    nenhuma divisa entre cabelo, manga e parede recebe cor diferente, então não existe linha de recorte."""
    d=pega('h',t);I=np.clip(d[...,:3],0,1);Y=(I@L_)[...,None]
    bl=lambda m,s_:cv2.resize(G(cv2.resize(np.float32(m),(W//4,H//4),interpolation=3),s_/4),(W,H))[...,None]
    pm=bl(d[...,3],16);hm=bl(cabelo_m(I,d[...,3]),16)                      # pessoa e cabelo, bem difusos
    l=luz[0][...,None]*hm+luz[1][...,None]*(1-hm) if isinstance(luz,tuple) else np.float32(luz)
    claro=sm_(Y,.22,.62);az=np.clip((I[...,0:1]-I[...,2:3]*.92)*6,0,.8)*hm    # escuros mantêm o vinho do tecido, claros vão para o mel
    c=I**1.42*(np.float32([1.02,.92,1.12])*(1-claro)+np.float32([.76,.895,1.03])*claro);c=c*(1-az)+(c@L_)[...,None]*np.float32([.80,.91,1.12])*az
    c=(c*.45+(c@L_)[...,None]*.55)*(1-pm)*np.float32([.86,.86,1.20])+c*pm                               # parede puxa para o rosé, em transição larga
    if ex is not None:c=c*(1+.09*ex[...,None]*np.clip(Y*2-.7,0,1)*hm)
    o,b1,b2,b3=arco3();gl=(b2*1.3+b3*3.2)[...,None]*arc
    c=np.where(c>.62,.62+.30*np.tanh((c-.62)/.42),c);aceso=c*(1+gl*np.float32([.35,.62,.95])*(1-.85*hm))
    cz=(I*.45+Y*.55)**1.3;apag=cz*(np.float32([.56,.53,.55])*(1-pm)+np.float32([.42,.46,.53])*pm)
    im=aceso*l+apag*(1-l);atras=1-np.clip(d[...,3:4]*1.15,0,1)
    im=im+((o*.95+b1*.8)[...,None]*l*atras+b2[...,None]*l*.45*(1-pm))*OUR*np.float32([.74,.92,1.])*arc+o[...,None]*np.float32([.16,.19,.25])*(1-l)*atras*arc
    return zoom(im,zm,cy=.30)
_pal=M_.pal
def pal(im,t,s,x,y,k,fim=None,c='#FBF3E8',it=0,**o):   # saída seca em 4 quadros: letra nunca fica meio transparente na tela
    o.setdefault('dur',12)
    if fim is None or k<=fim:return _pal(im,t,s,x,y,k,None,c,it,**o)
    if k>=fim+4:return im
    q=_pal(im.copy(),t,s,x,y,99,None,c,it,**o);return im+(q-im)*(1-(k-fim)/4)**1.5
M_.pal=pal
@functools.lru_cache(1)
def _bot():
    z=np.zeros((H,W,3),'f4');b=pil(z,'MANDA “LUZ” NA DM',58,1080,np.float32([1,1,1]),'#FFFFFF',99,A=112)[...,0];return cv2.erode(np.clip(b,0,1),np.ones((3,3)))
def brilho_botao(im,u):   # o brilho usa o próprio formato do botão: não vaza
    if not 0<u<1:return im
    b=np.exp(-((Xg*W+(Yg*H-1080)*.45-(120+840*sv(u)))/34)**2)*_bot();return im+(b*.40)[...,None]*np.float32([.85,.95,1.])
def quadro(f):
    esc=lambda im,a,y0,y1:im*(1-a*sm_(Yg,y0,y1)[...,None]);d,t=pos3(f)
    if f<72:c=-160+2280*sv((f-3)/30);im=cena(t,desce(c,200,120),1+.03*f/72)
    elif f<140:im=pincel3(f)
    elif f<310:
        c=LZ(f) if f<204 else 2600;v=(f-222)/52;ex=None
        if 0<v<1:ex=np.float32(np.exp(-((yy+(xx-540)*.35-(150+1500*v))/150)**2)*np.sin(np.pi*v)**.5)
        im=cena(t,tuple(1-q for q in desce(c,170,130)) if f<204 else 1.,1+.055*sv((f-140)/170),ex)
    else:
        # assinatura: close nítido dos fios, tela cheia, escurecido para a leitura
        u=(f-310)/140;I=pega('h',t)[...,:3];z=2.12+.10*u;I=cv2.warpAffine(I,np.float32([[z,0,W/2-505*z],[0,z,H/2-840*z]]),(W,H),flags=2,borderMode=1);I=np.clip(I+(I-G(I,2.2))*.7,0,1)
        im=I**1.75*np.float32([.56,.80,1.03])*.70;im=im*(1-.52*np.exp(-(((Yg-.47)/.24)**2)))[...,None];o,b1,b2,b3=arco3();im=im*(1+(b2*1.5+b3*3.)[...,None]);im=im+((o*.95+b1*.8)[...,None]+b2[...,None]*.6)*OUR*np.float32([.74,.92,1.])
    im=pontos(im,f)
    for c0,g in((140,.12),(310,.20)):
        if c0<=f<c0+9:q_=g*(1-(f-c0)/9)**2;im=im*(1+q_*.55)+OUR*q_*.16
    im=halo(np.clip(im,0,None),.12);m_=im.max(2,keepdims=True);c_=np.where(m_>.86,.86+.14*np.tanh((m_-.86)/.30),m_);im=im*(c_/np.maximum(m_,1e-4)*.5+np.minimum(1,1/np.maximum(m_,1e-4))*.5)
    im=im*(1-.30*np.clip(((Xg-.5)**2*2.2+(Yg-.48)**2*1.5),0,1)[...,None])
    if f<72:im=esc(im,.50,.42,.62);im=frase(im,[[('Seu',-14,0),('cabelo',-9,0)],[('perdeu',-3,0),('a',2,0)],[('luz?',7,1)]],f,64,y=1010,s=146,le_=1.06);im=aviso(im,'efeito de luz simulado',f-10)
    elif f<140:im=esc(im,.60,.52,.68);im=frase(im,[[('No',77,0),('seu',82,0),('tom.',87,1)]],f,131,y=1290,s=160)
    elif f<310:
        k=sv((f-204)/16);im=esc(im,.38+.16*k,.52-.06*k,.76-.10*k)
        if f<212:im=frase(im,[[('A',146,0),('luz',151,1),('volta.',157,0)]],f,199,y=1310,s=165)
        else:im=frase(im,[[('Luz',212,1),('sem',217,0),('deixar',222,0)],[('de',230,0),('ser',234,0),('você.',239,1)]],f,300,y=1190,s=121)
        if f<215:im=aviso(im,'efeito de luz simulado',min(f-146,12) if f<204 else 12-(f-203)*1.1)
    else:
        x=W/2;im=pal(im,'STUDIO',46,x+9,560,f-331,c='#FBF3E8',wg=600,arq='mon.ttf',esp=18,al='c');im=pal(im,'Luz & Fio',196,x,760,f-337,c='#F0BE82',it=1,al='c',dur=26)
        im=pil(im,'MANDA “LUZ” NA DM',58,1080,OUR,'#210C0E',f-354,A=112);im=brilho_botao(im,(f-398)/26);im=pal(im,'Descobre qual técnica',46,x,1204,f-364,wg=600,arq='mon.ttf',al='c');im=pal(im,'combina com seu fio.',46,x,1262,f-367,wg=600,arq='mon.ttf',al='c');im=logo(im,f-376)
    im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.78)
    return np.uint8(np.clip(grao(im,f),0,1)*255+.5)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro(f),[1,96])
