import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
g=cv2.resize(cv2.imread('g300.png'),(W,H),interpolation=3)
s=cv2.resize(g,(720,1280),interpolation=3)
def gc(prob,fg,bg):
    m=np.full(s.shape[:2],2,'u1')
    for p in prob:cv2.fillPoly(m,[np.array(p)],3)
    for p in bg:cv2.fillPoly(m,[np.array(p)],0)
    for p in fg:cv2.fillPoly(m,[np.array(p)],1)
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    r=((m==1)|(m==3)).astype('u1');n,l,st,_=cv2.connectedComponentsWithStats(r)
    r=(l==1+st[1:,4].argmax()).astype('u1')*255
    r=cv2.morphologyEx(r,3,np.ones((5,5),'u1'))
    return cv2.GaussianBlur(cv2.resize(r,(W,H),interpolation=2),(0,0),1.6).astype('f4')/255
E1=lambda c,a:cv2.ellipse2Poly(c,a,0,0,360,4)
lou=gc([E1((422,870),(310,165)),E1((432,650),(220,80)),[(140,645),(230,640),(270,860),(130,780)]],
 [E1((432,650),(195,60)),[(235,690),(630,690),(540,890),(470,945),(390,945),(310,870)],E1((410,985),(200,28))],
 [[(0,0),(720,0),(720,560),(0,560)],[(0,1045),(720,1045),(720,1280),(0,1280)],[(0,560),(130,600),(195,640),(140,650),(200,700),(140,745),(100,800),(0,1000)]])
mao=gc([[(0,360),(90,370),(190,470),(225,650),(210,740),(60,840),(0,780)]],
 [[(0,460),(90,470),(140,560),(170,640),(120,720),(60,760),(0,680)],[(110,470),(160,490),(180,600),(150,600)]],
 [[(0,0),(720,0),(720,350),(0,350)],[(260,0),(720,0),(720,1280),(260,1280)],[(0,870),(720,870),(720,1280),(0,1280)],[(190,430),(262,430),(262,640),(219,632),(203,580),(186,510)]])
mao=np.clip(mao-lou*.0,0,1)*(1-lou*(lou>.6))
yy,xx=np.mgrid[0:H,0:W].astype('f4')
# mesa: tudo que esta abaixo da borda da mesa e nao e louca nem mao
bor=np.interp(xx,[0,290,560,760,1080],[1000,865,880,960,1090]);mes=np.clip((yy-bor)/30,0,1)*(1-lou)*(1-mao)
fun=np.clip(1-lou-mao-mes,0,1)
L=(g.astype('f4')/255)**2.2
lum=L@np.array([.07,.72,.21],'f4')
def rad(cx,cy,rx,ry,p=1.):return np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**p)
def out(x):
    x=np.maximum(x,0);x=np.where(x>.7,.7+.3*np.tanh((x-.7)/.3),x);return np.clip(x,0,1)**(1/2.2)*255
C=lambda b,gg,r:np.array([b,gg,r],'f4')
def sat(x,k):y=(x@np.array([.07,.72,.21],'f4'))[...,None];return np.maximum(y+(x-y)*k,0)
rng=np.random.default_rng(3)
def grao(x,k):return x+cv2.GaussianBlur(rng.normal(0,k,(H,W)).astype('f4'),(0,0),.8)[...,None]*1.6
F=dict(ser='../bm/fo/instrument-serif-400-normal.ttf',seri='../bm/fo/instrument-serif-400-italic.ttf',fin='../bm/fo/inter-tight-300-normal.ttf',med='../bm/fo/inter-tight-500-normal.ttf',bar='fo/BarlowCondensed-SemiBoldItalic.ttf',bod='../bm/fo/bodoni-moda-400-normal.ttf',px='fo/PressStart2P-Regular.ttf')
def txt(im,itens):
    p=Image.fromarray(np.clip(im,0,255).astype('u1')[...,::-1]);d=ImageDraw.Draw(p)
    for t,f,tam,x,y,cor,an in itens:d.text((x,y),t,font=ImageFont.truetype(F[f],tam),fill=cor,anchor=an)
    return np.array(p)[...,::-1].astype('f4')
