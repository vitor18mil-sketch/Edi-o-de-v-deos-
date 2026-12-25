import cv2,numpy as np
c=cv2.VideoCapture('c/36293232.mp4');r=[]
while 1:
    o,f=c.read()
    if not o:break
    r.append(f)
np.save('q/olho_todo.npy',np.stack(r[:76]));print(len(r))
T=[cv2.resize(x,(270,480),interpolation=3) for x in r[:30]]
for k,t in enumerate(T):cv2.putText(t,str(k),(5,25),0,.8,(0,255,255),2)
cv2.imwrite('olho3.jpg',np.vstack([np.hstack(T[i:i+10]) for i in(0,10,20)]))
