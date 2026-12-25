import cv2,numpy as np,sys
from lista import C
from concurrent.futures import ProcessPoolExecutor
def ex(n):
    i,t,*_,k=C[n];cv2.setNumThreads(1)
    if i=='eclipse':np.save(f'q/{n}.npy',cv2.imread('c/eclipse.jpg')[None]);return
    c=cv2.VideoCapture(f'c/{i}.mp4');fps=c.get(5);c.set(0,t*1000);r=[]
    F=[]
    need=int(np.ceil(k*fps/30))+1
    for _ in range(need):
        o,f=c.read()
        if not o:break
        F.append(f)
    r=[F[min(len(F)-1,int(round(j*fps/30)))] for j in range(k)]
    np.save(f'q/{n}.npy',np.stack(r))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as x:list(x.map(ex,sys.argv[1:] or list(C)))
