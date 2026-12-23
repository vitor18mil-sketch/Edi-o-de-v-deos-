# apaga o emblema da roda e a bandeirinha do para-lama (marca real) na cena da garagem
import sys;sys.argv=['x','x','0'];from monta import *
n='garagem';k=275-245;q,r=pos(n,k);u=k/51;M=matriz(n,r,1.10-.06*sai(u),.5,.5);Mi=np.linalg.inv(M);i0=MET[n]['i0'];base=int(round(q));N=MET[n]['i1']
le=lambda i:cv2.imread(f'velho_ex/garagem/{i:04d}.jpg');A=le(base);h,w=A.shape[:2];P=[]
for p,(tx,ty) in (((86,1364),(46,60)),((338,792),(34,44))):
    c=cv2.perspectiveTransform(np.float32([[p]]),Mi)[0,0];P.append([c,tx,ty])
print(base,P);R={}
for d in(1,-1):
    G0=[cv2.cvtColor(A,6)]*2;C=[p[0].astype('f4').copy() for p in P];pr=cv2.cvtColor(A,6);i=base
    while i0<=i<=N and os.path.exists(f'velho_ex/garagem/{i:04d}.jpg'):
        g=cv2.cvtColor(le(i),6)
        if i!=base:
            F=cv2.calcOpticalFlowPyrLK(cv2.convertScaleAbs(pr,alpha=3),cv2.convertScaleAbs(g,alpha=3),np.float32([[c+o] for c in C for o in((0,0),(9,0),(-9,0),(0,11),(0,-11))]),None,winSize=(41,41),maxLevel=3)[0][:,0].reshape(2,5,2)
            C=[np.median(F[j]-np.float32([(0,0),(9,0),(-9,0),(0,11),(0,-11)]),0) for j in(0,1)]
        R[i]=[c.copy() for c in C];pr=g;i+=d
for i,C in sorted(R.items()):
    a=le(i);m=np.zeros((h,w),'u1');E=W/1140
    cv2.ellipse(m,tuple(int(x) for x in C[0]),(24,42),0,0,360,255,-1);cv2.ellipse(m,tuple(int(x) for x in C[1]),(21,33),0,0,360,255,-1)
    b=cv2.inpaint(a,m,7,cv2.INPAINT_TELEA);b=cv2.GaussianBlur(b,(0,0),2.5);s=cv2.GaussianBlur(m.astype('f4')/255,(0,0),3)[...,None];cv2.imwrite(f'ex/garagem/{i:04d}.jpg',np.uint8(np.clip(a*(1-s)+b*s,0,255)),[1,96])
print(len(R),R[min(R)],R[max(R)])
