from os import environ as _e
import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,sys
from pedalboard import Pedalboard,HighpassFilter,HighShelfFilter,PeakFilter,Distortion,Compressor,Limiter,Reverb,Gain
SR=48000;N=22*SR
def ab(p):
    y,_=librosa.load(p,sr=SR,mono=False);return y if y.ndim>1 else np.vstack([y,y])
from pedalboard import PitchShift
F=lambda f:int(round(f/24*SR))
m=ab('lim/cordas.wav')[:,int(.02*SR):].astype('f4');T=np.zeros((2,N+SR),'f4');T[:,:F(194)]=m[:,:F(194)]
bx=lambda k:PitchShift(-3)(ab(f'lim/cont_{k}.wav').astype('f4'),SR)
A,C=bx('A'),bx('C');r=lambda y:np.sqrt((y**2).mean())
ga=r(m[:,F(128):F(190)])/r(A[:,F(0):F(190)])*.98
DA=float(_e.get('DA','0'));A=A[:,int(DA*SR):]
fx=np.clip(np.arange(F(194)-F(191))/(F(194)-F(191)),0,1);T[:,F(191):F(194)]*=np.cos(fx*np.pi/2)
def soma(y,ini,a,b,g,fi=.004,fo=.25):
    z=y[:,F(a):F(b)].copy()*g;n=z.shape[1];k=int(fi*SR);z[:,:k]*=np.linspace(0,1,k);k=min(n,int(fo*SR));z[:,-k:]*=np.cos(np.linspace(0,np.pi/2,k));p=F(ini);n=min(n,T.shape[1]-p);T[:,p:p+n]+=z[:,:n]
soma(A,192,0,300,ga)
gc=ga*.85;soma(C,388,196,276,gc,.3,.9);soma(C,454,200,264,gc*.8,.8,1.6);soma(A,464,0,22,ga*.62,.004,.7);soma(C,490,206,262,gc*.75,1.,1.2);print('cont_C quadros',C.shape[1]/SR*24)
rv=Pedalboard([HighpassFilter(60),Reverb(room_size=.95,damping=.45,wet_level=1,dry_level=0,width=1)])(np.where(np.arange(T.shape[1])>F(384),T,0).astype('f4'),SR);T+=rv*.30
m=T[:,:N]
# corpo dos tambores audivel no celular: harmonicos do proprio grave, em paralelo
# sem distorcao: so realca, limpo, a parte dos tambores que o celular toca, e alivia o subgrave que faz o alto-falante arranhar
from pedalboard import LowShelfFilter,LowpassFilter
h=Pedalboard([HighpassFilter(150),LowpassFilter(1400)])(m.astype('f4'),SR)
env=np.interp(np.arange(N)/SR*24,[0,122,126,138,146,192,528],[.75,.75,1.1,.9,.5,.45,.45]);x=m+h*env
x=Pedalboard([HighpassFilter(38),LowShelfFilter(75,-float(_e.get("SUB","4")),.7)])(x.astype('f4'),SR)
rms=np.sqrt((x**2).mean())
def poe(p,q,g,ini=0):
    y=ab(p);e=abs(y).max(0);pk=e.argmax() if not ini else int(ini*SR);y=y/e.max()*g
    y=Pedalboard([HighpassFilter(180),Reverb(room_size=.7,wet_level=.22,dry_level=.9)])(np.pad(y,((0,0),(0,SR))).astype('f4'),SR);a=int(q/24*SR)-pk
    b=max(0,a);y=y[:,b-a:];n=min(y.shape[1],N-b);x[:,b:b+n]+=y[:,:n]
poe(f'b/luz_{sys.argv[1]}.mp3',112,.09);poe(f'b/neon_{sys.argv[2]}.mp3',80,.045);poe(f'b/neon_{sys.argv[2]}.mp3',464,.05);
for q in(192,232,256,296,320,360,384):poe(f'b/giro_{_e.get("GIRO","0")}.mp3',q-1,.10)
x=x[:,F(64)-int(.006*SR):];N=x.shape[1];x[:,:int(.005*SR)]*=np.linspace(0,1,int(.005*SR));f=int(.7*SR);x[:,-f:]*=np.cos(np.linspace(0,np.pi/2,f))**1.2
M=pl.Meter(SR);ALVO=float(_e.get('ALVO','-15'))
for g in range(5):
    l=M.integrated_loudness(x.T);x=x*10**((ALVO-l)/20);p=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*2)).max(0)[::2][:N];lim=10**(-2.5/20);print('reducao do limitador (dB): max %.1f'%(20*np.log10(max(1,p.max()/lim))),'tempo com reducao >1 dB: %.2f%%'%(100*(p>lim*1.122).mean()))
    from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
    k=np.minimum(1,lim/np.maximum(mf(p,480),1e-6));x=x*uf(k,480)
pk=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*4)).max();print('LUFS %.1f pico real %.1f dB'%(M.integrated_loudness(x.T),20*np.log10(pk)))
S=abs(librosa.stft(x.mean(0),n_fft=2048,hop_length=1000))**2;fr=librosa.fft_frequencies(sr=SR,n_fft=2048);a=10*np.log10(S[fr>300].sum(0)+1e-9);t=10*np.log10(S.sum(0)+1e-9)
print('acima de 300 Hz por meio segundo (dB, ref. maximo):',[int(a[k:k+24].max()-a.max()) for k in range(0,900,24)])
e=np.sqrt((x.mean(0)[:len(x[0])//(SR//96)*(SR//96)].reshape(-1,SR//96)**2).mean(1))
for b in(0,16,32,48,64,128,168,192,232,256,296,320,336,400):
    j=b*4;w=e[max(0,j-6):j+14];d=np.diff(np.r_[w[0],w]);print(b,'subida mais forte em %+.2f quadro'%((d.argmax()+max(0,j-6)-j)/4),end=' | ')
sf.write(_e.get('SAI','mix_v3.wav'),x.T,SR,subtype='PCM_24')
