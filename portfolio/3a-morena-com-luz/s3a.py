# 3A salão real (21 s, 120 bpm = 15 quadros por batida). Só filmagem; animação em cortes, luz e letras.
import sys,os;sys.path.insert(0,'../sa');import cv2
_d=os.getcwd();os.chdir('../sa');import monta as M;from monta import *;os.chdir(_d)
from antes import antes
L_=np.float32([.11,.59,.30]);yy,xx=np.mgrid[:H,:W].astype('f4');CAF=hx('#2A1712');CREM=hx('#F6ECE1');N=660
C=dict(q=0,b=30,antes=60,tubo=120,pente=150,mecha=180,agua=240,escova=300,seca=360,rev=420,perto=480,fim=540)   # 60 quadros = 1 compasso
def pal(im,t,s,x,y,k,fim=None,c='#FBF3E8',it=0,wg=700,arq=None,esp=0,dur=11,al='e'):
    if fim is not None:
        if k>=fim+4:return im
        if k>fim:return _pal(im,t,s,x,y,99,None,c,it,wg,arq,esp,dur,al)*(k-fim<2)+im*(k-fim>=2)
    return _pal(im,t,s,x,y,k,None,c,it,wg,arq,esp,dur,al)
_pal=M.pal;M.pal=pal;frase=M.frase;pil=M.pil
@functools.lru_cache(12)
def q8(d,i):
    if d in('c','d'):
        p=f'r/{d}/{i:04d}.png'
        if os.path.exists(p):return cv2.imread(p)
        x0,w=(292,608) if d=='c' else (440,405);return cv2.resize(cv2.imread(f'x/{d}/{i:04d}.png')[:,x0:x0+w],(W,H),interpolation=4)
    if d=='m':return cv2.resize(cv2.imread(f'r/m/{i:04d}.png'),(W,H),interpolation=1)
    return cv2.imread(f'x/{d}/{i:04d}.jpg')