R={}
# 0 cru
R['cru']=txt(g.astype('f4'),[('Nada acontece nesta cena.','fin',68,540,330,(255,255,255),'mm')])
# 1 suspense: um so ponto de luz baixo, vindo da esquerda
suave=cv2.GaussianBlur(np.clip(lou+mao,0,1),(0,0),16);l=rad(330,1130,330,330,.9);x=sat(L,.72)*(C(1.0,.98,.9)*(.012+1.25*l[...,None]*(suave*(1-.25*cv2.GaussianBlur(mao,(0,0),16)))[...,None]+.035*fun[...,None]*rad(500,500,500,500)[...,None]+.5*mes[...,None]*rad(420,1500,420,170)[...,None]))
R['suspense']=txt(grao(out(x),3),[('Tinha alguma coisa','ser',92,540,395,(226,226,220),'mm'),('no café.','ser',92,540,495,(226,226,220),'mm')])
# 2 romance: sol baixo pela direita
sol=rad(1000,120,900,900,.8)[...,None]
x=sat(L,1.12)*C(.62,.9,1.18)*(.62+.75*sol+.55*(lou[...,None]*rad(900,1050,420,420)[...,None]))
hal=cv2.GaussianBlur(np.maximum(x-.45,0),(0,0),38);x=x+hal*.55+C(.05,.16,.34)*sol*.42*(1-lou*.75)[...,None]
R['romance']=txt(grao(out(x),3),[('Fica mais','seri',132,540,370,(255,246,230),'mm'),('um pouco.','seri',132,540,500,(255,246,230),'mm')])
# 3 esporte: refletor branco, contraste, placar de transmissao
x=sat(L,1.32)*C(1.06,1.02,.98);x=x**1.18*1.55;x*=(1-.55*fun*(1-rad(540,700,620,620)))[...,None]
im=out(x);b=cv2.GaussianBlur(im,(0,0),1.6);im=np.clip(im*1.55-b*.55,0,255)
def barra(im,pts,cor,a=1):
    m=np.zeros((H*2,W*2),'u1');cv2.fillPoly(m,[(np.array(pts)*2).astype(int)],255);m=cv2.resize(m,(W,H),interpolation=3)[...,None]/255.*a;return im*(1-m)+np.array(cor,'f4')*m
