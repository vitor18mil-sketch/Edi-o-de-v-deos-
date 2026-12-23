# fecha furinhos pretos isolados na espuma (sobras da malha) — roda depois do acaba.py
import cv2,numpy as np,sys
FIX=[(113,134,699,960),(112,134,546,1225),(112,134,362,1091),(135,152,646,976)]
for i in range(112,153):
    f=f'pos/{i:04d}.jpg';a=cv2.imread(f);g=cv2.cvtColor(a,6)
    n,l,s,_=cv2.connectedComponentsWithStats((g<95).astype('uint8'),connectivity=8)
    m=np.zeros_like(g);k=[]
    for j in range(1,n):
        x,y,w,h,ar=s[j]
        if not(8<ar<1400 and 600<y<1300 and 150<x<950): continue
        if not any(a<=i<=b and abs(x-X)<9 and abs(y-Y)<9 for a,b,X,Y in FIX): continue
        q=(l==j).astype('uint8');r=cv2.dilate(q,np.ones((17,17)))-cv2.dilate(q,np.ones((9,9)))
        if np.percentile(g[r>0],8)>112 : m|=q;k.append((int(x),int(y),int(ar)))
    print(i,k)
    if k and len(sys.argv)<2:
        m=cv2.dilate(m,np.ones((9,9)));p=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA);p=cv2.GaussianBlur(p,(0,0),3)*1.
        w=cv2.GaussianBlur(m.astype('float32'),(0,0),1.5)[...,None]; w=np.clip(w*1.3,0,1)
        cv2.imwrite(f,np.clip(a*(1-w)+p*w,0,255).astype('uint8'),[1,97])
