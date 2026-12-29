import cv2,numpy as np
for n,ks in(('coruja',(2,16,30,45,60,80)),('pavao',(0,20,40))):
    I=cv2.imread(f'cl/{n}/{ks[2]:03d}.jpg').astype('f4');M=np.max([cv2.imread(f'cl/{n}/m{j:03d}.jpg',0).astype('f4')/255 for j in ks],0)
    I=cv2.resize(I,(480,540),interpolation=3);M=cv2.resize(M,(480,540),interpolation=3);c=(cv2.GaussianBlur(cv2.dilate(M,np.ones((25,25))),(0,0),3)<.05).astype('f4');a=0;t=0
    for sg in(8,20,45,100,220):
        b=cv2.GaussianBlur(I*c[...,None],(0,0),sg);d=cv2.GaussianBlur(c,(0,0),sg)[...,None];g=np.clip(d*3,0,1);a=a+b/(d+1e-4)*g*(1-t);t=t+g*(1-t)
    k=cv2.GaussianBlur(cv2.erode(c,np.ones((9,9))),(0,0),5)[...,None];r=I*k+a*(1-k);r=cv2.resize(np.clip(r,0,255).astype('u1'),(1920,2160),interpolation=2);cv2.imwrite(f'cl/{n}/placa.jpg',r,[1,95]);cv2.imwrite(f'pl_{n}.jpg',cv2.resize(r,(480,540)))
