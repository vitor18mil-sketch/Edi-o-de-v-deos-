import cv2,numpy as np
K=4
def L_(n):return cv2.imread(n+'_x4.png').astype('f4')
def fill(F,m,desl,s=40):   # apaga (m 0..1): cor suave vinda da volta + trama de um pedaco vizinho
    m=np.clip(m,0,1).astype('f4');ys,xs=np.where(m>.004);p=s*4;y0,y1,x0,x1=max(ys.min()-p,0),min(ys.max()+p,F.shape[0]),max(xs.min()-p,0),min(xs.max()+p,F.shape[1]);R=F[y0:y1,x0:x1];M=m[y0:y1,x0:x1];d=8
    r=cv2.resize(R,None,fx=1/d,fy=1/d,interpolation=cv2.INTER_AREA);b=(cv2.resize(cv2.dilate((M>.004).astype('f4'),np.ones((9,9))),r.shape[1::-1],interpolation=cv2.INTER_AREA)<.01).astype('f4')[...,None];x=r*b;w=b.copy();g=x.copy()
    ac=np.zeros_like(r);aw=np.zeros_like(b)
    for sg in(2,5,12,30,70):
        wb=cv2.GaussianBlur(b,(0,0),sg)[...,None];xb=cv2.GaussianBlur(x,(0,0),sg)/np.maximum(wb,1e-6);k=np.clip(wb*6,0,1)*(1-aw);ac+=xb*k;aw+=k
    low=np.where(b>0,r,ac/np.maximum(aw,1e-6))
    for _ in range(400):low=np.where(b>0,r,cv2.blur(low,(3,3)))
    low=cv2.resize(cv2.GaussianBlur(low,(0,0),1),(R.shape[1],R.shape[0]),interpolation=2)
    dx,dy=int(desl[0]*K),int(desl[1]*K);T=F[y0+dy:y1+dy,x0+dx:x1+dx];hi=T-cv2.GaussianBlur(T,(0,0),8);F[y0:y1,x0:x1]=R*(1-M[...,None])+(low+hi)*M[...,None];return F
def pol(F,p,b=1.2):
    m=np.zeros(F.shape[:2],'f4');cv2.fillPoly(m,[np.int32(np.array(p)*K)],1.);return cv2.GaussianBlur(m,(0,0),b*K)
def ret(F,x0,y0,x1,y1,b=1.2):return pol(F,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],b)
def espelha(F,x0,y0,x1,y1,eixo,pen,dy=0):
    x0,y0,x1,y1=[int(v*K) for v in(x0,y0,x1,y1)];e=int(eixo*K*2);dy=int(dy*K);src=F[y0+dy:y1+dy,e-x1:e-x0][:,::-1].copy();m=pol(F,pen,1.8)[y0:y1,x0:x1,None];d=F[y0:y1,x0:x1]
    df=(d-src);an=((m[...,0]>.01)&(m[...,0]<.25)).astype('f4');s=30;aj=cv2.GaussianBlur(df*an[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(an,(0,0),s),1e-4)[...,None];src=src+np.clip(aj,-14,14);F[y0:y1,x0:x1]=d*(1-m)+src*m;return F
def glifo(F,x0,y0,x1,y1,t=7,dil=11,b=2.5):   # mascara so do desenho (difere do tecido em volta)
    X=[int(v*K) for v in(x0,y0,x1,y1)];r=F[X[1]:X[3],X[0]:X[2]].clip(0,255).astype('u1');bg=cv2.medianBlur(cv2.resize(r,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),31 if min(r.shape[:2])>124 else 21);bg=cv2.resize(bg,r.shape[1::-1]);d=np.abs(r.astype('f4')-bg).max(2);m=np.zeros(F.shape[:2],'f4');m[X[1]:X[3],X[0]:X[2]]=cv2.dilate((d>t).astype('f4'),np.ones((dil,dil)));return cv2.GaussianBlur(m,(0,0),b)
