# corta.py PASTA : escolhe a janela de 15,5 s, abertura em 6,0 s; antes dela o som fica abafado (dentro da agua) e abre sem corte
import sys,numpy as np,librosa,pyloudnorm as pl,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import maximum_filter1d as mx,minimum_filter1d as mn,gaussian_filter1d as gs
P=sys.argv[1];SR=48000;D=15.5;AB=6.0;sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
for nome,f,a in(('1-cristal','cristal_3',7.0),('2-cordas','cordas_6',7.5),('3-sonho','sonho_2',6.0)):
    y=librosa.load(f'{P}/{f}.mp3',sr=SR,mono=False)[0];m=y.mean(0);h=480;e=np.array([np.sqrt((m[i:i+2400]**2).mean()) for i in range(0,len(m)-2400,h)]);e=20*np.log10(e+1e-5)
    k=range(int((a-.6)*100),int((a+.6)*100));on=max(k,key=lambda i:e[i:i+25].mean()-e[i-25:i].mean())/100
    n=int(D*SR);o=int((on-AB)*SR);z=np.zeros((2,n));i0=max(0,-o);s=y[:,max(o,0):max(o,0)+n-i0];z[:,i0:i0+s.shape[1]]=s;t=np.arange(n)/SR
    ab=sm((t-AB+.22)/.34);lp=sosfiltfilt(butter(2,1100,'low',fs=SR,output='sos'),z,axis=1);x=(lp*.80+z*.10)*(1-ab)+z*ab
    x*=sm(t/.05)*(1-sm((t-D+1.6)/1.6));M=pl.Meter(SR)
    for _ in range(3):
        x*=10**((-15-M.integrated_loudness(x.T))/20);pk=mx(abs(x).max(0),480);x=x*gs(mn(np.minimum(1,.80/np.maximum(pk,1e-6)),1200),300)
    sf.write(f'{P}/{nome}.wav',x.T,SR,subtype='PCM_16');q=x.mean(0);v=[20*np.log10(np.sqrt((q[i:i+SR//2]**2).mean())+1e-5) for i in range(0,n-SR//2+1,SR//2)]
    print(nome,f,'inicio na original',round(on-AB,2),'LUFS %.1f pico %.1f'%(M.integrated_loudness(x.T),20*np.log10(abs(x).max())),'\n  ',*[f'{w:.0f}' for w in v],' antes/depois %.1f dB'%(np.mean(v[12:16])-np.mean(v[8:12])))
