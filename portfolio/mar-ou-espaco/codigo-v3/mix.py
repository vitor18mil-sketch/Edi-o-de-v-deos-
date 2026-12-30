# so a musica dele: ganho unico, sem limitador nem compressao; 90 ms de saida no fim da gravacao
import soundfile as sf,numpy as np,pyloudnorm as pl
x,s=sf.read('../gr/m.wav');x=x if x.ndim>1 else np.stack([x,x],1);m=pl.Meter(s);l=m.integrated_loudness(x);g=min(-15-l,-2.5-20*np.log10(abs(x).max()))
n=int(82.6*s);y=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]*10**(g/20);f=int(.09*s);k=int(82.593*s);y[k-f:k]*=np.cos(np.linspace(0,np.pi/2,f))[:,None];y[k:]=0
print('antes',l,'ganho',g,'depois',m.integrated_loudness(y),'pico',20*np.log10(abs(y).max()));sf.write('final.wav',y,s,subtype='PCM_24')
