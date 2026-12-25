import cv2,numpy as np
Q=np.load('q/olho_todo.npy',mmap_mode='r');P={}
for k in list(range(0,4))+list(range(26,76)):
    f=cv2.cvtColor(Q[k][1700:2450,700:1400],cv2.COLOR_BGR2GRAY);f=cv2.GaussianBlur(f,(0,0),8);y0,x0=2080-1700-40,985-700
    m=(f<f[y0-60:y0+100,x0-90:x0+90].min()+14).astype('u1');n,l,st,ce=cv2.connectedComponentsWithStats(m)
    b=min(range(1,n),key=lambda i:np.hypot(ce[i][0]-x0,ce[i][1]-y0)+(1e4 if st[i][4]<4000 else 0));P[k]=(ce[b][0]+700,ce[b][1]+1700,np.sqrt(st[b][4]/np.pi))
for k in P:print(k,'%.0f %.0f r%.0f'%P[k],end=' | ')
np.save('q/pupila.npy',np.array([[k,*P[k]] for k in P]))
c=cv2.VideoCapture('c/854518.mp4');c.set(0,1000);r=[]
for _ in range(60):r.append(c.read()[1])
np.save('q/terra60.npy',np.stack(r))
