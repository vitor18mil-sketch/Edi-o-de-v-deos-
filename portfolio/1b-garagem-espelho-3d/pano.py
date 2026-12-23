# cobre a espuma que atravessa o pano roxo na cena do couro — roda depois do acaba.py. uso: pano.py ini fim
import cv2,numpy as np,sys
B=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
o=[]
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    f=f'pos/{i:04d}.jpg';a=cv2.imread(f);h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV)
    c=((h[...,0]>125)&(h[...,0]<155)&(h[...,1]>95)&(h[...,2]>120)).astype('uint8')
    c=cv2.morphologyEx(c,cv2.MORPH_OPEN,np.ones((9,9)))
    n,l,s,_=cv2.connectedComponentsWithStats(c)
    if n<2: continue
    j=1+np.argmax(s[1:,4])
    if s[j,4]<25000: continue
    P=(l==j).astype('uint8');hu=cv2.convexHull(np.vstack(cv2.findContours(P,0,2)[0]));H=np.zeros_like(P);cv2.fillPoly(H,[hu],1)
    H=cv2.erode(H,np.ones((17,17)))
    w=((H>0)&(h[...,1]<95)&(h[...,2]>135)).astype('uint8')
    w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((3,3)))
    if w.sum()<12: continue
    w=cv2.dilate(w,np.ones((13,13)))&cv2.dilate(H,np.ones((9,9)))
    A=a.astype('float32');q=((P>0)&(w==0)).astype('float32')
    base=B(A*q[...,None],14)/np.maximum(B(q,14),1e-3)[...,None]            # cor do pano em volta
    ys,xs=np.where(w);dx=-90 if xs.mean()>np.where(P)[1].mean() else 90
    A2=np.where(q[...,None]>0,A,base);det=np.clip(A2-B(A2,6),-16,16);det=np.roll(det,dx,1);det*=np.roll(q,dx,1)[...,None]       # felpa copiada do lado
    k=np.clip(B(w.astype('float32'),2)*1.25,0,1)[...,None]
    r=np.clip(A*(1-k)+(base+det)*k,0,255).astype('uint8');cv2.imwrite(f,r,[1,97]);print(i,int(w.sum()),end=' ')
    o.append((i,np.hstack([a[620:1120],r[620:1120]])))
if o: cv2.imwrite('q6.jpg',np.vstack([o[k][1] for k in np.linspace(0,len(o)-1,4).astype(int)]))
