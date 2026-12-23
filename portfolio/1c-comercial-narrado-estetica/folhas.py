import cv2,numpy as np,os
os.makedirs('cliente',exist_ok=True);v=cv2.VideoCapture('entrega/estetica_comercial_narrado_37s.mp4');L=[];i=0;ant=None;S=[]
while True:
    ok,q=v.read()
    if not ok:break
    g=cv2.resize(q,(54,96),interpolation=3).astype('f4');S.append(0 if ant is None else abs(g-ant).mean());ant=g
    if i%14==6:a=cv2.resize(q,(240,427),interpolation=3);cv2.putText(a,f'{i/30:.1f}s',(5,20),0,.6,(0,230,255),2);L.append(a)
    if i in(30,80,200,330,366,530,650,775,850,906,1080):cv2.imwrite(f'cliente/e_{i:04d}.png',q)
    if i in(80,366,906):cv2.imwrite(f'entrega/estetica_comercial_qa{(80,366,906).index(i)+1}.png',q)
    i+=1
while len(L)%10:L.append(L[0]*0)
h=len(L)//10;m=(h+1)//2
for k,(a,b) in enumerate(((0,m),(m,h))):cv2.imwrite(f'cliente/folha_e{k+1}.jpg',np.vstack([np.hstack(L[r*10:r*10+10]) for r in range(a,b)]),[1,88])
S=np.array(S);print('quadros',i,'saltos',[(int(k),round(float(S[k]))) for k in np.where(S>18)[0]])
