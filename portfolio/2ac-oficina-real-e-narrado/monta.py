# 2A oficina real: filmagem e fotos reais (Pexels) + close 3D da pastilha. 30 qps, batida = 16 quadros, 672 quadros
import sys,os,json,glob;sys.path.insert(0,'../po');A_=sys.argv;sys.argv=['x']
from monta_po import *
sys.argv=A_
N=672;OUT={};LUM=np.float32([.114,.587,.299]);LA='#FF5A24';BR='#F5F5F0'
Yg,Xg=np.mgrid[:H,:W].astype('f4');Yg/=H;Xg/=W
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
lin=lambda p:np.float32(cv2.imread(p))/255
DIS=cv2.DISOpticalFlow_create(1)
def meio(a,b,t):
    if t<=.01:return a
    h,w=a.shape[:2];e=480/w;g=[np.uint8(cv2.resize(x[...,:3],None,fx=e,fy=e,interpolation=3).clip(0,1)@LUM*255) for x in(a,b)];g=[cv2.createCLAHE(3.,(6,8)).apply(x) for x in g]
    f=cv2.resize(G(DIS.calc(g[0],g[1],None),2.5),(w,h))/e;r=cv2.resize(G(DIS.calc(g[1],g[0],None),2.5),(w,h))/e;y,x=np.mgrid[:h,:w].astype('f4')
    A=cv2.remap(a,x-f[...,0]*t,y-f[...,1]*t,1,borderMode=1);B=cv2.remap(b,x-r[...,0]*(1-t),y-r[...,1]*(1-t),1,borderMode=1);return A*(1-t)+B*t
@functools.lru_cache(4)
def r3(q,i):
    n={'p1':64,'p2':112,'p3':80}[q];i=min(max(i,0),n)
    p=f'r/{q}/{i:04d}.png'
    while not os.path.exists(p) and i>0:i-=8;p=f'r/{q}/{i:04d}.png'
    a=np.float32(cv2.imread(p,-1))/255;a[...,:3]*=a[...,3:];return a
