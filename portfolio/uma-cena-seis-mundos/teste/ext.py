import cv2,numpy as np
c=cv2.VideoCapture('x4k.mp4');c.set(1,200);S=[];Y=[];p=None
for i in range(200,350):
    o,q=c.read();cv2.imwrite(f'fr/{i}.png',q,[1,1])
    if 262<=i<=293 and i%2==0:
        z=q[1500:2150,300:1440][::2,::2].copy();cv2.putText(z,str(i),(6,30),0,1,(0,0,255),2);S.append(z)
    # altura da borda de cima da xicara na coluna central
    k=cv2.GaussianBlur(cv2.cvtColor(q,6),(0,0),2).astype('f4')
    if p is not None and i>=240:
        a=k[1450:1750,600:1100];b=p[1420:1780,570:1130];r=cv2.matchTemplate(b,a,5);_,_,_,l=cv2.minMaxLoc(r);Y.append((i,l[0]-30,30-l[1]))
    p=k
print(Y);cv2.imwrite('ct.jpg',np.vstack([np.hstack(S[j:j+4]) for j in range(0,16,4)]))
