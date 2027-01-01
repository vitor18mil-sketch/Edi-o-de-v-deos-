import cv2,numpy as np,sys
def pos(a,b,gr=.012):
    x=cv2.imread(a).astype(np.float32)/255;h,w=x.shape[:2];k=w/1080
    l=x.max(2,keepdims=True);br=(x**1.25)*np.clip((l-.72)/.28,0,1)**1.5;g=0
    for s_,f in((5,.50),(18,.36),(60,.30),(150,.20)):g=g+f*cv2.GaussianBlur(br,(0,0),s_*k)
    hz=cv2.GaussianBlur(br,(0,0),sigmaX=70*k,sigmaY=1.3*k)*.28
    x=1-(1-np.clip(x,0,1))*(1-np.clip(g+hz,0,1))
    Y,X=np.mgrid[:h,:w];d=np.hypot((X-w/2)/w,(Y-h*.48)/h*1.1);x*=(1-.34*np.clip(d-.30,0,1)**1.3*2)[...,None]
    x+=np.random.default_rng(1).normal(0,gr,(h,w,1));cv2.imwrite(b,np.clip(x*255,0,255).astype(np.uint8))
if __name__=='__main__':pos(sys.argv[1],sys.argv[2])
