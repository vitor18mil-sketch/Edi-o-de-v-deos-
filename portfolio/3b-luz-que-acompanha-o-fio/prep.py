import cv2,numpy as np
from multiprocessing import Pool
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s);cv2.setNumThreads(1)
A=cv2.imread('x/v/0001.png');h,w=A.shape[:2];ox,oy=int(.50*w)-150,int(.262*h)-80
E0=(ox+400,oy+198);px=(int(.19*w),int(.46*w),int(.14*h),int(.27*h));T=cv2.resize(A[px[2]:px[3],px[0]:px[1]],None,fx=.25,fy=.25,interpolation=3)
def v(i):
    I=cv2.imread(f'x/v/{i:04d}.png');q=cv2.resize(I,None,fx=.25,fy=.25,interpolation=3);r=cv2.matchTemplate(q[:int(.4*h/4)],T,cv2.TM_CCOEFF_NORMED);_,s,_,p=cv2.minMaxLoc(r);dx,dy=p[0]*4-px[0],p[1]*4-px[2]
    F=np.float32(I)/255;R=np.random.default_rng(i);e=1-.009*(i-1);c0=(px[0]+dx+(E0[0]-px[0])*e,px[2]+dy+(E0[1]-px[2])*e);m=np.zeros((h,w),'f4');cv2.ellipse(m,(int(c0[0]),int(c0[1])-4),(int(225*e),int(104*e)),4,0,360,1.,-1);m=G(m,9)
    M_=cv2.resize(cv2.medianBlur(cv2.resize(I,None,fx=.5,fy=.5,interpolation=3),45),(w,h),interpolation=2);b=G(np.float32(M_)/255,5);n=G(R.normal(0,1,(h,w)).astype('f4'),1.1)
    F=F*(1-m[...,None])+(b+n[...,None]*.005)*m[...,None];x,y=int(c0[0]),int(c0[1]);cr=F[max(0,y-200):y+200,max(0,x-450):x+420]
    cv2.imwrite(f'x/v2/{i:04d}.png',cv2.resize(np.uint8(np.clip(F,0,1)*255),(1404,int(h*1404/w)),interpolation=3));return i,round(s,3),dx,dy,np.uint8(np.clip(cr*2.5,0,1)*255)
def wq(i):
    I=cv2.imread(f'x/w/{i:04d}.png');cv2.imwrite(f'x/w2/{i:04d}.png',cv2.resize(I,(1404,int(I.shape[0]*1404/I.shape[1])),interpolation=3))
if __name__=='__main__':
    with Pool(3) as P:
        O=P.map(v,range(1,24));P.map(wq,range(1,32))
    print([(o[:4]) for o in O]);L=[cv2.resize(np.pad(o[4],((0,400-o[4].shape[0]),(0,870-o[4].shape[1]),(0,0))),(435,200)) for o in O[::4]];cv2.imwrite('m.png',np.hstack(L))
    cv2.imwrite('wz.png',np.hstack([np.uint8(np.clip(cv2.imread(f'x/w/{i:04d}.png')[1500:2700,700:2100]*1.8,0,255))[::2,::2] for i in(5,9,13)]))
