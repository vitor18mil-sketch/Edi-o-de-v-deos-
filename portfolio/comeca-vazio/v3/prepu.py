import cv2,numpy as np,librosa,json,glob
# miniaturas vivas 256x144 (12 quadros) e versoes verticais p/ visor
for n,N,x in(('coruja',60,.36),('tartaruga',60,.42),('camaleao',46,.5),('pavao',46,.55)):
    for k in range(12):
        I=cv2.imread(f'cl/{n}/{int(k*N/12):03d}.jpg');h=int(I.shape[1]*9/16);y=int((I.shape[0]-h)*.35);cv2.imwrite(f'v/u/{n}{k}.jpg',cv2.resize(I[y:y+h],(320,180),interpolation=3),[1,90])
    I=cv2.imread(f'cl/{n}/{int(N*.7):03d}.jpg');w=1215;a=int(np.clip(I.shape[1]*x-w/2,0,I.shape[1]-w));cv2.imwrite(f'v/u/v_{n}.jpg',cv2.resize(I[:,a:a+w],(620,1102),interpolation=3),[1,92])
C=dict(tigre=(1640,900),arara=(1330,900),zebra=(716,1000),leao=(1560,1100),flamingo=(1800,900),tucano=(1300,900),onca=(1200,700),betta=(1930,1050))
for n,(cx,cy) in C.items():
    I=cv2.imread(f'cl/f/{n}.jpg');H,W=I.shape[:2];w=min(W,int(H*16/9),2400);h=int(w*9/16);a=int(np.clip(cx-w/2,0,W-w));b=int(np.clip(cy-h/2,0,H-h));cv2.imwrite(f'v/u/{n}0.jpg',cv2.resize(I[b:b+h,a:a+w],(320,180),interpolation=3),[1,92])
    w=min(W,int(H*9/16));a=int(np.clip(cx-w/2,0,W-w));h=int(w*16/9);b=int(np.clip(cy-h/2,0,H-h));cv2.imwrite(f'v/u/v_{n}.jpg',cv2.resize(I[b:b+h,a:a+w],(620,1102),interpolation=3),[1,92])
y,s=librosa.load('rf/m.wav',sr=22050,offset=3.74);q=s//60;p=np.abs(y[:len(y)//q*q]).reshape(-1,q).max(1);json.dump([round(float(v/p.max()),3) for v in p],open('v/u/onda.json','w'))
