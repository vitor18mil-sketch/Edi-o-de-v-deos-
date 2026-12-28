# recorte fino do portal na resolucao da foto (4 px da foto = 1 unidade da escala 1500)
import cv2,numpy as np,re
s=open('/tmp/claude-0/s/699197924864/scratchpad/lug/paletas.py').read();i=s.index("    T=[[");j=s.index("    from scipy.interp",i);ns={};exec(s[i:j].replace("    T=","T=",1),ns);T=ns['T']
from scipy.interpolate import CubicSpline as CS
tp=np.array(T[0][:9],'f4');u=np.linspace(52,1417,160);T[0]=[(a,float(b)) for a,b in zip(u,CS(tp[[0,2,4,5,7,8],0],tp[[0,2,4,5,7,8],1])(u))]+T[0][9:]
k=5979/1500;q=cv2.imread('/tmp/claude-0/s/699197924864/scratchpad/lug/o4026905.jpg');X0,Y0,X1,Y1=[int(v*k) for v in(260,340,1010,880)];q=q[Y0:Y1,X0:X1];E=.5;q=cv2.resize(q,None,fx=E,fy=E,interpolation=cv2.INTER_AREA)
f=lambda x,y:(((x/2+270)*k-X0)*E,((y/2+330)*k-Y0)*E)
m=np.zeros(q.shape[:2],'u1')
for p in T:cv2.fillPoly(m,[np.int32([f(*a) for a in p])],255)
# imagem equalizada localmente: tira o clarao e deixa so o contorno
a=cv2.GaussianBlur(q.astype('f4'),(0,0),1.5)+2;L=np.log(a);loc=np.dstack([L[...,c]-cv2.GaussianBlur(L[...,c],(0,0),60) for c in range(3)]);e=np.clip(128+loc*70,0,255).astype('u1')
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
g=np.full(m.shape,cv2.GC_BGD,'u1');g[cv2.dilate(m,K(23))>0]=cv2.GC_PR_BGD;g[m>0]=cv2.GC_PR_FGD;g[cv2.erode(m,K(15))>0]=cv2.GC_FGD
# por blocos, porque a luz muda muito da esquerda para a direita
out=np.zeros(m.shape,'f4');pes=out.copy();H,W=m.shape
for x0 in range(0,W,180):
    for y0 in range(0,H,180):
        x1,y1=min(W,x0+360),min(H,y0+360);gg=g[y0:y1,x0:x1].copy()
        if not((gg==1).any() and (gg%2==0).any()):r=(gg==1).astype('f4')
        else:
            try:cv2.grabCut(e[y0:y1,x0:x1].copy(),gg,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);r=(gg%2==1).astype('f4')
            except cv2.error:r=(m[y0:y1,x0:x1]>0).astype('f4')
        out[y0:y1,x0:x1]+=r;pes[y0:y1,x0:x1]+=1
r=out/pes
np.save('/tmp/claude-0/s/699197924864/scratchpad/tc/mg.npy',r.astype('f4'));np.save('/tmp/claude-0/s/699197924864/scratchpad/tc/mp.npy',m)
v=np.clip((a/255*3.2),0,1)**.6;w=v.copy();w[...,1]=np.where(r>.5,w[...,1]*.5+.5,w[...,1]);c=cv2.Canny(m,50,150)>0;w[c]=(0,0,1)
cv2.imwrite('/tmp/claude-0/s/699197924864/scratchpad/tc/v.jpg',w*255);print(m.shape)
