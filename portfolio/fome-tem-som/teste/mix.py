import numpy as np,librosa,pyloudnorm as pl,warnings;warnings.filterwarnings('ignore')
from pedalboard import *
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,minimum_filter1d
SR=48000;D=5.7333;N=int(D*SR);t=np.arange(N)/SR
def le(f,a=0,d=None):
    y,_=librosa.load(f,sr=SR,mono=False,offset=a,duration=d);return np.stack([y,y]) if y.ndim==1 else y[:2]
def em(y,i):
    o=np.zeros((2,N));a=max(0,-i);i=max(0,i);k=min(N-i,y.shape[1]-a);o[:,i:i+k]=y[:,a:a+k];return o
db=lambda x:10**(x/20)
rms=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9)
ref=int((2.0-.673)*SR);mu=em(le('mus/blues.mp3'),ref)
ch=le('fs/468911.mp3',4,D+.5)[:,:N];ch=Pedalboard([HighpassFilter(180),LowpassFilter(13000),PeakFilter(3200,2.5,.8)])(ch.astype('f4'),SR).astype(float)
ch*=db(-19-rms(ch))
# envelope: sozinha na abertura, recua nos golpes, volta na pausa da musica
ch*=np.interp(t,[0,.05,1.6,2.0,2.15,3.45,3.75,4.35,4.5,D],[.5,1.1,1.5,1.3,.5,.5,1.5,1.6,.5,.6])
def pico(f,p,db_,ini=0,lp=9000):
    y=le(f);y=Pedalboard([HighpassFilter(45),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float);e=uniform_filter1d((y**2).mean(0),1200);k=e.argmax()
    y=y/abs(y).max()*db(db_);f_=int(.02*SR);return em(y,int(p*SR)-k)
fo=pico('fs/244926.mp3',1.92,-5);fo*=np.interp(t,[0,.9,1.9,2.5,3.1],[0,.2,1,.6,0])
fl=pico('fs/186374.mp3',3.90,-9);fl*=np.interp(t,[0,3.5,3.8,4.4,4.6],[0,0,1,.7,0])
mu*=db(-15-rms(mu[:,int(2*SR):int(4.4*SR)]))
x=mu+ch+fo+fl;x[:,-int(.1*SR):]*=np.linspace(1,0,int(.1*SR));x[:,:200]*=np.linspace(0,1,200)
m=pl.Meter(SR);g=0;T=db(-1.8);L=int(.004*SR)
for _ in range(8):
    y=x*db(g);k=uniform_filter1d(minimum_filter1d(np.minimum(1,T/np.maximum(abs(y).max(0),1e-9)),2*L+1),L);z=y*k;g+=-14-m.integrated_loudness(z.T)
wavfile.write('som.wav',SR,(z.T*32767).astype('int16'))
print('LUFS',m.integrated_loudness(z.T),'pico',20*np.log10(abs(z).max()),'ganho',g,'limitador min',20*np.log10(k.min()))
print('dB/0,25s',[int(rms(z[:,int(i*SR/4):int((i+1)*SR/4)])) for i in range(22)])
print('golpes',np.round(librosa.onset.onset_detect(y=mu.mean(0),sr=SR,units='time',delta=.15),3))
