import cv2,numpy as np,glob
I=cv2.imread(glob.glob('/root/.claude/uploads/*/72c5*.jpg')[0]).astype(np.float32)
H,W=I.shape[:2]
M=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1 in [(203,30,860,218),(352,215,860,342),(286,744,318,786),(192,783,262,813),(480,342,765,425),(600,460,900,962),(50,1478,850,1590)]: M[y0:y1,x0:x1]=1
# multigrid-ish laplace
def fill(I,M):
    out=I.copy();lv=[]
    a,m=I*(1-M[...,None]),(1-M).astype(np.float32)
    pyr=[(I,M)]
    while min(pyr[-1][0].shape[:2])>16:
        A,mm=pyr[-1];k=(1-mm).astype(np.float32)
        s=(A.shape[1]//2,A.shape[0]//2)
        w=cv2.resize(k,s,interpolation=cv2.INTER_AREA);v=cv2.resize(A*k[...,None],s,interpolation=cv2.INTER_AREA)
        pyr.append((v/np.maximum(w,1e-4)[...,None],(w<.01).astype(np.uint8)))
    x=pyr[-1][0].copy();mm=pyr[-1][1]; x[mm>0]=x[mm==0].mean(0)
    for A,mm in pyr[::-1]:
        x=cv2.resize(x,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_LINEAR);b=mm>0;x[~b]=A[~b]
        for _ in range(150):
            y=cv2.blur(x,(3,3),borderType=cv2.BORDER_REPLICATE);x[b]=y[b]
    return x
C=fill(I,M)
rng=np.random.default_rng(1);C[M>0]+=rng.normal(0,1.2,(int(M.sum()),1))
C=np.clip(C,0,255).astype(np.uint8);cv2.imwrite('hero.png',C)
# segmentação frascos
g=np.full((H,W),cv2.GC_BGD,np.uint8)
g[335:1355,100:612]=cv2.GC_PR_BGD
L=np.array([[130,350],[348,350],[362,1330],[112,1330]]);R=np.array([[395,445],[597,455],[552,1340],[360,1340]])
p=np.zeros((H,W),np.uint8);cv2.fillPoly(p,[L,R],1);g[p>0]=cv2.GC_PR_FGD
e=cv2.erode(p,np.ones((25,25)));g[e>0]=cv2.GC_FGD
cv2.grabCut(C,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
B=((g==1)|(g==3)).astype(np.uint8);B=cv2.morphologyEx(B,cv2.MORPH_CLOSE,np.ones((9,9)));cv2.imwrite('mask.png',B*255)
v=C.copy();v[B==0]=v[B==0]//4
cv2.imwrite('prep.jpg',np.hstack([C,v]));cv2.imwrite('z.jpg',cv2.resize(C[640:960,110:600],None,fx=2,fy=2))
