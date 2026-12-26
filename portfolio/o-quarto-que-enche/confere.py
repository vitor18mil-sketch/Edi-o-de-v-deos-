# confere.py PASTA_b saida.png : folha de quadros + diferenca entre quadros vizinhos + brilho
import cv2,numpy as np,glob,sys
F=[cv2.imread(f) for f in sorted(glob.glob(sys.argv[1]+'/*.png'))];G=[cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),(0,0),2).astype(np.float32) for f in F]
d=[float(np.abs(a-b).mean()) for a,b in zip(G,G[1:])];print(len(F),'dif',[round(v,1) for v in d]);print('brilho',[round(float(g.mean())) for g in G[::4]])
k=[cv2.resize(F[i],(270,480),interpolation=cv2.INTER_AREA) for i in np.linspace(8,len(F)-1,16).astype(int)];cv2.imwrite(sys.argv[2],np.vstack([np.hstack(k[:8]),np.hstack(k[8:])]))
