# textura do feed (posts inventados, em cinza) e do aparelho. Sem logotipo nem tela de rede real.
from pontos import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys
TW,TH=900,1948
def foto(k,w,h):
    # fotos genericas, desenhadas: morro, predio, xicara, praia, circulos... todas apagadas e parecidas
    r=np.random.default_rng(k+20);y,x=np.mgrid[0:h,0:w].astype(np.float32);x/=w;y/=h;a=.30+.10*(1-y)+.05*np.sin(x*3+k)
    t=k%5
    if t==0:
        for j in range(4):l=.45+.13*j+.10*np.sin(x*(3+j*1.7)+r.uniform(0,6))+.03*np.sin(x*17+j);a=np.where(y>l,.27-.045*j,a)
        a=np.where((x-.7)**2+((y-.25)*h/w)**2<.006,.52,a)
    elif t==1:
        for j in range(9):x0=j/9;hh=r.uniform(.25,.7);m=(x>x0)&(x<x0+.10)&(y>hh);a=np.where(m,.17+.05*(j%3)+.10*((np.sin(x*150)>.3)&(np.sin(y*110)>.2)),a)
    elif t==2:a=np.where(y>.62,.20,a);d=np.hypot((x-.5),(y-.55)*h/w);a=np.where(d<.24,.46-.5*(x-.5),a);a=np.where(d<.18,.19,a)
    elif t==3:a=np.where(y>.5,.24+.05*np.sin(y*70+np.sin(x*9)*2),a);a=np.where(y>.78+.05*np.sin(x*4),.40,a)
    else:
        for j in range(5):d=np.hypot(x-r.uniform(.1,.9),(y-r.uniform(.1,.9))*h/w);a=a+.06*(d<r.uniform(.12,.35))
    return cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2)
def icone(k,s,c):q=cv2.resize(M_[k],(s,s),interpolation=cv2.INTER_AREA).astype(np.float32)/255;return q*c
def post(k,preto=False,fonte=None):
    # 900 x 1240: cabecalho, foto, botoes, linhas
    P=np.full((1240,TW),.045,np.float32);im=Image.new('L',(TW,1240),11);d=ImageDraw.Draw(im);g=95 if not preto else 150
    d.ellipse((34,24,110,100),fill=g);d.rounded_rectangle((132,38,132+210+(k*37)%120,58),10,fill=g);d.rounded_rectangle((132,72,280,86),7,fill=g//2)
    d.rounded_rectangle((34,1140,34+520-(k*53)%200,1158),9,fill=g//2+8);d.rounded_rectangle((34,1180,34+330+(k*71)%240,1198),9,fill=g//3)
    P=np.array(im).astype(np.float32)/255;P[124:1034]=0.004 if preto else foto(k,TW,910)
    C=np.repeat(P[...,None],3,2)*np.array([1.06,1.,.96],np.float32)
    for j,q in enumerate((COR,BAL,AVI)):
        i=icone(q,66,1.);x=34+j*96;w=np.array([.20,.14,.95]) if(preto and q==COR) else np.full(3,.62 if preto else .36);C[1054:1120,x:x+66]=C[1054:1120,x:x+66]*(1-i[...,None])+i[...,None]*w
    return C.astype(np.float32)
def tela(rola,meio=3):
    # rola em pixels; o post preto e o de indice 'meio'
    I=np.full((TH,TW,3),.043,np.float32)
    for k in range(int(rola//1260)-1,int((rola+TH)//1260)+2):
        y=int(k*1260-rola);
        if y>=TH or y+1240<=0:continue
        p=post(k,k==meio);a,b=max(y,0),min(y+1240,TH);I[a:b]=p[a-y:b-y]
    return I
def aparelho(T):
    # moldura com cantos redondos; devolve cor e alfa em 980 x 2028
    b=40;w,h=TW+2*b,TH+2*b;m=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),250,fill=255);A=np.array(m.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
    n=Image.new('L',(w*2,h*2),0);ImageDraw.Draw(n).rounded_rectangle((b*1.1,b*1.1,w*2-b*1.1,h*2-b*1.1),215,fill=255);N=np.array(n.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
    y,x=np.mgrid[0:h,0:w].astype(np.float32);e=.10+.34*np.exp(-((x/w-.03)/.05)**2)+.20*np.exp(-((y/h-.0)/.02)**2)+.16*np.exp(-((x/w-.99)/.012)**2)
    I=np.repeat(e[...,None],3,2)*np.array([1.1,1.,.95],np.float32);t=np.zeros_like(I)+.008;q=Image.new('L',(TW*2,TH*2),0);ImageDraw.Draw(q).rounded_rectangle((0,0,TW*2-1,TH*2-1),180,fill=255);q=np.array(q.resize((TW,TH),Image.LANCZOS)).astype(np.float32)/255
    t[b:b+TH,b:b+TW]=t[b:b+TH,b:b+TW]*(1-q[...,None])+T*q[...,None];return I*(1-N[...,None])+t*N[...,None],A
def poe_plano(I,cam,Q,T,A):
    # Q: 4 cantos no mundo (sup-esq, sup-dir, inf-dir, inf-esq)
    X,Y,_=cam.ve(np.array(Q,float));h,w=T.shape[:2];M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(np.stack([X,Y],1)));s=(cam.W,cam.H);k=max(1,w/abs(X[1]-X[0]));g=(0,0)
    if k>1.2:T=cv2.GaussianBlur(T,g,k*.35);A=cv2.GaussianBlur(A,g,k*.35)
    t=cv2.warpPerspective(T*A[...,None],M,s,flags=cv2.INTER_LINEAR);a=cv2.warpPerspective(A,M,s,flags=cv2.INTER_LINEAR);return I*(1-a[...,None])+t
