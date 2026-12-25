# tira da tábua os fios de queijo que sobraram quando a fatia já saiu
import cv2,numpy as np,shutil,os
o='q/pega2_o'
if not os.path.exists(o):shutil.copytree('q/pega2',o)
a=cv2.imread(f'{o}/070.jpg');P=np.int32([[545,885],[262,1155],[330,1290],[470,1330],[475,1690],[640,1690],[640,1330],[760,1300],[845,1160]]);Z=np.zeros(a.shape[:2],'u1');Z[905:1275,440:520]=1;Z[1235:1700,565:622]=1
l=cv2.cvtColor(a,cv2.COLOR_BGR2LAB).astype('f4');viz=cv2.medianBlur(a,0+61 if False else 5);b=l[...,0]-cv2.blur(l[...,0],(61,9));s=cv2.blur(l[...,2],(61,9))-l[...,2]
m=((b>13)&(l[...,0]>105)&(s>-4)).astype('u1')*Z;n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);k=np.zeros_like(m)
for i in range(1,n):
    if st[i,4]>60 and st[i,3]>22:k[lab==i]=1
k=cv2.dilate(k,np.ones((9,11)));c=cv2.inpaint(a,k,7,cv2.INPAINT_TELEA);K=cv2.GaussianBlur(k.astype('f4'),(0,0),2.5)[...,None]
y=np.arange(1920)[:,None,None]
for i in range(90):
    f=cv2.imread(f'{o}/{i:03d}.jpg').astype('f4');w=np.where(y<1230,np.clip((i-22)/7,0,1),np.clip((i-36)/5,0,1));cv2.imwrite(f'q/pega2/{i:03d}.jpg',(f*(1-K*w)+c*K*w).clip(0,255).astype('u1'),[1,95])
cv2.imwrite('b.png',np.hstack([a[800:1700],c[800:1700],cv2.cvtColor(k[800:1700]*255,8)]))
