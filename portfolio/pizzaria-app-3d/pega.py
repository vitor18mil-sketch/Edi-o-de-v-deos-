# fatia saindo: câmera travada no enquadramento do 1o quadro (mais aberto); bordas completadas com ele
import cv2,numpy as np,os
from quadros2 import grade
c=cv2.VideoCapture('v/30627970.mp4');fp=c.get(5);W,H=1080,1920
def red(a):return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
F=[]
while True:
    ok,a=c.read()
    if not ok:break
    F.append(red(a))
n=len(F);R=F[2];orb=cv2.ORB_create(4000);msk=np.full((H,W),255,'u1');msk[820:,:]=0;msk[:,1000:]=0
g=lambda a:cv2.cvtColor(a,6);k0,d0=orb.detectAndCompute(g(R),msk);bf=cv2.BFMatcher(cv2.NORM_HAMMING,True);P=[]
for i in range(0,n,5):
    k,d=orb.detectAndCompute(g(F[i]),msk);m=bf.match(d,d0);M,inl=cv2.estimateAffinePartial2D(np.float32([k[x.queryIdx].pt for x in m]),np.float32([k0[x.trainIdx].pt for x in m]),ransacReprojThreshold=2);P.append((i,np.hypot(M[0,0],M[1,0]),np.arctan2(M[1,0],M[0,0]),M[0,2],M[1,2],inl.sum()))
P=np.array(P);print(P[::8].round(3));co=[np.polyfit(P[:,0],P[:,j],4) for j in(1,2,3,4)];print('resíduo',[round(float(np.abs(np.polyval(co[j],P[:,0])-P[:,j+1]).max()),4) for j in range(4)])
def alin(i):
    s,r,x,y=[np.polyval(q,i) for q in co];M=np.float32([[s*np.cos(r),-s*np.sin(r),x],[s*np.sin(r),s*np.cos(r),y]])
    a=cv2.warpAffine(F[i],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4');w=cv2.warpAffine(np.pad(np.ones((H-24,W-24),'f4'),12),M,(W,H));w=cv2.GaussianBlur(cv2.erode(w,np.ones((21,21))),(0,0),7)[...,None]
    return a*w+R*(1-w)
N=90;U=np.array([1.75+9.0*float(np.interp(k/30,[0,.15,1.35,1.6,4],[0,.03,.93,1,1])) for k in range(N+1)]);U=np.convolve(np.pad(U,3,'edge'),np.ones(7)/7,'valid')*fp
os.makedirs('q/pega2',exist_ok=True)
for k in range(N):
    i0=int(U[k]);i1=max(i0+1,int(U[k]+(U[k+1]-U[k])*.6)+1);a=sum(alin(min(n-1,i)) for i in range(i0,i1))/(i1-i0);cv2.imwrite(f'q/pega2/{k:03d}.jpg',grade(a,1.45,.40,(.90,.95,.98),.93,.96),[1,95])
