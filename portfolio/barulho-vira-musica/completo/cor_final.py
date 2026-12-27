# correcoes na montagem: letras do Remix inteiras, logo oficial por cima, aviso por ambiente, vinho na cortina
import cv2,numpy as np,math,os
from roteiro import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SM=lambda t:np.clip(t,0,1)
def ler(p,a=False):
    i=cv2.imread(p,-1);assert i is not None,p
    return (i if a else i[...,:3]).astype('f4')/65535.
def banda(i,f,e,y0,y1,pe=14):                     # troca as linhas y0..y1 pela faixa refeita, com emenda suave
    j=ler(f'cx/bx/{e}/{f:04d}.png');y=np.arange(i.shape[0]);m=(SM((y-y0)/pe)*SM((y1-y)/pe))[:,None,None].astype('f4');return i*(1-m)+j*m
def vinho(i):                                       # vermelho vivo da cortina puxado para o vinho; letra e metal nao mudam
    b,g,r=i[...,0],i[...,1],i[...,2];mx_=np.maximum(r,1e-4);s=SM((r-np.maximum(b,g))/mx_*1.6-.55)*SM(r*12)
    o=i.copy();o[...,2]=r*(1-.17*s);o[...,0]=b+.085*r*s;o[...,1]=g+.012*r*s;return o
def faixa(d,f,e):
    i=ler(f'{d}/{e}/{f:04d}.png')
    if e in 'HRSE' and 466<=f<=571:i=banda(i,f,e,340,722)
    if e=='N' and f>=597:i=banda(i,f,e,1182,1580)
    return vinho(i) if e=='R' else i
# aviso: cada ambiente tem a posicao que nao encosta na haste do fone
FO=ImageFont.truetype('fo/inter-tight-500-normal.ttf',26);TX_='projeto demonstrativo  •  produto fictício'
def _av(x0):
    A=Image.new('L',(1080,1920),0);g=ImageDraw.Draw(A);n=g.textlength(TX_,font=FO);x=(1080-n)/2 if x0==0 else 70 if x0<0 else 1010-n
    g.text((x,192),TX_,font=FO,fill=255);S=np.asarray(A.filter(ImageFilter.GaussianBlur(7)),'f4')/255;return np.asarray(A,'f4')/255,np.clip(S*1.3,0,.6)
AV={k:_av(k) for k in(-1,0,1)}
def lado(f,e):
    if e=='R' and 170<=f<240:return 1
    if e=='S' and 220<=f<276:return -1
    return 0
CR=np.float32([.93,.96,.97]);ES=np.float32([.04,.07,.12])
LOGO=cv2.imread('a/logo.png',-1).astype('f4')/255;LOGO[...,:3]*=LOGO[...,3:]
DU=lambda t:t
def cam(f):cy=-14.5+(.4)*L(f,582,676);return cy if f>=582 else -14.5
def logo(i,f):
    a=ease(L(f,597,602))
    if a<=0:return i
    cy=cam(f);px=1920*2.5/(-1.2-cy);w=1.9*px;an=math.atan2(.18,-cy);cz=.2
    # projecao do centro da placa (camera inclinada para o ponto z=.02)
    dy=-1.2-cy;dz=-.80-cz;zc=dy*math.cos(an)-dz*math.sin(an);yc=dy*math.sin(an)+dz*math.cos(an);w=1.9*4800/zc;X=540;Y=960-yc/zc*4800
    k=w/LOGO.shape[1];L2=cv2.GaussianBlur(LOGO,(0,0),max(.01,.42/k-.3));M=np.float32([[k,0,X-w/2+(k-1)/2],[0,k,Y-LOGO.shape[0]*k/2+(k-1)/2]])
    o=cv2.warpAffine(L2,M,(1080,1920),flags=cv2.INTER_LINEAR);h=math.exp(-max(0,f-600)/6.)*(f>=600)
    al=np.clip(o[...,3:]*a,0,1);r=i*(1-al)+o[...,:3]*a;gl=cv2.GaussianBlur(o[...,:3],(0,0),26);return r+gl*a*(.10+.35*h)
def letras(i,f):
    if not 466<=f<=571:return i
    p=f'cx/le/H/{f:04d}.png';m=ler(p,True)[...,3];m=m*(1-ease(L(f,563,567)))
    cl=np.zeros(1080,'f4');x=np.arange(1080)
    for a,b,e in faixas(f):
        if e=='S':cl=np.maximum(cl,SM(x+1-a*1080)*SM(b*1080-x))
    cor=np.float32([.880,.874,.875])[None,None]*(1-cl)[None,:,None]+np.float32([.041,.079,.143])[None,None]*cl[None,:,None];return i*(1-m[...,None])+cor*m[...,None]
def compor(d,f):
    r=np.zeros((1920,1080,3),'f4');x=np.arange(1080);A=np.zeros((1920,1080),'f4');S=A.copy();cl=np.zeros(1080,'f4')
    for a,b,e in faixas(f):
        m=(SM(x+1-a*1080)*SM(b*1080-x)).astype('f4');r+=faixa(d,f,e)*m[None,:,None];q=AV[lado(f,e)];A+=q[0]*m;S+=q[1]*m
        if e=='S':cl=np.maximum(cl,m)
    r=letras(r,f)
    if f>=597:r=logo(r,f)
    return aviso(r,A,S,cl)
def aviso(r,A,S,cl):
    r=r*(1-(S*(1-cl))[...,None]);c=CR[None,None]*(1-cl)[None,:,None]+ES[None,None]*cl[None,:,None];m=(A*.88)[...,None];return r*(1-m)+c*m
def abert(d,g):return aviso(ler(f'{d}/A/N/{g:04d}.png'),*AV[0],np.zeros(1080,'f4'))
