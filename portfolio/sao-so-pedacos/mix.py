import librosa,numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.signal import butter,sosfiltfilt
from pedalboard import Pedalboard,Reverb,Compressor,Limiter,HighpassFilter,LowShelfFilter
s=44100;B=60/112*4;I=.046
T={k:librosa.load(f'm/{k}.mp3',sr=s,mono=False)[0] for k in('v0','v1','d1')}
if __name__=='__main__':
    for k in T:
        C=librosa.feature.chroma_cqt(y=T[k].mean(0),sr=s).mean(1);n='C C# D D# E F F# G G# A A# B'.split();print(k,[(n[i],round(float(C[i]),2)) for i in C.argsort()[::-1][:6]])
N=int((B*12+.75)*s);O=np.zeros((2,N),'f4');W=np.zeros((2,N),'f4')
def hp(x,f):return sosfiltfilt(butter(3,f,'high',fs=s,output='sos'),x).astype('f4')
def poe(k,c,b,g=1,dur=1,cau=0,h=0,env=None,rev=0):
    a=int((I+(c-1)*B)*s)-int(.006*s);n=int((dur*B+cau)*s)+int(.006*s);x=T[k][:,max(0,a):a+n].copy();n=x.shape[1]
    if h:x=hp(x,h)
    e=np.ones(n);f=int(.005*s);e[:f]=np.linspace(0,1,f);q=int((.02 if not cau else cau)*s);e[-q:]*=np.linspace(1,0,q)
    if env is not None:e*=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(env)),env)
    p=max(0,int((b-1)*B*s)-int(.006*s));m=min(n,N-p);O[:,p:p+m]+=(x*e*g)[:,:m];W[:,p:p+m]+=(x*e*g*rev)[:,:m]
d=lambda x:10**(x/20)
# 1-2 violao vazio | 3-6 batida | 7-8 respiro | 9 subida | 10-12 queda
poe('v1',1,1,d(5),1,.0,rev=.95);poe('v1',2,2,d(5),1,rev=.95)
poe('v1',5,3,1,4,rev=.3)
poe('v0',3,7,d(-3),1,rev=.2);poe('v1',3,7,d(1),1,rev=.3)
poe('v0',8,8,d(-3),1,rev=.12);poe('v1',4,8,d(1),1,rev=.25)
poe('v1',11,9,d(-1),1,rev=.15)
poe('d1',1,10,d(1.5),2,rev=.05);poe('v1',1,10,d(4),2,h=170,rev=.5);poe('v0',1,10,d(2),2,h=600,rev=.2)
poe('d1',5,12,d(.5),1,.6,rev=.2);poe('v1',12,12,d(-4),.3,.3,h=120,rev=.5)
R=Pedalboard([HighpassFilter(220),Reverb(room_size=.72,wet_level=1,dry_level=0,damping=.45,width=1)])(W,s)
x=O+R*.24
x=Pedalboard([HighpassFilter(32),LowShelfFilter(75,-2.5),Compressor(-16,2,12,140)])(x.astype('f4'),s)
L=pl.Meter(s).integrated_loudness(x.T);x*=d(-14.9-L)
from scipy.ndimage import minimum_filter1d,uniform_filter1d
c=d(-2.4);g=np.minimum(1,c/np.maximum(abs(x).max(0),1e-6));g=uniform_filter1d(minimum_filter1d(g,int(.008*s)),int(.006*s));x=(x*g).astype('f4')
f=int(.5*s);x[:,-f:]*=np.linspace(1,0,f)**1.5;x[:,:40]*=np.linspace(0,1,40)
sf.write('mus.wav',x.T,s,subtype='PCM_24')
if __name__=='__main__':
    y=librosa.resample(x.mean(0),orig_sr=s,target_sr=22050);h=librosa.onset.onset_strength(y=y,sr=22050,hop_length=128);t=librosa.onset.onset_detect(onset_envelope=h,sr=22050,hop_length=128,units='frames',delta=.12)
    print('LUFS',round(pl.Meter(s).integrated_loudness(x.T),1),'pico',round(20*np.log10(abs(x).max()),1),'dur',x.shape[1]/s)
    for b in range(12):
        print(b+1,[(round((k*128/22050/B-b)*16,1),round(float(h[k]),0)) for k in t if b<=k*128/22050/B+.01<b+1])
    print('nivel por compasso',[round(20*np.log10(np.sqrt((x[:,int(b*B*s):int((b+1)*B*s)]**2).mean())),1) for b in range(12)])
