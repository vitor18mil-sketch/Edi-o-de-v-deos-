# abertura de 48 quadros: quatro tiques de relogio (gravacao real, Freesound 417593, CC0) e depois o remix inteiro -> final.wav
import numpy as np,librosa,soundfile as sf,pyloudnorm as pl
from pedalboard import *
SR=48000;P=48*2000;x,_=sf.read('remix2.wav');x=x.T
y,_=librosa.load('s/tique_417593.mp3',sr=SR,mono=True);y=Pedalboard([HighpassFilter(120)])(y,SR)
e=abs(y);pk=[];i=0
while i<len(y):
    j=i+int(np.argmax(e[i:i+int(.9*SR)]));pk.append(j);i=j+int(.6*SR)
pk=[p for p in pk if p>2000 and p+12000<len(y) and e[p]>.3*e.max()][:8]
o=np.zeros((2,P+x.shape[1]));o[:,P:]=x
for n,q in enumerate((0,12,24,36)):
    p=pk[n];a=min(480,p);z=y[p-a:p+11000].copy()/e[p];z[:60]*=np.linspace(0,1,60);z[-3000:]*=np.linspace(1,0,3000)
    i=max(0,q*2000-a+240 if q else 0);o[:,i:i+len(z)]+=z*(.42+.06*n)          # cada tique um pouco mais perto
M=pl.Meter(SR);sf.write('final.wav',o.T,SR,subtype='PCM_24')
print('tiques em',[round(k/SR,2) for k in pk[:4]],'LUFS %.1f pico %.1f'%(M.integrated_loudness(o.T),20*np.log10(abs(o).max())),'dur %.2f'%(o.shape[1]/SR))
for q in range(0,72,12):s=o[:,q*2000:(q+12)*2000];print(q,'pico %.1f rms %.1f'%(20*np.log10(abs(s).max()),20*np.log10(np.sqrt((s**2).mean()))))
