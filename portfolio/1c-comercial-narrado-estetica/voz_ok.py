# a fala do MP4 é a mesma da gravação? correlação por trecho e atraso
import numpy as np,librosa,subprocess
from mapa import VOZ
SR=16000;subprocess.run('ffmpeg -v error -y -i entrega/estetica_comercial_narrado_37s.mp4 -ac 1 -ar 16000 z_.wav',shell=True)
m,_=librosa.load('z_.wav',sr=SR);v,_=librosa.load('voz/voz_2_moretti.mp3',sr=SR)
for a,b,f in VOZ:
    x=v[int(a*SR):int(b*SR)];i=int(f/30*SR);y=m[max(0,i-800):i+len(x)+800];n=len(x)+len(y);c=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n)),n)[:1700];k=c.argmax();w=y[k:k+len(x)];w=w[:len(x)];print(f,'corr %.2f atraso %.0f ms'%(np.corrcoef(x[:len(w)],w)[0,1],(k-min(i,800))/16))
