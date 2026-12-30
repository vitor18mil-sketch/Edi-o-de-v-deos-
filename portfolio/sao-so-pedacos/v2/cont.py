# o som do MP4 pronto, contra a gravacao do Vitor: o atraso tem que ser um so ate a virada, e um so depois dela
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfiltfilt,fftconvolve
S=48000;subprocess.run('ffmpeg -nostdin -y -v error -i entrega/sao_so_pedacos_v2.mp4 -ac 1 -ar 48000 m.wav',shell=True)
m=sf.read('m.wav')[0];o=sf.read('o.wav')[0].mean(1);h=butter(4,[200,9000],'band',fs=S,output='sos');m,o=sosfiltfilt(h,m),sosfiltfilt(h,o)
def f(t,b,w=.25,g=.12):
    x=m[int(t*S):int((t+w)*S)];p=max(0,int((t+b-g)*S));y=o[p:int((t+b+w+g)*S)];c=fftconvolve(y,x[::-1],'valid');e=np.concatenate([[0],np.cumsum(y**2)]);c/=np.sqrt((x**2).sum()*(e[len(x):]-e[:-len(x)]))+1e-9;j=c.argmax();return round(((p+j)/S-t)*1000,1),round(float(c[j]),3)
for n,ts,b in(('ate a virada',np.arange(.14,13.5,.1),.05),('depois',np.arange(13.83,18.3,.1),.189-13.8184)):
    R=[f(t,b) for t in ts];print(n,'atraso min/max ms',min(r[0] for r in R),max(r[0] for r in R),'semelhanca minima',min(r[1] for r in R),'trechos',len(R))
