import cv2,numpy as np
c=cv2.VideoCapture('cf.mp4');n=int(c.get(7));A=[]
for k in np.linspace(0,n-1,25):c.set(1,int(k));A.append(cv2.resize(c.read()[1],(1080,1920),interpolation=3))
pl=np.median(A,0).astype('f4');c.set(1,20)
for i in range(20,145):
    q=cv2.resize(c.read()[1],(1080,1920),interpolation=3).astype('f4')
    if i<30:continue
    d=abs(cv2.GaussianBlur(q-pl,(0,0),1.2)).max(2);b=cv2.morphologyEx(((d>30)&(cv2.GaussianBlur(q.max(2),(0,0),2)>92)).astype('u1'),3,np.ones((9,9),'u1'));b=cv2.morphologyEx(b,2,cv2.getStructuringElement(2,(15,15)));k,l,st,_=cv2.connectedComponentsWithStats(b);V=q.max(2);S=V-q.min(2);o=np.zeros_like(b)
    ar=np.bincount(l.ravel());v=np.bincount(l.ravel(),V.ravel())/ar;s=np.bincount(l.ravel(),S.ravel())/ar;h=np.bincount(l.ravel(),d.ravel())/ar
    ok=(ar>500)&(v>118)&(s>52)&(h>48);ok[0]=False;o=ok[l].astype('u1')
    cn,_=cv2.findContours(o,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o[:]=0;cv2.drawContours(o,cn,-1,1,-1);k2,l2,s2,_=cv2.connectedComponentsWithStats(o);bd=np.minimum.reduce([s2[:,0],s2[:,1],1080-s2[:,0]-s2[:,2],1920-s2[:,1]-s2[:,3]]);pe=np.clip((bd-3)/70,0,1);a=np.clip(cv2.GaussianBlur(cv2.erode(o,cv2.getStructuringElement(2,(9,9)))*255.,(0,0),1.6),0,255)
    it=cv2.erode(o,cv2.getStructuringElement(2,(17,17))).astype('f4');sw=cv2.GaussianBlur(it,(0,0),4);sc=cv2.GaussianBlur(q*it[...,None],(0,0),4)/np.maximum(sw,1e-4)[...,None];u=(np.clip(cv2.GaussianBlur(it,(0,0),1.5)*1.0,0,1))[...,None];q=np.where(sw[...,None]>1e-3,q*u+sc*(1-u),q);a=a*(sw>1e-3)*cv2.dilate(pe[l2].astype('f4'),np.ones((5,5)))
    cv2.imwrite(f'el/c{i}.webp',np.dstack([np.clip(q*1.15,0,255),a]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,92])
