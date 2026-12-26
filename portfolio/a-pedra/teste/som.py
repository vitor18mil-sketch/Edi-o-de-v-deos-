import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,sys
from pedalboard import Pedalboard,HighpassFilter,HighShelfFilter,PeakFilter,Distortion,Compressor,Limiter,Reverb,Gain
SR=48000;N=8*SR
def ab(p):
    y,_=librosa.load(p,sr=SR,mono=False);return y if y.ndim>1 else np.vstack([y,y])
m=ab('m/cordas.mp3');at=int(float(sys.argv[3])*SR);m=m[:,at:at+N].astype('f4')
# corpo dos tambores audivel no celular: harmonicos do proprio grave, em paralelo
h=Pedalboard([HighpassFilter(70),Distortion(16),HighpassFilter(260),PeakFilter(900,3,.8)])(m,SR);h*=np.sqrt((m**2).mean()/(h**2).mean())*.42
env=np.interp(np.arange(N)/SR*24,[0,122,126,138,146,192],[1.2,1.2,3.2,2.2,.5,.5]);x=m+h*env
x=Pedalboard([HighpassFilter(28),PeakFilter(2600,2.,.7),HighShelfFilter(7000,2.5)])(x.astype('f4'),SR)
rms=np.sqrt((x**2).mean())
def poe(p,q,g,ini=0):
    y=ab(p);e=abs(y).max(0);pk=e.argmax() if not ini else int(ini*SR);y=y/e.max()*g
    y=Pedalboard([HighpassFilter(180),Reverb(room_size=.7,wet_level=.22,dry_level=.9)])(np.pad(y,((0,0),(0,SR))).astype('f4'),SR);a=int(q/24*SR)-pk
    b=max(0,a);y=y[:,b-a:];n=min(y.shape[1],N-b);x[:,b:b+n]+=y[:,:n]
poe(f'b/luz_{sys.argv[1]}.mp3',96,.15);poe(f'b/neon_{sys.argv[2]}.mp3',112,.10);
f=int(.33*SR);x[:,-f:]*=np.cos(np.linspace(0,np.pi/2,f))**1.2
M=pl.Meter(SR)
for g in range(5):
    l=M.integrated_loudness(x.T);x=x*10**((-14-l)/20);p=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*2)).max(0)[::2][:N];lim=10**(-1.8/20)
    from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
    k=np.minimum(1,lim/np.maximum(mf(p,480),1e-6));x=x*uf(k,480)
pk=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*4)).max();print('LUFS %.1f pico real %.1f dB'%(M.integrated_loudness(x.T),20*np.log10(pk)))
S=abs(librosa.stft(x.mean(0),n_fft=2048,hop_length=1000))**2;fr=librosa.fft_frequencies(sr=SR,n_fft=2048);a=10*np.log10(S[fr>300].sum(0)+1e-9);t=10*np.log10(S.sum(0)+1e-9)
print('acima de 300 Hz por meio segundo (dB, ref. maximo):',[int(a[k:k+24].max()-a.max()) for k in range(0,384,24)])
e=np.sqrt((x.mean(0).reshape(-1,SR//96)**2).mean(1))
for b in(0,16,32,48,64,80,96,112,128,144,160,176):
    j=b*4;w=e[max(0,j-6):j+14];d=np.diff(np.r_[w[0],w]);print(b,'subida mais forte em %+.2f quadro'%((d.argmax()+max(0,j-6)-j)/4),end=' | ')
sf.write('mix.wav',x.T,SR,subtype='PCM_24')
