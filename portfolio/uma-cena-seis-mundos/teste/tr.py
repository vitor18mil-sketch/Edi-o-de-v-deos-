import cv2,numpy as np,json
R=300;f=lambda i:cv2.cvtColor(cv2.resize(cv2.imread(f'fr/{i}.png'),(720,1280),interpolation=3),6)
E=lambda c,a:cv2.ellipse2Poly(c,a,0,0,360,4)
cor=np.zeros((1280,720),'u1')
cv2.fillPoly(cor,[E((432,656),(214,73))],255);cv2.fillPoly(cor,[np.array([(219,650),(644,650),(634,740),(600,830),(560,890),(520,935),(470,960),(400,960),(340,940),(300,900),(250,820),(222,740)])],255)
M={R:np.eye(2,3)};g=f(R);A=np.eye(3)
for i in range(R-1,212,-1):
    h=f(i);mm=cv2.warpAffine(cor,A[:2].astype('f4'),(720,1280));p=cv2.goodFeaturesToTrack(g,300,.004,7,mask=cv2.erode(mm,np.ones((5,5))))
    q,s,_=cv2.calcOpticalFlowPyrLK(g,h,p,None,winSize=(31,31),maxLevel=4);b,s2,_=cv2.calcOpticalFlowPyrLK(h,g,q,None,winSize=(31,31),maxLevel=4)
    ok=(s[:,0]>0)&(abs(b-p).max((1,2))<1);T,inl=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=2)
    A=np.vstack([T,[0,0,1]])@A;M[i]=A[:2].copy();g=h
np.save('cam.npy',np.array([M[i] for i in range(213,R+1)]))
S=[]
for i in(215,220,226,232,238,246,258,270):
    s=cv2.resize(cv2.imread(f'fr/{i}.png'),(720,1280),interpolation=3);m=cv2.warpAffine(cor,M[i].astype('f4'),(720,1280));c,_=cv2.findContours(m,0,1);cv2.drawContours(s,c,-1,(0,0,255),3);S.append(s[::2,::2])
cv2.imwrite('tt.jpg',np.hstack(S)[:520])
