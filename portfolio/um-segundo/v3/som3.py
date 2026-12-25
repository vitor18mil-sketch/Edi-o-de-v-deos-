# musica 3 (Epica, original) + dois efeitos; as notas soltas da queda ganham um pouco de ataque (a propria nota da musica, sem som novo)
import numpy as np,librosa,pyloudnorm as pl
from scipy.io import wavfile;from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d as mx,gaussian_filter1d as gs,minimum_filter1d as mn
SR=48000;N=int(834/30*SR);P=lambda c,s=0:int(round((c*16+s)*1800/95/4));me=pl.Meter(SR)
x=wavfile.read('mus/pronta_trap_0.wav')[1].T.astype('f8')/32768;m=x.copy();assert x.shape[1]==N
hf=sosfiltfilt(butter(2,300,'high',fs=SR,output='sos'),x)
for c,s,db in((3,2,2),(3,5,3),(3,8,3),(4,6,7),(5,2,7),(5,5,7),(6,2,7)):
    a=int((c*16+s)*60/95/4*SR);e=hf[:,a-2400:a+4800];l=np.abs(librosa.stft(e.mean(0).astype('f4'),n_fft=512,hop_length=64)).sum(0);d=np.diff(l);p=a-2400+int(d.argmax())*64;print((c,s),'ataque em %.3f s, quadro %d, imagem no quadro %d'%(p/SR,round(p/SR*30),P(c,s)))
    t=(np.arange(N)-p)/SR;g=1+(10**(db/20)-1)*np.clip((t+.012)/.012,0,1)*np.exp(-np.maximum(t,0)/.16);k=slice(p-1200,p+60000);x[:,k]=x[:,k]*g[k]
def ef(n,f,db,sai=.5,antes=9,hp=60):
    z,_=librosa.load(f's/{n}.mp3',sr=SR,mono=False);z=np.atleast_2d(z);z=z if z.shape[0]==2 else np.vstack([z,z]);z=sosfilt(butter(2,hp,'high',output='sos',fs=SR),z);p=int(librosa.feature.rms(y=z.mean(0),frame_length=512,hop_length=64)[0].argmax()*64)
    a=max(0,p-int(antes*SR));z=z[:,a:p+int(1.4*SR)];p-=a;k=int(sai*SR);z[:,-k:]*=np.linspace(1,0,k)**1.5;z=z/abs(z).max()*10**(db/20);j=int(f/30*SR)-p;x[:,j:j+z.shape[1]]+=z
ef('onda_1',P(5,2)+1,-15);ef('fogo_1',531,-7,sai=.9,hp=260)
x*=10**((-14.2-me.integrated_loudness(x.T))/20);e_=mx(abs(x).max(0),480);x=x*gs(mn(np.minimum(1,.84/np.maximum(e_,1e-6)),1200),300);x*=min(1,10**(-1.2/20)/abs(x).max())
wavfile.write('som3.wav',SR,(x.T*32767).astype('i2'));print('LUFS %.1f pico %.1f'%(me.integrated_loudness(x.T),20*np.log10(abs(x).max())))
b=4*60/95;R=lambda a:int(20*np.log10(np.sqrt((a**2).mean())+1e-7));print([R(x[:,int(k*b*SR):int((k+1)*b*SR)]) for k in range(11)])
