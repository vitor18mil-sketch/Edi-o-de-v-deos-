import cv2,numpy as np
c=cv2.VideoCapture('cf.mp4');n=int(c.get(7));A=[]
for k in np.linspace(0,n-1,25):c.set(1,int(k));A.append(cv2.resize(c.read()[1],(1080,1920),interpolation=3))
pl=np.median(A,0).astype('f4');c.set(1,20);D=[]
for i in range(20,170):
    q=cv2.resize(c.read()[1],(1080,1920),interpolation=3).astype('f4');d=abs(cv2.GaussianBlur(q-pl,(0,0),1)).max(2);a=np.clip((d-20)/28,0,1);D.append(a.mean()*100)
    if i>=30:cv2.imwrite(f'el/c{i}.webp',np.dstack([np.clip(q*1.12,0,255),a*255]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,92])
print('densidade',np.round(D[::6],2))
c=cv2.VideoCapture('fu.mp4')
for i in range(0,70):
    q=c.read()[1];q=q[:, 700:1915];cv2.imwrite(f'el/f{i}.jpg',cv2.resize(cv2.cvtColor(q,6),(810,1440),interpolation=3))
