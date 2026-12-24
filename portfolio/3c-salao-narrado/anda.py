# continuidade: salto entre quadros vizinhos fora dos cortes, e tremida de nitidez
import cv2,numpy as np
from multiprocessing import Pool
def m(i):
    a=cv2.imread(f'f/{i:04d}.jpg',0);return cv2.resize(a,(270,480),interpolation=3).astype('f4'),cv2.Laplacian(a[250:900,200:850],5).var()
if __name__=='__main__':
    with Pool(3) as P:R=P.map(m,range(1110))
    d=np.array([0]+[abs(R[i][0]-R[i-1][0]).mean() for i in range(1,1110)]);n=np.array([r[1] for r in R]);med=np.array([np.median(d[max(0,i-6):i+7]) for i in range(1110)])
    print('saltos',[(i,round(float(d[i]),1),round(float(med[i]),1)) for i in range(1,1110) if d[i]>2.2*med[i]+.8]);print('parados',[i for i in range(1,1110) if d[i]<.12][:10]);print('nitidez alternada',round(float(np.median(abs(np.diff(n))/n[1:])),3),'brilho médio',[int(R[i][0].mean()) for i in range(0,1110,30)])
