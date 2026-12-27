import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt
for p in sys.argv[1:]:
    x,_=sf.read(p);n=1200;r=20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n,2)**2).mean((1,2)))+1e-7);i=84*2000//n
    print(p,'abaixo de -34:',[(round(k*n/2000),round(r[k])) for k in range(i,len(r)-32) if r[k]<-34])
    h=sosfilt(butter(4,250,'high',fs=48000,output='sos'),x.mean(1));print(' mono >250Hz por trecho:',[round(20*np.log10(np.sqrt((h[84*2000+int(a*96000):84*2000+int(b*96000)]**2).mean())),1) for a,b in((0,2),(2,3),(3,4),(4,5),(5,7),(7,8),(8,11.5))])
