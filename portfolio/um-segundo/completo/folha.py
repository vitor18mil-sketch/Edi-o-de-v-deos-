import cv2,numpy as np,sys
n=int(sys.argv[1]);T=[]
for v in sys.argv[2:]:
    p=[int(z) for z in v.split('-')]
    for f in(range(p[0],p[1]+1,p[2]) if len(p)>1 else p):
        i=cv2.resize(cv2.imread(f'g/{f:04d}.png'),(300,533),interpolation=3);cv2.putText(i,str(f),(5,22),0,.7,(0,255,255),2);T.append(i)
while len(T)%n:T.append(T[0]*0)
cv2.imwrite('ve.jpg',np.vstack([np.hstack(T[k:k+n]) for k in range(0,len(T),n)]),[1,90])
