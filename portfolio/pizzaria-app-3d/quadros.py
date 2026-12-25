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
q=sys.argv[1]
if q=='massa':   # golpe: cai em 34.0; começa com a massa no ar
    ts=[33.72+k/30 for k in range(66)]
    for k,a in enumerate(le(8190079,ts)):salva('massa',k,grade(corta(a,1990,1750),1.35,.35,(.88,.97,1.05)))
if q=='caixa':
    ts=[.78+k/30*.8 for k in range(62)]
    for k,a in enumerate(le(4169881,ts)):salva('caixa',k,grade(corta(a,1330,1300),1.75,.45,(.80,.95,1.08),1.05,.92))
if q=='peel':
    ts=[1.45+k/30*.72 for k in range(62)]
    for k,a in enumerate(le(10802656,ts)):salva('peel',k,grade(corta(a,1950,1900),1.0,.2,(.84,.97,1.08)))
if q=='pega':    # 8 s de fatia saindo em 1,45 s, com mistura de quadros (borrão de verdade)
    c=cv2.VideoCapture('v/30627970.mp4');fp=c.get(5);n=int(c.get(7));F=[]
    N=60;U=[1.75+(10.75-1.75)*float(np.interp(k/30,[0,.15,1.35,1.6,2],[0,.03,.93,1,1])) for k in range(N+1)]
    # suaviza a rampa
    U=np.convolve(np.pad(U,3,'edge'),np.ones(7)/7,'valid');c.set(1,int(U[0]*fp));pos=int(U[0]*fp);A=[]
    ok,a=c.read();cur=pos
    for k in range(N):
        i0=int(U[k]*fp);i1=max(i0+1,int(U[k]*fp+(U[k+1]-U[k])*fp*.6)+1);s=0;m=0
        while cur<i0:ok,b=c.read();a=b if ok else a;cur+=1
        while True:
            s=s+cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA).astype('f4');m+=1
            if cur+1>=i1:break
            ok,b=c.read();a=b if ok else a;cur+=1
        salva('pega',k,grade(s/m,1.45,.40,(.90,.95,.98),.93,.96))
if q=='perto':
    ts=[3.6+k/30*1.25 for k in range(54)]
    for k,a in enumerate(le(30627970,ts)):
        salva('perto',k,grade(cv2.resize(a,(1620,2880),interpolation=cv2.INTER_AREA),1.45,.40,(.90,.95,.98),.93,.96))
print(q,'ok')
