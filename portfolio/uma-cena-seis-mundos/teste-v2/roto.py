import cv2,numpy as np,sys
from scipy.interpolate import PchipInterpolator as PC
import teste as T
cv2.setNumThreads(1);K=[216,222,232,245,270,297]
V=np.array([[(16,20),(64,-10),(112,-6),(144,30),(136,70),(112,100),(102,140),(58,172),(0,140)],
[(22,50),(70,20),(118,24),(150,60),(142,100),(118,130),(108,168),(62,196),(5,165)],
[(0,165),(50,125),(95,128),(118,170),(105,195),(108,235),(88,272),(50,278),(0,250)],
[(0,215),(45,195),(82,194),(110,252),(98,275),(100,310),(70,356),(35,352),(0,330)],
[(0,250),(40,228),(82,226),(118,298),(100,310),(105,350),(68,396),(35,390),(0,355)],
[(0,250),(40,228),(88,228),(110,312),(104,345),(80,365),(45,408),(20,395),(0,365)]],'f4')
pv=PC(K,V)
def gf(I,p,r,e):
    b=lambda x:cv2.boxFilter(x,-1,(2*r+1,2*r+1));mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);q=mp-a*mi;return b(a)*I+b(q)
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    f=T.fr(i);s=cv2.resize(f,(360,640),interpolation=3);l=T.ms(i)
    g=cv2.cvtColor(cv2.resize(f,(1080,1920),interpolation=3),6).astype('f4')/255
    L=cv2.resize(l,(1080,1920),interpolation=1).astype('f4')/255;L=(L>.5).astype('f4');L=cv2.GaussianBlur(L,(0,0),2)
    q=gf(g,L,7,2e-4);q=np.clip((q-.22)/.56,0,1);q[cv2.erode((L>.5).astype('u1'),np.ones((19,19)))>0]=1;q[cv2.dilate((L>.5).astype('u1'),np.ones((19,19)))==0]=0
    # mao
    po=pv(i).astype('i4');z=np.zeros((640,360),'u1');cv2.fillPoly(z,[po],1);big=cv2.dilate(z,np.ones((23,23)));sml=cv2.erode(z,np.ones((23,23)))
    lab=cv2.cvtColor(s.astype('f4')/255,cv2.COLOR_BGR2LAB);h=np.degrees(np.arctan2(lab[...,2],lab[...,1]));c=np.hypot(lab[...,1],lab[...,2])
    m=np.zeros((640,360),'u1');m[big>0]=2;m[z>0]=3;m[sml>0]=1;m[l>128]=0;m[(big>0)&(lab[...,0]<30)]=0;m[(big>0)&(z==0)&(h>66)&(c>9)]=0
    try:cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    except cv2.error as e:print(i,e)
    r=((m==1)|(m==3)).astype('u1');n,ll,st,_=cv2.connectedComponentsWithStats(r)
    if n>1:r=(ll==1+st[1:,4].argmax()).astype('u1')
    r=cv2.morphologyEx(r,3,np.ones((7,7),'u1'));r[l>128]=0
    M=cv2.GaussianBlur(cv2.resize(r*255,(1080,1920),interpolation=2),(0,0),4.5).astype('f4')/255
    M=np.minimum(M,1-q)
    cv2.imwrite(f'mk/{i}.png',np.dstack([q*255,M*255,M*0]).astype('u1'))
