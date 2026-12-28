import cv2,numpy as np
a=cv2.imread('o18714898.jpg');h,w=a.shape[:2];W=int(h*9/16);x0=int(w*.475)-W//2
c=cv2.resize(a[:,x0:x0+W],(2160,3840),interpolation=cv2.INTER_AREA);cv2.imwrite('p0.png',c)
s=cv2.resize(c,(1080,1920),interpolation=cv2.INTER_AREA);L=cv2.cvtColor(s.astype('f4')/255,cv2.COLOR_BGR2Lab);y,x=np.mgrid[:1920,:1080]
q=(L[...,1]>14)&(L[...,1]+L[...,2]>26)&(y>610)&(y<1283)&(x>95)&(x<985);q&=~((x>478)&(x<640)&(y>1195));q&=x<880*(y>1000)+985*(y<=1000)
m=np.full((1920,1080),cv2.GC_BGD,'u1');r=cv2.dilate(q.astype('u1'),np.ones((25,25)))>0
roof=np.zeros_like(m);cv2.fillPoly(roof,[np.array([[98,608],[250,660],[470,692],[700,696],[860,686],[975,655],[984,726],[930,745],[890,790],[600,800],[210,770],[110,715]])],1)
placa=(x>512)&(x<608)&(y>770)&(y<878);caps=np.zeros_like(m)
for a1,b1,c1,d1 in((235,338,965,1010),(380,492,945,995),(620,712,970,1010),(775,892,955,1000)):caps[c1:d1,a1:b1]=1
m[r|(roof>0)|placa|(caps>0)]=cv2.GC_PR_BGD
esc=(L[...,0]<38)&((roof>0)|(placa)|(caps>0))&~((L[...,2]<-9));m[esc]=cv2.GC_PR_FGD
m[cv2.erode(q.astype('u1'),np.ones((3,3)))>0]=cv2.GC_FGD
cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
f=((m==1)|(m==3)).astype('u1');n,lb,st,_=cv2.connectedComponentsWithStats(f)
for i in range(1,n):
    if st[i,4]<400:f[lb==i]=0
g=cv2.resize(f.astype('f4'),(2160,3840),interpolation=cv2.INTER_CUBIC);g=np.clip((cv2.GaussianBlur(g,(0,0),1.6)-.28)/.5,0,1)
g=cv2.ximgproc.guidedFilter(c,g,4,60) if hasattr(cv2,'ximgproc') else g
np.save('pm.npy',np.clip(g,0,1).astype('f2'))
v=c*g[...,None]+(1-g[...,None])*np.array([90,220,90]);cv2.imwrite('ver.jpg',np.hstack([cv2.resize(v[1150:2650].astype('u1'),(1080,750)),v[1200:1950,150:1230].astype('u1')]))