@functools.lru_cache(4)
def fluxo(d,i):
    a,b=[cv2.cvtColor(cv2.resize(q8(d,j),(W//2,H//2) if d in('c','d') else (720,1366),interpolation=3),6) for j in(i,i+1)];o=cv2.DISOpticalFlow_create(2);o.setFinestScale(1);return o.calc(a,b,None),o.calc(b,a,None)
def esc_ant(e):return ('tela',1-e)
def pega(d,t):   # chapinha: posição fracionada pelo movimento da imagem; processo: sempre quadro real, 1 para 1
    i=int(np.floor(t));u=t-i;A=q8(d,i)
    if u<.02:return np.float32(A)/255
    B=q8(d,i+1);h,w=A.shape[:2];f,g=[cv2.resize(z,(w,h))*(w/z.shape[1]) for z in fluxo(d,i)];Y,X=np.mgrid[:h,:w].astype('f4')
    a=cv2.remap(A,X-f[...,0]*u,Y-f[...,1]*u,2,borderMode=1);b=cv2.remap(B,X-g[...,0]*(1-u),Y-g[...,1]*(1-u),2,borderMode=1);return (np.float32(a)*(1-u)+np.float32(b)*u)/255
def jan(I,x,y,w,z=1.,px=.5,py=.45,fl=0):   # janela (em fração da imagem); z aproxima em torno de px,py
    h0,w0=I.shape[:2];w2=w/z;h=w*w0*H/W/h0;h2=h/z;x+=(w-w2)*px;y+=(h-h2)*py;s=W/(w2*w0);return cv2.warpAffine(I,np.float32([[s,0,-x*w0*s],[0,s,-y*h0*s]]),(W,H),flags=3 if s<1 else 2,borderMode=1)
def quente(I,g=1.):   # correção única: série fria do salão vai para o quente suave
    Y=(I@L_)[...,None];I=I*.94+Y*.06;c=np.clip(I,0,1)**.94*np.float32([.86,.985,1.09])*1.10*g;return np.where(c>.74,.74+.26*np.tanh((c-.74)/.30),c)
def claro(I):         # chapinha: salão branco, só aquece
    c=np.clip(I,0,1)**1.06*np.float32([.93,.985,1.035]);return np.where(c>.80,.80+.17*np.tanh((c-.80)/.20),c)
def soco(k,a=.05):return 1+a*(1-min(k,9)/9)**3      # aproximação curta no corte, na batida
def chap(t,z,px=.35,py=.4,esc=None,jn=(0,0,1)):
    I=pega('c',t);A=None
    if esc is not None:
        A=jan(claro(antes(I,np.zeros(I.shape[:2],'f4'))),*jn,z,px,py)
        if not isinstance(esc,tuple):return A
        m=esc[1][...,None];return jan(claro(I),*jn,z,px,py)*(1-m)+A*m
    return jan(claro(I),*jn,z,px,py)
def seda(im,u,f):      # brilho que corre pelos fios uma vez
    if not 0<u<1:return im
    Y=(im@L_)[...,None];b=np.exp(-((yy+(xx-540)*.30-(-200+2200*sv(u)))/150)**2)[...,None];quente_=np.clip((im[...,2:]-im[...,:1])*4,0,1);return im*(1+b*quente_*.42*np.clip(Y*2.2,0,1))
FIOS=(0,.10,.575)
def base_(f):
    k=lambda n:f-C[n]
    if f<30:return chap(1.25+f*.5,1.02+.05*f/30)
    if f<60:g=k('b');return jan(claro(pega('d',1.25+g*.5)),0,.02,.98,(1+.06*g/30)*soco(g),.5,.5)
    if f<120:g=k('antes');return chap(14.25+g*.5,(1+.05*g/60)*soco(g),.0,.4,esc=1,jn=FIOS)     # close só dos fios: sem mão nem orelha
    if f<150:g=k('tubo');return quente(jan(pega('tubo',2+g),0,.02,.84,(1+.06*g/30)*soco(g),.45,.5),1.12)
    if f<180:g=k('pente');return quente(jan(pega('pente',10+g),.10,.05,.90,(1+.05*g/30)*soco(g),.5,.45),1.06)
    if f<240:g=k('mecha');return quente(jan(pega('mecha',40+g),.02,.0,.96,(1+.06*g/60)*soco(g),.5,.45),1.06)
    if f<300:g=k('agua');return quente(jan(pega('agua',15+g),0,.46,.54,(1+.05*g/60)*soco(g),.2,.5),1.22)*np.float32([.90,1.01,1.])
    if f<360:g=k('escova');return quente(jan(pega('escova',2+g),.0,.0,.98,(1+.06*g/60)*soco(g),.5,.3),1.08)
    if f<420:   # acelera e freia no giro da escova
        g=k('seca');u=g/60;t=126+g;return quente(jan(pega('seca',float(t)),.02,.0,.96,(1+.05*u)*soco(g),.5,.45),1.14)
    if f<540:   # um plano só: a luz passa, a câmera recua e fica no cabelo inteiro
        g=k('rev');x=-260+1700*sv((g-8)/30);d_=(xx+(yy-960)*.16-x);e=1-np.clip(d_/26+.5,0,1);q=sv((g-34)/38);im=chap(18.125+g*.25,soco(g)*(1+.05*sv((g-72)/60)),.0,.4,esc=None if g>=36 else esc_ant(e),jn=(0,.10*(1-q),.575+.365*q))      # a luz passa no close; depois a câmera recua
        if 6<g<40:   # a luz passa e devolve o mel aos fios
            on=sv((g-6)/4)*sv((40-g)/4);im=im+(np.exp(-(d_/10)**2)*.75+np.exp(-(d_/70)**2)*.30)[...,None]*np.float32([.62,.84,1.])*on
        return seda(im,(g-60)/44,f)*(1+.12*sv((g-10)/30))
    return None
def rot(im,t,sub,k,fim):    # rótulo ANTES / DEPOIS, com filete dourado
    if k<=0 or k>=fim+3:return im
    a=1. if k<=fim else .5;q=sai_(k/12);x=72;w=int(150*q);z=im[312:316,x:x+w];im[312:316,x:x+w]=z*(1-a)+OUR*a
    im=pal(im,t,64,x,374,k,c='#FBF3E8',wg=800,arq='mon.ttf',esp=6,fim=fim);return pal(im,sub,32,x,422,k-4,c='#FBF3E8',wg=600,arq='mon.ttf',fim=fim-4) if sub else im
sai_=lambda x:1-(1-float(np.clip(x,0,1)))**3
def esc(im,a,y0,y1):return im*(1-a*sm_(Yg,y0,y1)[...,None]*(1-CAF*.6))
def ret(x0,y0,x1,y1,larg=0):
    p=Image.new('L',(W*2,H*2),0);r=(x1-x0);ImageDraw.Draw(p).rounded_rectangle((x0*2,y0*2,x1*2,H*2+2*r),r,**(dict(outline=255,width=larg) if larg else dict(fill=255)));a=np.float32(p.resize((W,H),3))/255
    return (a*(1-sm_(yy,y1-.6,y1+.6)) if y1 else a)[...,None]
@functools.lru_cache(1)
def janela():return ret(200,170,880,786),ret(56,60,1024,0,5)     # vídeo em arco; filete em portal até o pé
_lc=None
def marca_clara(im,k):
    global _lc
    if k<=0:return im
    if _lc is None:l=np.float32(cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-claro.png',-1))/255;l[...,:3]*=l[...,3:];_lc=l
    e=58/_lc.shape[0];lw=_lc.shape[1]*e;L=pf('edição por',30,'#2A1712',0,600,'mon.ttf')[1];x=W/2-(L+18+lw)/2;q=sai_(k/12);im=poe(im,pf('edição por',30,'#2A1712',0,600,'mon.ttf')[0],mat(x,1392,.5,0,60,30*2*1.15),q);return poe(im,_lc,mat(x+L+18,1382,e,0,0,_lc.shape[0]/2),q)
def seco(im,t,s,x,y,k,c,it=0,wg=700,arq=None,esp=0,dur=12):   # palavra sem sombra, para fundo claro
    if k<=0:return im
    q=sai_(k/dur);sp,L=pf(t,s,c,it,wg,arq,esp);return poe(im,sp,mat(x,y+24*(1-q),.5,0,60+L,s*2*1.15),sv(k/(dur*.6)))
@functools.lru_cache(1)
def _bot():return cv2.erode(np.clip(pil(np.zeros((H,W,3),'f4'),'MANDA “MORENA” NA DM',54,1130,np.float32([1,1,1]),'#FFFFFF',99,A=116,px=48)[...,0],0,1),np.ones((3,3)))
def reluz(im,u):      # brilho no botão, junto do toque final da música
    if not 0<u<1:return im
    b=np.exp(-((Xg*W+(Yg*H-1130)*.45-(60+960*sv(u)))/46)**2)*_bot();return im+(b*.42)[...,None]*OUR
def final(f):
    k=f-C['fim'];fundo=np.broadcast_to(hx('#E9D6C6'),(H,W,3))*(1.03-.13*np.clip(((Xg-.5)**2*2+(Yg-.30)**2*1.2),0,1))[...,None];I=jan(claro(pega('c',4.25+k*.36)),0,.0,1,1.0+.05*k/120,.3,.4)
    q=sai_(k/16);a,o=janela();s=1.56-.56*q
    a=cv2.warpAffine(a,np.float32([[s,0,540*(1-s)],[0,s,480*(1-s)]]),(W,H),flags=1,borderMode=1)[...,None] if s>1.001 else a
    e=.68*s;I2=cv2.warpAffine(I,np.float32([[e,0,540-e*540+30*q],[0,e,480-s*322]]),(W,H),flags=3,borderMode=1);im=fundo*(1-a)+I2*a
    lo=sv((k-8)/14);im=im*(1-o*lo*.9)+hx('#B9793F')*o*lo*.9
    x=W/2;E_='#2A1712';im=seco(im,'STUDIO',40,x+8,862,k-4,E_,0,700,'mon.ttf',16);im=seco(im,'Luz & Fio',160,x,1004,k-5,'#9A5626',1,dur=16)
    im=pil(im,'MANDA “MORENA” NA DM',54,1130,CAF,'#FBF3E8',k-10,A=116,px=48);im=seco(im,'Conta o histórico do seu fio',44,x,1252,k-22,E_,0,600,'mon.ttf');im=seco(im,'que eu te digo o caminho.',44,x,1308,k-24,E_,0,600,'mon.ttf');im=reluz(im,(k-57)/22);return marca_clara(im,k-28)
def bloco(im,ls,f,fim,s0=150,y=1010):   # maior tamanho que cabe até x=905
    w=lambda s_:max(sum(M.lgp(a,s_,b)+s_*.25 for a,_,b in l)-s_*.25 for l in ls)
    s_=s0
    while w(s_)>833:s_-=2
    y+=(len(ls)-1)*(s0-s_)*.5;return frase(im,ls,f,fim,y=y,s=s_,le_=1.08)
def quadro(f):
    if f>=C['fim']:im=final(f)
    else:
        im=np.clip(base_(f),0,None);im=im*(1-.14*np.clip(((Xg-.5)**2*2.0+(Yg-.48)**2*1.4),0,1)[...,None])
        for n,c0 in C.items():
            if 0<c0<=f<c0+6:im=im*(1+.09*(1-(f-c0)/6)**2)+OUR*.03*(1-(f-c0)/6)**2      # respiro de luz na batida
        topo=lambda im:im*(1-.30*(1-sm_(Yg,.20,.34))[...,None])
        if f<60:im=esc(im,.56,.42,.70);im=bloco(im,[[('Quer',-9,0),('luz,',-6,1)],[('mas',0,0),('sem',3,0)],[('ficar',6,0),('loira?',10,1)]],f,57)
        elif f<120:im=esc(topo(im),.34,.44,.70);im=rot(im,'ANTES','simulado por edição',f-62,54);im=bloco(im,[[('Castanho',64,0)],[('bonito,',68,0),('só',80,0)],[('que',82,0),('sem',84,0),('vida.',88,1)]],f,116)
        elif f<180:im=esc(im,.58,.44,.72);im=bloco(im,[[('A',122,0),('cor',124,0)],[('certa',128,1),('pro',132,0)],[('seu',136,0),('tom.',139,0)]],f,176)
        elif f<240:im=esc(im,.60,.44,.70);im=bloco(im,[[('Sem',182,0),('abrir',185,0)],[('mais',189,0),('do',192,0),('que',194,0)],[('o',198,0),('fio',200,1),('aguenta.',203,1)]],f,236)
        elif f<300:im=esc(im,.44,.48,.72);im=bloco(im,[[('E',242,0),('com',245,0)],[('tratamento',249,1)],[('junto.',255,0)]],f,296)
        elif f<420:im=esc(im,.62,.36,.66);im=bloco(im,[[('Cor',302,0),('bonita',305,1)],[('em',311,0),('fio',314,0)],[('quebrado',317,0)],[('não',352,0),('existe.',356,1)]],f,416,y=905,s0=142)
        else:
            im=esc(topo(im),.38,.44,.72);im=rot(im,'ANTES','simulado por edição',f-420+20,20+20);im=rot(im,'DEPOIS','',f-458,79)
            im=bloco(im,[[('Morena',454,0)],[('iluminada.',459,1)]],f,536,y=1040,s0=170);im=pal(im,'Sem virar loira.',64,76,1316,f-474,536-474,wg=700,arq='mon.ttf')
    im=halo(im,.10,.74) if f<C['fim'] else im;im=pil(im,'projeto demonstrativo • marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.80)
    return np.uint8(np.clip(grao(im,f,.008),0,1)*255+.5)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro(f),[1,96])
