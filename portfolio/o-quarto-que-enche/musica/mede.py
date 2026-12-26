# mede.py PASTA : volume por segundo, abertura, graves/brilho, final. So numeros; quem escolhe de ouvido e o Vitor
import sys,glob,numpy as np,librosa,pyloudnorm as pl
from concurrent.futures import ThreadPoolExecutor as T
def um(f):
    y,sr=librosa.load(f,sr=48000,mono=False);m=y.mean(0);d=[20*np.log10(np.sqrt((m[i:i+sr//2]**2).mean())+1e-6) for i in range(0,len(m)-sr//2,sr//2)];a=int(5.5*2);mx=lambda x:float(np.mean(x))
    g=np.diff(np.convolve(d,[.5,.5],'valid'));k=int(np.argmax(g[6:16])+6)
    return f'{f.split("/")[-1]:14s} {len(m)/sr:.1f}s LUFS {pl.Meter(sr).integrated_loudness(y.T):.1f} calmo {mx(d[1:a-1]):.0f} aberto {mx(d[a+2:a+13]):.0f} maior salto em {(k+1)/2:.1f}s  fim {d[-1]:.0f} corr {np.corrcoef(y)[0,1]:.2f}\n   '+' '.join(f'{v:.0f}' for v in d)
for r in T(4).map(um,sorted(glob.glob(sys.argv[1]+'/*_?.mp3'))):print(r)
