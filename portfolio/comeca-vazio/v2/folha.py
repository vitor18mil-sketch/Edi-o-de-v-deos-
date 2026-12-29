import cv2,glob,sys,numpy as np
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);T=[]
for p in sorted(glob.glob(d+'/*.jpg')):
    q=cv2.imread(p);q=cv2.resize(q,(w,w*16//9),interpolation=3);n=int(p[-8:-4]);cv2.putText(q,f'{n/20:.2f}',(5,18),0,.55,(0,255,255),1);T.append(q)
while len(T)%c:T.append(T[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
