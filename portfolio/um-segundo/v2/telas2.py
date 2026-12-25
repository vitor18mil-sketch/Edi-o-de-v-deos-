# cada imagem da rajada, quadro a quadro, com o circulo sempre no mesmo lugar e tamanho (match cut)
import cv2,sys,os;cv2.setNumThreads(1)
import numpy as np
from motor import *
from relogio_limpo import limpa
from concurrent.futures import ProcessPoolExecutor
NQ=dict(eclipse=1,lua=1,relogio=20,balanco=20,turbina=10,roda=11,buraco=10,fogos=10,gazania=11,girassol=10,gota=11,tunel=10,lente=10)
def quadros(n):
    i,t,*_=C[n]
    if i=='eclipse':return [cv2.imread('c/eclipse.jpg')]
    c=cv2.VideoCapture(f'c/{i}.mp4');fps=c.get(5);c.set(0,t*1000);k=NQ[n];need=int(np.ceil(k*fps/30))+1;F=[]
    for _ in range(need):
        o,f=c.read()
        if not o:break
        F.append(f)
    return [F[min(len(F)-1,int(round(j*fps/30)))] for j in range(k)]
def um(n):
    i,t,cx,cy,rx,ry,k=C[n];os.makedirs('t2',exist_ok=True);G=None
    for j,f in enumerate(quadros(n)):
        sx,sy=R0/rx,R0/ry;g=cv2.resize(f,None,fx=sx,fy=sy,interpolation=cv2.INTER_AREA if sx<1 else cv2.INTER_CUBIC);x,y=cx*sx,cy*sy
        h,w=g.shape[:2];c=CV//2;l,tp=int(round(c-x)),int(round(c-y));r,b=CV-l-w,CV-tp-h
        z=g[max(0,-tp):h+min(0,b),max(0,-l):w+min(0,r)];base=None;y0,x0=max(0,tp),max(0,l);base=cv2.copyMakeBorder(z,y0,CV-y0-z.shape[0],x0,CV-x0-z.shape[1],cv2.BORDER_REFLECT_101)
        q=8;bx0,by0,bx1,by1=x0+q,y0+q,min(CV,l+w)-q,min(CV,tp+h)-q
        if G is None:
            yy,xx=np.mgrid[0:CV,0:CV].astype('f4');dx,dy=xx-c,yy-c
            with np.errstate(all='ignore'):
                kx=np.where(dx>0,(bx1-c)/dx,np.where(dx<0,(bx0-c)/dx,1e9));ky=np.where(dy>0,(by1-c)/dy,np.where(dy<0,(by0-c)/dy,1e9))
            kb=np.minimum(kx,ky);rr=np.hypot(dx,dy);bx=np.maximum(np.maximum(bx0-xx,xx-bx1),np.maximum(by0-yy,yy-by1));d=np.minimum(np.clip(bx+200,0,None)*(float(bx.max())>0),np.clip(rr-R0*1.12,0,None)).astype('f4');G=(None,None,d,rr)
        mx,my,d,rr=G;z=base.astype('f4')
        if n in ESC:
            fundo=np.median(np.concatenate([z[by0:by1:9,bx0+3],z[by0:by1:9,bx1-3]]),0) if n!='fogos' else np.float32([12,4,6]);a=np.clip(d/90,0,1)[...,None];z=z*(1-a)+fundo*a
        elif d.max()>10:
            for sg,q in((12,40),(45,110),(120,230)):
                p=cv2.resize(z,None,fx=.25,fy=.25,interpolation=3);bl=cv2.resize(cv2.GaussianBlur(p,(0,0),sg/4),(CV,CV));a=np.clip(d/q,0,1)[...,None];z=z*(1-a)+bl*a
        if n=='fogos':z*=np.clip((R0*1.02-rr)/90,0,1)[...,None]**.8
        if n=='balanco':z=limpa(np.clip(z,0,255).astype('u1')).astype('f4')
        if n=='lua':z*=np.clip((R0*1.045-rr)/14,0,1)[...,None]
        z*=1-.62*np.clip(d/520,0,1)[...,None];cv2.imwrite(f't2/{n}_{j:02d}.jpg',np.clip(z,0,255).astype('u1'),[1,96])
    return n
if __name__=='__main__':
    with ProcessPoolExecutor(3) as x:print(*x.map(um,sys.argv[1:] or NQ))
