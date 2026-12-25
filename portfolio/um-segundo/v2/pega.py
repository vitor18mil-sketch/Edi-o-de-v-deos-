import cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
# nome:(clipe, inicio s, quadros, passo s, escala, recorte x0,x1 em fracao)
L=dict(nuv=('11745320',24,1,0,1,0,1),nuv2=('11745320',52,1,0,1,0,1),cid=('19297594',1,1,0,1,0,1),rua=('37675189',9,30,1/30,.5,0,1),ruaG=('37675189',9,1,0,1,0,1),ruas=('19298496',3,1,0,1,0,1),brasa=('4389495',3.5,1,0,1,0,1),
sky=('32976289',29.4,66,1/30,.80,.625,1),
fogo=('11804373',29.3,172,1/30,1,0,1),fais=('29936073',5.6,125,1/30,1,0,1),
tinta=('9669108',1.6,90,1/25,1,0,1),onda=('33672927',2,100,1/30,.7,0,1),gal=('856528',1,72,1/24,1,0,1),puf=('855557',44,1,0,1,0,1))
def um(n):
    cv2.setNumThreads(1);i,t,k,dt,e,a,b=L[n];c=cv2.VideoCapture(f'c/{i}.mp4');r=[]
    if dt<0:t=t+dt*(k-1)
    c.set(0,t*1000);fps=c.get(5);pos=0;o,f=c.read()
    for j in range(k):
        alvo=int(round(j*abs(dt)*fps))
        while pos<alvo:
            o,g=c.read();pos+=1
            if o:f=g
        f_=f[:,int(a*f.shape[1]):int(b*f.shape[1])];g=f_ if e==1 else cv2.resize(f_,None,fx=e,fy=e,interpolation=3);r.append(g)
    if dt<0:r=r[::-1]
    np.save(f'qn/{n}.npy',np.stack(r));return n,r[0].shape
if __name__=='__main__':
    with ProcessPoolExecutor(3) as x:print(*x.map(um,sys.argv[1:] or list(L)))
