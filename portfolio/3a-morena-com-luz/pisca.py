import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
c=cv2.VideoCapture('entrega/salao_real_22s.mp4');F=[]
while 1:
    ok,q=c.read()
    if not ok:break
    F.append(np.float32(cv2.resize(cv2.cvtColor(q,6),(270,480),interpolation=3)))
F=np.array(F);print(len(F))
# piscada = quadro que difere dos dois vizinhos, que são parecidos entre si
P=[]
for i in range(1,659):
    if any(abs(i-k)<2 for k in(30,60,120,150,180,240,300,360,420,480,540)):continue
    a,b,d=F[i-1],F[i],F[i+1];p=np.minimum(abs(b-a),abs(b-d))*(np.sign(b-a)==np.sign(b-d))-abs(a-d)*.5
    p=cv2.blur(np.clip(p,0,None),(9,9));y,x=np.unravel_index(p.argmax(),p.shape);P.append((round(float(p.max()),1),i,x*4,y*4))
print(sorted(P)[::-1][:12],'mediana',np.median([p[0] for p in P]))
