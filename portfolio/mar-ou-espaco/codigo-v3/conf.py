# pancada da musica x mudanca na imagem (quadros ja prontos)
import cv2,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor as T
P=os.environ.get('Q','q');N=2478
def g(i):
    q=cv2.imread(f'{P}/{i:04d}.jpg',cv2.IMREAD_REDUCED_COLOR_8);return None if q is None else q.astype('f4')
with T(3) as e:Q=list(e.map(g,range(N)))
print('faltam',[i for i in range(N) if Q[i] is None][:20],sum(q is None for q in Q))
if all(q is not None for q in Q):
    d=np.array([0]+[abs(Q[i]-Q[i-1]).mean() for i in range(1,N)]);print('parados',np.flatnonzero(d[1:]<.05)+1);L=np.array([q.mean() for q in Q]);print('laco: ultimo->0',abs(Q[0]-Q[-1]).mean().round(2),'vizinhos',d[1:4].round(2),d[-3:].round(2))
    s=d[1:]-np.maximum(np.r_[d[0],d[1:-1]],0);print('saltos',[(round((i+1)/30,2),round(float(d[i+1]),1)) for i in np.argsort(-d[1:])[:14]])
    print('luz por 2 s',[int(L[k:k+60].mean()) for k in range(0,N,60)])
    from numpy import argmax
    for h in(54.14,56.01,57.87,59.73,61.6,63.47,65.33,67.2,69.05,70.91,72.78,74.65,76.51,78.38,80.29):
        i=int(h*30);w=np.diff(L[i-6:i+9]);print(h,'subida em',round((i-6+argmax(w)+1)/30-h,3),round(float(w.max()),1),end=' | ')