def tres(q,k):
    i=int(k//8)*8;a=meio(r3(q,i),r3(q,i+8),(k-i)/8);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);return np.clip(a+(a-G(a,1.6))*.55,0,1)
FD=None
def fundo_of(k,y=0,b=26,g=1.):
    global FD
    if FD is None:FD=lin('ex/fundo/0000.jpg')
    e=1.35;a=cv2.warpAffine(cv2.resize(G(cv2.resize(FD,(270,480),interpolation=3),b/4),(W,H)),np.float32([[e,0,-190+k*.5],[0,e,-300+y]]),(W,H),borderMode=1);return a*g
_pt=np.random.default_rng(4).random((46,5))
def poeirinha(im,f,a=.5):
    o=np.zeros((H//2,W//2),'f4')
    for x,y,v,r,z in _pt:
        X=(x+f*.0011*(v-.3)+.01*np.sin(f*.03+z*9))%1;Y=(y-f*.0013*(.3+z))%1;cv2.circle(o,(int(X*W/2*8),int(Y*H/2*8)),int((1.2+r*r*7)*8),float(.10+.25*v),-1,cv2.LINE_AA,3)
    return im+G(o,1.6).repeat(2,0).repeat(2,1)[...,None]*a*np.float32([.55,.75,1.])*(.25+np.clip(im@LUM,0,1)[...,None])
def grade(im,ex=1.,sat=.86,co=1.15):
    im=np.clip(im*ex,0,None);l=(im@LUM)[...,None];im=l+(im-l)*sat;im=im+np.float32([.022,.006,-.012])*(1-np.clip(l*2,0,1))+np.float32([-.03,-.004,.025])*np.clip(l*1.6-.6,0,1);im=np.clip(im,0,1.6);im=im/(1+np.maximum(im-.72,0)*.75);return np.clip((im-.36)*co+.36,0,1)
def foto(p,x0,y0,w,k,n,z0=1.,z1=1.14,dep=None,rot=(0,0),pan=(0,0)):
    """foto com câmera: aproxima, gira de leve e puxa o primeiro plano mais que o fundo (profundidade)"""
    im=_ft(p,x0,y0,w);h_,w_=im.shape[:2];u=k/n;u=u*.75+.25*sai(u*1.2);z=z0+(z1-z0)*u;r=np.radians(rot[0]+(rot[1]-rot[0])*u);X=(Xg-.5)*W/z;Y=(Yg-.5)*H/z;c,s=np.cos(r),np.sin(r);mx=c*X-s*Y+w_/2+pan[0]*(u-.5);my=s*X+c*Y+h_/2+pan[1]*(u-.5)
    if dep:
        cx,cy,rr,a=dep;d=np.exp(-(((mx-cx*w_)/(rr*w_))**2+((my-cy*h_)/(rr*w_))**2)**1.3)*a*(u-.35);mx-=(mx-cx*w_)*d;my-=(my-cy*h_)*d
    mx+=2.2*np.sin(k*.21);my+=1.8*np.sin(k*.17+1);return cv2.remap(im,np.float32(mx),np.float32(my),cv2.INTER_CUBIC,borderMode=2)
@functools.lru_cache(8)
def _ft(p,x0,y0,w):
    a=cv2.imread(f'foto/g{p}.jpg');h=int(w*16/9);a=a[y0:y0+h,x0:x0+w];return np.float32(cv2.resize(a,(1188,int(1188*a.shape[0]/w)),interpolation=cv2.INTER_AREA if w>1188 else cv2.INTER_CUBIC))/255
@functools.lru_cache(4)
def q_(n,i):return lin(f'ex/{n}/{i:04d}.jpg')
MM={n:json.load(open(f'ex/{n}/m.json')) for n in('lanterna','embaixo','mec')}
def filme(n,k,vel=1.,z=1.,cx=.5,cy=.5,t0=0,rot=0):
    m=MM[n];i=t0+k/30*vel*m['fp'];i=min(i,m['n']-1.01);j=int(i);t=i-j;a=q_(n,j);a=a if t<.04 else meio(a,q_(n,j+1),t);h,w=a.shape[:2];s=W/w*1.10*z
    M=cv2.getRotationMatrix2D((w*cx,h*cy),rot,s);M[0,2]+=W*cx-w*cx;M[1,2]+=H*cy-h*cy;M[0,2]=min(0,max(W-w*s,M[0,2])) if rot==0 else M[0,2];M[1,2]=min(0,max(H-h*s,M[1,2])) if rot==0 else M[1,2]
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=2)
def luz(im,p,a=.7,l=.16,ang=.35,cor_=(.92,.97,1.)):
    d=Xg*np.cos(ang)+Yg*np.sin(ang)*1.2-p;return im*(1+a*np.exp(-(d/l)**2)[...,None]*np.float32(cor_))
def escurece(im,y,s,a):return im*(1-a*np.exp(-(np.abs(Yg*H-y)/s)**2.6))[...,None]
def borra(im,ang,L):
    if L<2:return im
    n=int(L)//2*2+1;k=np.zeros((n,n),'f4');c=n//2
    for i in np.linspace(-c,c,n*2):k[int(round(c+i*np.sin(ang))),int(round(c+i*np.cos(ang)))]=1
    s=cv2.resize(im,(W//2,H//2),interpolation=3);k=cv2.resize(k,(n//2*2+1,)*2);return cv2.resize(cv2.filter2D(s,-1,k/k.sum(),borderType=2),(W,H))
def zoom_(im,z):return cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),borderMode=2)
def soco(im,k,f=.12,n=7):
    if k>=n:return im
    q=1-sai((k+.5)/n);r=zoom_(im,1+f*q)
    return r if k>3 else sum(zoom_(r,1+f*q*j*.16) for j in range(5))/5
def vinheta(im,a=.38):return im*(1-a*np.clip(((Xg-.5)/.62)**2+((Yg-.5)/.66)**2,0,1.4)**1.5)[...,None]
def halo(im,a=.22,l=.7):
    s=cv2.resize(im,(W//4,H//4),interpolation=3);b=np.clip(s-l,0,1);return im+cv2.resize(G(b,9)*.6+G(b,28)*.6,(W,H))*a*4
def grao(im,f,s=.014):
    r=np.random.default_rng(f%7+90);g=cv2.resize(r.normal(0,1,(H//2,W//2)).astype('f4'),(W,H));return im+g[...,None]*s*(1.1-np.clip(im@LUM,0,1)[...,None]*.7)
def tit(im,l,k,fim,x=76,y=330,s=165,p=1.0,al='e',vel=4):
    """l: [(linha, cor)]"""
    for j,(t,c) in enumerate(l):
        kk=k-j*vel;z=min(s,cabe(t,930 if y<800 else 850))
        if kk>0 and (fim is None or k<fim+8):
            Y=y+j*s*p;w=lg(t,z);a=cl(kk/5)*(1 if fim is None else 1-cl((k-fim)/5));sb=sombra_t(t,z);im=poe(im,sb,mat(x,Y+6,.5,0,120 if al=='e' else sb.shape[1]/2,z*ASC+60),a*.9);im=linha(im,t,z,x,Y,kk,None if fim is None else fim-j*vel,c,al=al)
    return im
@functools.lru_cache(None)
def sombra_t(t,s):return sombra(tx(t,s),20,.75,0)
PT=json.load(open('pontos.json'))
def cota(im,i,k,rot_,c,lado):
    """medida da massa: duas hastes e etiqueta com linha-guia"""
    if k<=0:return im
    p=PT[min(int(i),112)];b=p[:4] if lado<0 else p[4:];(x0,y0),(x1,y1)=b[0],b[1];xe,ye=b[2] if b[2][1]>b[3][1] else b[3];y=(y0+y1)/2;q=mola(k/14,2,6);o=np.zeros((H,W),'f4');h=46*q;e=lambda a:int(a*8)
    for x in(x0,x1):cv2.line(o,(e(x),e(y-h)),(e(x),e(y+h)),1.,5,cv2.LINE_AA,3)
    ex=(-150 if lado<0 else 170)*sai((k-3)/10);xx=x0 if lado<0 else x1;cv2.line(o,(e(x0),e(y)),(e(x1),e(y)),1.,5,cv2.LINE_AA,3)
    if abs(ex)>4:cv2.line(o,(e(xx),e(y)),(e(xx+ex),e(y)),1.,4,cv2.LINE_AA,3)
    im=im*(1-.6*np.clip(G(o,7)*1.6,0,1)[...,None]);im=im*(1-o[...,None])+hx(c)*o[...,None];return pilula(im,rot_,44,W/2+lado*(W/2-76),y-80,k-6,hx(LA) if lado<0 else hx(BR),BR if lado<0 else '#16181D','e' if lado<0 else 'd',px=16,py=13,w=900,wd=80)
def onda(im,k,y,A,c=LA):
    """o chiado desenhado: barras que tremem com o som"""
    r=np.random.default_rng(int(k)//2);n=46;o=np.zeros((H,W),'f4');en=cl(k/6)*(1 if k<64 else 1-cl((k-64)/12))
    for i in range(n):
        x=76+i*(W-152)/(n-1);g=np.exp(-((i/(n-1)-.5)/.33)**2);h=A*en*g*(.25+.75*abs(np.sin(i*2.3+k*1.9)*r.uniform(.5,1.)))+5;cv2.line(o,(int(x*8),int((y-h)*8)),(int(x*8),int((y+h)*8)),1.,9,cv2.LINE_AA,3)
    o=o[...,None]*cl(k/3);return im*(1-.5*np.clip(G(o,14)[...,None]*1.5,0,1))*(1-o)+hx(c)*o+G(o,16)[...,None]*hx(c)*.5
def audio(im,k,x,y,w=720):
    """mensagem de voz chegando"""
    if k<=0:return im
    q=mola(k/16,2.,6);h=132;p=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(p).rounded_rectangle((0,0,w*2-1,h*2-1),88,fill=255);a=np.float32(p)/255;b=np.zeros((h*2,w*2,4),'f4');b[...,:3]=a[...,None]*hx('#F5F5F0');b[...,3]=a
    o=np.zeros((h*2,w*2),'f4');cv2.circle(o,(132,132),84,1.,-1,cv2.LINE_AA);b[...,:3]=b[...,:3]*(1-o[...,None])+hx('#FF4A1C')*o[...,None];t=np.zeros_like(o)
    if k<20:cv2.fillPoly(t,[np.int32([(106,86),(106,178),(180,132)])],1.,cv2.LINE_AA)
    else:cv2.rectangle(t,(100,90),(122,174),1.,-1);cv2.rectangle(t,(142,90),(164,174),1.,-1)
    b[...,:3]=b[...,:3]*(1-t[...,None])+t[...,None];n=38;pr=cl((k-20)/80);r=np.random.default_rng(3)
    for i in range(n):
        X=262+i*23;al=14+58*abs(np.sin(i*.9)*r.uniform(.4,1))*(1+.25*np.sin(k*.6+i) if i/n<pr else 1);z=np.zeros_like(o[:, :1]);c=hx('#FF4A1C') if i/n<pr else hx('#B9B4AA');cv2.line(b,(int(X),int(132-al)),(int(X),int(132+al)),(*[float(v) for v in c],1.),10,cv2.LINE_AA)
    s=int(max(0,(k-20))/30);st=tx(f'0:{s:02d}',34,'#16181D',w=700,wd=100);b2=poe(b[...,:3].copy(),st,mat(w*2-190,144,1.,0,60,34*ASC));b[...,:3]=b2*(b[...,3:]>0)
    return poe(poe(im,sombra(b,30,.55,0),mat(x,y+14,.5*q,0,w+60,h+60)),b,mat(x,y,.5*(.5+.5*q),0,w,h),cl(k/3))
AV='projeto demonstrativo • marca fictícia';AV3='projeto demonstrativo • peça ilustrada em 3D'
@functools.lru_cache(None)
def _av(t):
    s=texto(t,34,700,arq='mon');L=s.shape[1]/2-60;w=int(L+44)*2;p=Image.new('L',(w,112),0);ImageDraw.Draw(p).rounded_rectangle((0,0,w-1,111),56,fill=255);a=np.float32(p)/255*.72;return np.dstack([a*GRA[0],a*GRA[1],a*GRA[2],a]),s
def avisa(im,t):
    b,s=_av(t);im=poe(im,b,mat(W/2,1461,.5,0,b.shape[1]/2,56));return poe(im,s,mat(W/2,1473,.5,0,s.shape[1]/2,34*ASC))
def quadro(f):
    if f<64:
        k=f;a=tres('p1',k);im=poeirinha(grade(fundo_of(k,120,30,.8)*(1-a[...,3:])+a[...,:3],1.25,.95,1.12),f);im=luz(im,-.2+k/64*1.7,.8,.16);im=soco(im,k,.16,9);im=escurece(im,470,330,.45)
        im=tit(im,[('ESSA PEÇA',BR),('CHEGOU AQUI',BR),('HOJE.',LA)],k+6,57,y=330,s=172,p=.97)
    elif f<176:
        k=f-64;a=tres('p2',k);im=poeirinha(grade(fundo_of(k,260,30,.9)*(1-a[...,3:])+a[...,:3],1.2,.95,1.12),f);im=luz(im,-.3+k/112*1.8,.7,.14);im=soco(im,k,.14,8);im=escurece(im,400,250,.4)
        im=tit(im,[('OLHA QUANTO',BR),('MATERIAL',BR)],k+3,50,y=330,s=160,p=.98);im=tit(im,[('JÁ FOI',BR),('EMBORA.',LA)],k-52,106,y=330,s=160,p=.98)
        im=cota(im,k,k-14,'SÓ ISSO',LA,-1);im=cota(im,k,k-30,'NOVA',BR,1)
    elif f<256:
        k=f-176
        im=grade(foto('6870299',1000,980,1540,k,80,1.,1.34,(.55,.5,.4,.12),(1.5,-1.2)),1.12,.92,1.12)
        tr=cl(1-abs(k-20)/26)*3;im=cv2.warpAffine(im,np.float32([[1.014,0,-7.5+tr*np.sin(k*3.7)],[0,1.014,-13+tr*np.sin(k*2.9)]]),(W,H),borderMode=2);im=luz(im,1.2-(k%32)/32*1.3,.5,.2);im=soco(im,k if k<32 else k-32,.14,7);im=escurece(im,1190,330,.62);im=onda(im,k+2,760,190)
        im=tit(im,[('É ESSE BARULHO',BR),('QUE VOCÊ OUVE',BR),('AO FREAR.',LA)],k-4,73,y=1085,s=140,p=.98)
    elif f<352:
        k=f-256
        if k<48:im=grade(filme('lanterna',k,.95,1.+.08*k/48,.5,.4),1.25,.9,1.12)
        else:im=grade(filme('embaixo',k-48,1.,1.+.12*(k-48)/48,.45,.2),.92,.8,1.15)
        im=soco(im,k if k<48 else k-48,.12,7);im=escurece(im,1230,290,.6)
        im=tit(im,[('DIAGNÓSTICO',BR),('ANTES.',LA)],k-3,36,y=1215,s=160,p=.98);im=tit(im,[('NÃO NO',BR),('ACHISMO.',LA)],k-49,90,y=1215,s=160,p=.98)
    elif f<448:
        k=f-352;j=k//32;u=k%32
        if j==0:im=grade(foto('30470930',1090,0,1200,u,32,1.,1.13,(.35,.62,.4,.12),(1.2,-.8)),.98,.9,1.1)
        elif j==1:im=grade(foto('34277926',960,0,1200,u,32,1.,1.14,(.42,.45,.33,.12),(-1.,.6)),1.12,.8,1.12)
        else:im=grade(foto('6870299',1290,0,2160,u,32,1.12,1.,(.35,.33,.35,.10),(-1.,.8),(60,0)),1.12,.92,1.12)
        im=luz(im,-.2+u/32*1.6,.5,.15);im=soco(im,u,.15,8);im=escurece(im,1290,240,.6)
        im=tit(im,[(('SAI A VELHA.','ENTRA A NOVA.','CONFERE TUDO.')[j],BR)],u,27,y=1330,s=190)
    elif f<512:
        k=f-448;a=tres('p3',k*.6);im=poeirinha(grade(fundo_of(k,60,30,.8)*(1-a[...,3:])+a[...,:3],1.15,.95,1.1),f);im=luz(im,-.3+k/80*1.7,.6,.15);im=soco(im,k,.14,8);im=escurece(im,460,300,.45)
        im=tit(im,[('E A PEÇA VELHA',BR),('VOLTA PRA',BR),('VOCÊ VER.',LA)],k-1,58,y=320,s=150,p=.98)
    else:
        k=f-512;im=grade(filme('mec',k,1.,1.+.07*k/160,.5,.35),1.2,.8,1.12);im=im*np.float32([1.,.96,.93]);b=G(cv2.resize(im,(W//4,H//4),interpolation=3),3);m=sm(Yg,.42,.62)[...,None];im=im*(1-m)+cv2.resize(b,(W,H))*m*.5;im=soco(im,k,.14,8);im=escurece(im,300,130,.55)
        t='OFICINA PONTO CERTO';im=simbolo(im,108,316,33,k-2,hx(LA),BRANCO);im=linha(im,t,52,158,334,k-3,None,BR,wd=100)
        im=tit(im,[('OUVIU UM BARULHO',BR),('DIFERENTE?',LA)],k-1,None,y=905,s=150,p=.90)
        im=audio(im,k-18,76+392,1126,784) if k<200 else im
        q=k-34;im=pilula(im,'MANDA UM ÁUDIO NO WHATSAPP',47,76,1262,q,hx('#FF4A1C'),BR,'e',px=30,py=25,w=900,wd=84);im=marca(im,k-52)
    im=grao(vinheta(halo(im)),f)
    return np.uint8(np.clip(avisa(im,AV3 if (f<176 or 448<=f<512) else AV),0,1)*255+.5)
if __name__=='__main__':
    d=sys.argv[1];a=sys.argv[2:];os.makedirs(d,exist_ok=True)
    for f in(range(int(a[1]),N,int(a[2])) if a[0]=='p' else [int(x) for x in a]):
        o=f'{d}/{f:04d}.jpg'
        if a[0]=='p' and os.path.exists(o):continue
        cv2.imwrite(o,quadro(f),[1,96])
