# tempo contínuo: descarta quadros repetidos da filmagem e cria os intermediários por fluxo óptico
import cv2,numpy as np,sys
from quadros2 import grade,corta,salva
def carrega(i,t0,t1,f):
    c=cv2.VideoCapture(f'v/{i}.mp4');fp=c.get(5);c.set(1,int(t0*fp));L=[];n0=int(t0*fp);p=None;rep=0
    for k in range(n0,int(t1*fp)+2):
        ok,a=c.read()
        if not ok:break
        a=f(a);g=cv2.resize(cv2.cvtColor(a,6),(270,int(a.shape[0]*270/a.shape[1])),interpolation=3).astype('f4')
        if p is not None and np.abs(g-p).mean()<lim:rep+=1;continue
        L.append((k/fp,a));p=g
    print(i,'fps',round(fp,2),'únicos',len(L),'repetidos',rep);T=np.linspace(L[0][0],L[-1][0],len(L)) if rep>2 else np.array([x[0] for x in L]);return T,[x[1] for x in L]
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def entre(a,b,u):
    if u<.04:return a
    if u>.96:return b
    h,w=a.shape[:2];e=.5;ga,gb=[cv2.resize(cv2.cvtColor(x,6),None,fx=e,fy=e,interpolation=3) for x in(a,b)];up=lambda f:cv2.resize(f,(w,h))/e
    f,r=up(D.calc(ga,gb,None)),up(D.calc(gb,ga,None));y,x=np.mgrid[0:h,0:w].astype('f4')
    u=float(u);q_=lambda z:z.astype('f4');A=cv2.remap(a,q_(x-f[...,0]*u),q_(y-f[...,1]*u),1,borderMode=1).astype('f4');B=cv2.remap(b,q_(x-r[...,0]*(1-u)),q_(y-r[...,1]*(1-u)),1,borderMode=1).astype('f4');return (A*(1-u)+B*u).astype('u1')
q=sys.argv[1]
C=dict(massa=(8190079,33.72,1.0,66,lambda a:corta(a,1990,1750),(1.35,.35,(.88,.97,1.05)),.25),
 caixa=(4169881,.78,.8,62,lambda a:corta(a,1330,1300),(1.75,.45,(.80,.95,1.08),1.05,.92),.12),
 perto=(30627970,3.6,1.25,54,lambda a:cv2.resize(a,(1620,2880),interpolation=cv2.INTER_AREA),(1.45,.40,(.90,.95,.98),.93,.96),.02))
i,t0,v,N,f,g,lim=C[q];T,F=carrega(i,t0-.05,t0+N/30*v+.1,f);ant=None;d=[]
for k in range(N):
    t=min(max(t0+k/30*v,T[0]),T[-1]-1e-6);j=int(np.searchsorted(T,t,'right')-1);j=min(j,len(F)-2);a=grade(entre(F[j],F[j+1],(t-T[j])/(T[j+1]-T[j])),*g);salva(q,k,a);s=cv2.resize(a,(270,480),interpolation=3).astype('f4')
    if ant is not None:d.append(np.abs(s-ant).mean())
    ant=s
d=np.array(d);m=np.convolve(np.pad(d,2,'edge'),np.ones(5)/5,'valid');print(q,'menor passo relativo à vizinhança: %.2f'%(d/m).min(),'quadros <.35:',int((d/m<.35).sum()))
