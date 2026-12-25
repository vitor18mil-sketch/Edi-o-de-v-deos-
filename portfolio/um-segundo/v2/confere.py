import cv2,numpy as np,librosa,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
def le(f):i=cv2.imread(f'g/{f:04d}.png');return cv2.resize(i,(108,192),interpolation=3)
with ThreadPoolExecutor(4) as x:I=np.stack(list(x.map(le,range(834)))).astype('f4')/255
L=(I@np.float32([.114,.587,.299]))**2.2;d=np.abs(np.diff(I,axis=0)).mean((1,2,3));print('maiores saltos',[(int(i+1),round(float(d[i]),2)) for i in np.argsort(-d)[:26]]);print('emenda 833-0: %.3f'%np.abs(I[833]-I[0]).mean())
s=[]
for f in range(1,834):
    x=L[f]-L[f-1];v=1 if (x>.1).mean()>.25 else -1 if (x<-.1).mean()>.25 else 0
    if v and (not s or s[-1][1]!=v):s.append((f,v))
t=[a for a,_ in s];print('inversoes de luz',s);print('maximo de inversoes em 1 s (limite 6)',max(sum(a<=b<a+30 for b in t) for a in t));print('quadros quase pretos',[f for f in range(834) if I[f].max()<.12],'quase brancos',[f for f in range(834) if I[f].mean()>.88])
