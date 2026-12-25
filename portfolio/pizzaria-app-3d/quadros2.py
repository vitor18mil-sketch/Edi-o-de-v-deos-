# extrai e gradua as filmagens: massa, caixa, pega (fatia rápida), perto (fatia de perto), peel
import cv2,numpy as np,sys,os
W,H=1080,1920
def le(i,ts,bl=1):
    c=cv2.VideoCapture(f'v/{i}.mp4');fp=c.get(5);n=int(c.get(7));pos=-1;buf={}
    want=[]
    for t in ts:
        f=min(n-2,max(0,t*fp));want.append(f)
    k=0;c.set(1,int(want[0]));pos=int(want[0]);prev=None
    ok,a=c.read();ok,b=c.read()
    for f in want:
        while pos<int(f):
            a=b;ok,b2=c.read();b=b2 if ok else b;pos+=1
        yield a
curva=lambda x,g,co:np.clip(x,0,1)**g*(1-co)+co*(lambda y:y*y*(3-2*y))(np.clip(x,0,1)**g)
def grade(a,g=1.25,co=.35,ga=(.86,.96,1.04),sat=1.05,top=1.0):
    x=a.astype('f4')/255;x=curva(x,g,co)*np.float32(ga)*top;l=x@np.float32([.11,.59,.3]);x=l[...,None]+(x-l[...,None])*sat
    return np.clip(x*255,0,255).astype('u1')
def salva(d,k,a):
    os.makedirs('q/'+d,exist_ok=True);cv2.imwrite(f'q/{d}/{k:03d}.jpg',a,[1,95])
def corta(a,cx,larg,h=None,topo=0):
    x=int(cx-larg/2);b=a[:,max(0,x):x+int(larg)];return cv2.resize(b,(W,round(b.shape[0]*W/b.shape[1])),interpolation=cv2.INTER_AREA if larg>W else cv2.INTER_CUBIC)
io=lambda x:x*x*(3-2*x)
