import cv2,numpy as np,teste as T
C=np.load('cam.npy');N=C.copy();R=[]
for i in range(218,246):
    m=cv2.imread(f'mk/{i}.png')[...,0]>128;m=cv2.resize(m.astype('u1'),(720,1280),interpolation=0);m[:, :]=m
    t=cv2.warpAffine(T.COR,C[i-213].astype('f4'),(720,1280))>0;y=np.where(t.any(1))[0];b0,b1=y[0],y[-1]
    k=m[b0+int((b1-b0)*.35):b0+int((b1-b0)*.75)];kt=t[b0+int((b1-b0)*.35):b0+int((b1-b0)*.75)]
    r=[np.where(q)[0][-1] for q in k if q.any()];rt=[np.where(q)[0][-1] for q in kt if q.any()]
    # fundo da xicara: so enquanto nao toca o pires
    col=m[:,400:470].mean(1)>.5;d=0
    if i<=240:
        s=(b0+b1)//2;e=s
        while e<1279 and col[e]:e+=1
        d=e-1-b1
    R.append((i,int(np.median(r)-np.median(rt)) if max(r)<715 else 0,int(d)))
print(R)
i=np.array([r[0] for r in R]);d=np.array([r[2] for r in R],float);d[(i>=232)]=0;d=np.clip(d,-40,3);d=np.convolve(np.pad(d,2,mode='edge'),np.ones(5)/5,'valid')
for a,b in zip(i,d):N[a-213][1,2]+=b
np.save('cam2.npy',N)
for i in range(218,301):
    m=cv2.imread(f'mk/{i}.png');q=m[...,0].astype('f4')/255;t=cv2.resize(cv2.warpAffine(T.COR,N[i-213].astype('f4'),(720,1280)),(1080,1920))
    if i<234:
        v=np.zeros((1920,1080),'f4');yy,xx=np.mgrid[0:1920,0:1080];y=np.where((t>0).any(1))[0];cx=np.where((t>0).any(0))[0].mean();dl=cv2.GaussianBlur(cv2.dilate(t,np.ones((21,21))).astype('f4')/255,(0,0),3);keep=np.maximum(dl,((yy>1080)|((xx<cx)&(yy<y[-1]+8))).astype('f4'));q=q*keep
    q=np.maximum(q,cv2.GaussianBlur(cv2.erode(t,np.ones((5,5))).astype('f4')/255,(0,0),2))
    cv2.imwrite(f'mf/{i}.png',np.dstack([q*255,np.minimum(m[...,1],255*(1-q)),t]).astype('u1'))
S=[]
for i in(219,222,226,231,238,250,270,296):
    s=cv2.resize(T.fr(i),(1080,1920),interpolation=3).astype('f4');m=cv2.imread(f'mf/{i}.png').astype('f4')/255;o=s*.25+np.array([255,60,0.])*.4*m[...,:1]*0+s*.75*m[...,:1]
    o=o*(1-m[...,1:2]*.6)+np.array([0,200,0.])*m[...,1:2]*.6;t=cv2.warpAffine(T.COR,(N[i-213]*np.array([1,1,1.])).astype('f4'),(720,1280));c,_=cv2.findContours(cv2.resize(t,(1080,1920)),0,1);cv2.drawContours(o,c,-1,(0,0,255),4);S.append(cv2.resize(o,(360,640),interpolation=3)[:480])
cv2.imwrite('mm.jpg',np.vstack([np.hstack(S[:4]),np.hstack(S[4:])]))
