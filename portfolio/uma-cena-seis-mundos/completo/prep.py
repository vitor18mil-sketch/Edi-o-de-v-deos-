import cv2,numpy as np,sys
def pet():
    q=cv2.imread('ft/4041183.jpg');k=2133/500
    for j,(a,b,c,d) in enumerate([(488,238,592,340),(1000,98,1116,208),(1008,340,1104,438),(462,360,553,460),(862,382,967,490),(797,297,908,398)]):
        x0,x1=[int((v-375)*k) for v in(a,c)];y0,y1=int(b*k),int(d*k);p=24;x0=max(0,x0-p);y0=max(0,y0-p);r=q[y0:y1+p,x0:x1+p];lab=cv2.cvtColor(r,cv2.COLOR_BGR2LAB).astype('f4');h,w=r.shape[:2]
        bg=np.median(np.r_[lab[:8].reshape(-1,3),lab[-8:].reshape(-1,3),lab[:,:8].reshape(-1,3)],0);d_=np.hypot(lab[...,1]-bg[1],lab[...,2]-bg[2])
        m=np.where(d_>14,3,2).astype('u1');m[d_<5]=0;m[d_>24]=1;cv2.grabCut(r,m,None,np.zeros((1,65)),np.zeros((1,65)),4,1);o=((m==1)|(m==3)).astype('u1');n,l,st,ce=cv2.connectedComponentsWithStats(o)
        c0=np.array([w/2,h/2]);jb=1+np.argmax([s[4]/(1+.01*np.hypot(*(c-c0))) for s,c in zip(st[1:],ce[1:])]);o=(l==jb).astype('u1');o=cv2.morphologyEx(o,3,np.ones((15,15),'u1'));o=cv2.morphologyEx(o,2,np.ones((9,9),'u1'))
        A=cv2.GaussianBlur(cv2.erode(o,np.ones((5,5)))*255.,(0,0),1.6);S=300/max(h,w);cv2.imwrite(f'pc/p{j}.png',cv2.resize(np.dstack([r,A]).astype('u1'),None,fx=S,fy=S,interpolation=cv2.INTER_AREA))
def gra():
    q=cv2.imread('ft/942733.jpg');k=2119/500
    for j,(a,b,c,d) in enumerate([(1131,28,1322,138),(1258,195,1650,400),(1536,8,1590,90)]):
        x0,x1=[int((v-1083)*k) for v in(a,c)];y0,y1=int(b*k),int(d*k);r=q[y0:y1,max(0,x0):x1];d_=255.-r.min(2);A=np.clip((d_-22)/50,0,1);o=(A>.5).astype('u1');cn,_=cv2.findContours(o,0,1);o[:]=0;cv2.drawContours(o,[max(cn,key=cv2.contourArea)],-1,1,-1);A=cv2.GaussianBlur(cv2.erode(o,np.ones((7,7)))*255.,(0,0),2)
        S=320/max(r.shape[:2]);cv2.imwrite(f'pc/g{j}.png',cv2.resize(np.dstack([r,A]).astype('u1'),None,fx=S,fy=S,interpolation=cv2.INTER_AREA))
def fol():
    import subprocess;subprocess.run('curl -s -m 100 -o fl.mp4 https://videos.pexels.com/video-files/9350531/9350531-hd_1080_1920_30fps.mp4',shell=True);c=cv2.VideoCapture('fl.mp4');G=[]
    for i in range(100):
        o,q=c.read()
        if not o:break
        G.append(cv2.resize(cv2.cvtColor(q,6),(540,960),interpolation=3).astype('f4'))
    G=np.array(G);t=np.percentile(G,92);b=np.percentile(G,3);print('folhas',len(G),b,t)
    for i,g in enumerate(G):cv2.imwrite(f'el/l{i}.jpg',np.clip((g-b)/(t-b),0,1)*255)
def fim():
    c=cv2.VideoCapture('x4k.mp4');c.set(1,350)
    for i in range(350,420):
        o,q=c.read()
        if o:cv2.imwrite(f'fr/{i}.png',q,[cv2.IMWRITE_PNG_COMPRESSION,2])
    print('fim',i,o)
dict(p=pet,g=gra,l=fol,f=fim)[sys.argv[1]]()