im=barra(im,[(80,250),(700,250),(676,340),(56,340)],(16,14,14));im=barra(im,[(700,250),(850,250),(826,340),(676,340)],(245,245,245))
im=barra(im,[(80,352),(330,352),(316,402),(66,402)],(245,245,245))
R['esporte']=txt(im,[('XÍCARA  1  x  0  PIRES','bar',66,110,296,(255,255,255),'lm'),("89'",'bar',66,764,296,(16,14,14),'mm'),('REPLAY','bar',42,196,378,(16,14,14),'mm'),('QUE POUSO!','bar',210,540,560,(255,255,255),'mm')])
# 4 comercial: luz de estudio, fundo limpo e cafe rico
bg=cv2.GaussianBlur(L,(0,0),30);y=sat(L,.9)
cafe=np.zeros((1280,720),'u1');cv2.ellipse(cafe,(432,672),(178,54),0,0,360,255,-1);cafe=cv2.GaussianBlur(cv2.resize(cafe,(W,H)),(0,0),9).astype('f4')/255
x=y*1.0;x=x*(1+lou*.28*(1-cafe))[...,None]
x=x*(1-cafe[...,None])+x*C(.42,.74,1.05)*cafe[...,None]
sh=(bg@np.array([.07,.72,.21],'f4'));sh=np.clip(sh/.35,.0,1.3)[...,None]
clar=C(.60,.72,.82)*(.74+.2*sh)*(.72+.42*rad(560,520,900,800)[...,None])
mm=np.clip((cv2.GaussianBlur(mao,(0,0),13)-.18)/.5,0,1);ll=np.clip(cv2.dilate(lou,np.ones((3,3)))*1.0,0,1);fs=np.clip(1-np.maximum(np.maximum(mm,ll),np.clip((yy-bor)/30+.5,0,1)),0,1)[...,None];x=x*(1-fs*.86)+clar*fs*.86
x*=(1+mes*.9*rad(560,1620,760,260))[...,None]
b=cv2.GaussianBlur(np.maximum(x-.6,0),(0,0),18);x=x+b*.18
im=out(x*1.02);z=1.2;im=cv2.warpAffine(im,np.float32([[z,0,640*(1-z)-70],[0,z,1160*(1-z)]]),(W,H),flags=2)
R['comercial']=txt(im,[('Feito para','bod',112,540,350,(58,34,22),'mm'),('a sua pausa.','bod',112,540,476,(58,34,22),'mm')])
# 5 documentario: luz natural, neutra, legenda de campo
x=sat(L,.82)*C(.97,1.0,.98)*1.12+.006
x*=(1-.38*rad(420,390,620,200))[...,None];im=out(x);im=barra(im,[(80,330),(84,330),(84,446),(80,446)],(255,255,255))
R['documentario']=txt(grao(im,2.5),[('Xícara comum','seri',84,112,360,(255,255,255),'lm'),('Volta ao pires sempre que alguém dá um gole.','med',40,112,426,(255,255,255),'lm')])
# 6 jogo: a mesma foto em pixels, paleta da propria foto
n=8;q=cv2.resize(np.clip(out(sat(L,1.45)**1.08*1.35),0,255).astype('u1'),(W//n,H//n),interpolation=3)
lab=cv2.cvtColor(q,cv2.COLOR_BGR2LAB).astype('f4');bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],'f4')/16-.47
lab[...,0]+=np.tile(bay,(H//n//4+1,W//n//4+1))[:H//n,:W//n]*9
_,k,c=cv2.kmeans(lab.reshape(-1,3),22,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS);q=cv2.cvtColor(np.clip(c[k.ravel()].reshape(lab.shape),0,255).astype('u1'),cv2.COLOR_LAB2BGR)
P=Image.new('L',(W//n,H//n),0);im=cv2.resize(q,(W,H),interpolation=0).astype('f4')
def cx(x0,y0,x1,y1,c):im[y0*n:y1*n,x0*n:x1*n]=c
cx(10,30,82,40,(20,16,16));cx(11,31,81,39,(250,250,250));cx(12,32,80,38,(40,32,30));cx(12,32,68,38,(70,190,90));cx(12,32,68,34,(130,230,150))
def som(t,f,tam,x,y,c,a):return[(t,f,tam,x+n,y+n,(16,14,20),a),(t,f,tam,x,y,c,a)]
R['jogo']=txt(im,som('ENERGIA','px',40,80,212,(255,255,255),'lm')+som('+10','px',120,540,440,(255,255,255),'mm')+som('DIA SALVO!','px',56,540,570,(255,255,255),'mm'))
for k,v in R.items():cv2.imwrite(f'w_{k}.png',np.clip(v,0,255).astype('u1'))
O=['suspense','romance','esporte','comercial','documentario','jogo']
t=[cv2.resize(np.clip(R[k],0,255).astype('u1'),(720,1280),interpolation=3 if k!='jogo' else 3) for k in O]
cv2.imwrite('seis.png',np.vstack([np.hstack(t[:3]),np.hstack(t[3:])]))
v=np.dstack([lou,mao,mes])*255;cv2.imwrite('masc.jpg',cv2.resize(v.astype('u1'),(360,640)))
cv2.imwrite('seis.jpg',cv2.resize(cv2.imread('seis.png'),(1440,1707),interpolation=3))
