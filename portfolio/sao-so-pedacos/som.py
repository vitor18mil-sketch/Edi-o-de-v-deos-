import librosa,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
s=44100;B=60/112*4;d=lambda x:10**(x/20);m=sf.read('mus.wav')[0].T;o=librosa.load('mar.mp3',sr=s,mono=False)[0];o=np.atleast_2d(o);o=np.vstack([o,o])[:2]
o=sosfiltfilt(butter(2,180,'high',fs=s,output='sos'),o);e=librosa.feature.rms(y=o.mean(0),frame_length=8192,hop_length=1024)[0];pk=e.argmax()*1024/s;print('onda: pico em %.1f s de %.1f'%(pk,o.shape[1]/s));o/=e.max()
def poe(t,g,ini,dur,fi,fo):
    x=o[:,int(ini*s):int((ini+dur)*s)].copy();n=x.shape[1];a=int(fi*s);b=int(fo*s);x[:,:a]*=np.linspace(0,1,a)**1.5;x[:,-b:]*=np.linspace(1,0,b)**1.5;p=int(t*s);n=min(n,m.shape[1]-p);m[:,p:p+n]+=x[:,:n]*g
D=o.shape[1]/s
poe(5*B,d(-31),max(0,pk-1),min(2.4,D-max(0,pk-1)-.01),.15,.8)
poe(9*B+.1,d(-29),0,min(6.9,D-.05),.4,2)
L=pl.Meter(s).integrated_loudness(m.T);m*=d(-15.2-L);c=d(-2.6);g=np.minimum(1,c/np.maximum(abs(m).max(0),1e-6));m*=uniform_filter1d(minimum_filter1d(g,400),260);n=int(789/30*s);m=m[:,:n];m[:,-int(.25*s):]*=np.linspace(1,0,int(.25*s));sf.write('fim.wav',m.T,s,subtype='PCM_24');print('LUFS',round(pl.Meter(s).integrated_loudness(m.T),1),'pico',round(20*np.log10(abs(m).max()),1))
