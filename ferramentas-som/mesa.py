# mesa de som dos vídeos: efeitos nivelados contra a música na faixa do celular, pico no tempo exato, música abre espaço
import numpy as np,librosa,pyloudnorm as pl
from pedalboard import *
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;me=pl.Meter(SR);HP3=butter(4,300,'high',output='sos',fs=SR);rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-7);cel=lambda x:rm(sosfilt(HP3,x.mean(0)))
def le(p):
    y,_=librosa.load(p,sr=SR,mono=False);return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
class Mesa:
    def __init__(s,dur,mus,lufs=-17.5):
        s.N=int(round(dur*SR));s.mus=mus[:,:s.N]*10**((lufs-me.integrated_loudness(mus[:,:s.N].T))/20);s.fx=np.zeros((2,s.N+3*SR));s.rel=[]
    def p(s,n,t,db=None,acima=None,dur=None,al='pico',semi=0,pan=0,hp=60,lp=15000,ini=0,ent=.004,sai=.08):
        """db: pico fixo (impactos). acima: dB em relação à música na faixa do celular (texturas)"""
        y=le(f'b/{n}.mp3')[:,int(ini*SR):]
        if semi:r=2**(semi/12);L=int(y.shape[1]/r);y=np.stack([np.interp(np.arange(L)*r,np.arange(y.shape[1]),c) for c in y])
        y=Pedalboard([HighpassFilter(hp),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float);e=librosa.feature.rms(y=y.mean(0),frame_length=256,hop_length=64)[0]
        if al=='ini':i0=np.where(e>e.max()*.06)[0][0]*64;y=y[:,i0:];a=t
        elif al=='fim':a=t-np.where(e>e.max()*.12)[0][-1]*64/SR
        elif al=='x':a=t
        else:a=t-e.argmax()*64/SR
        if dur:y=y[:,:int(dur*SR)]
        L=y.shape[1];c=min(L//2,max(1,int(ent*SR)));y[:,:c]*=np.linspace(0,1,c)**1.4;c=min(L//2,int(sai*SR));y[:,-c:]*=np.linspace(1,0,c)**1.3
        i=int(a*SR)
        if i<0:y=y[:,-i:];i=0
        j=min(s.fx.shape[1]-i,y.shape[1]);y=y[:,:j]
        if acima is not None:g=10**((acima+cel(s.mus[:,i:min(s.N,i+j)])-cel(y))/20);y=y*min(g,.7/abs(y).max())
        else:y=y/abs(y).max()*10**(db/20)
        s.fx[:,i:i+j]+=y*np.array([[min(1,1-pan)],[min(1,1+pan)]]);s.rel.append((n,round(t,2),i/SR,min(s.N,i+min(j,int(.6*SR)))/SR))
    def fecha(s,out,fim=.12,duck=.42):
        fx=Pedalboard([Reverb(room_size=.18,damping=.6,wet_level=.06,dry_level=.97)])(s.fx[:,:s.N].astype('f4'),SR).astype(float);e=uniform_filter1d(abs(fx).max(0),int(.03*SR));g=0.;o=[]
        for v in np.clip(e[::48]/.30,0,1):g=v if v>g else g+(v-g)/260;o.append(g)
        mus=s.mus*(1-duck*np.interp(np.arange(s.N),np.arange(len(o))*48,o));c=int(fim*SR);mus[:,-c:]*=np.linspace(1,0,c)**1.3;fx[:,-c:]*=np.linspace(1,0,c)
        b=Pedalboard([HighpassFilter(28),Compressor(-14,1.8,12,140)])((mus+fx*.95).astype('f4'),SR).astype(float);g=0.;teto=10**(-4.3/20)
        for _ in range(9):
            x=b*10**(g/20);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(x).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(x*k,-teto,teto);g+=-14-me.integrated_loudness(z.T)
        wavfile.write(out,SR,(z.T*32767).astype(np.int16));print(out,'LUFS %.2f pico %.2f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())))
        print('  efeito x música no celular:',' '.join('%s@%.2f:%+d'%(n,t,cel(fx[:,int(a*SR):int(b_*SR)])-cel(mus[:,int(a*SR):int(b_*SR)])) for n,t,a,b_ in s.rel))
        u=SR//2;print('  volume a cada 0,5 s:',[int(round(rm(z[:,i*u:(i+1)*u]))) for i in range(s.N//u)])
EQ=lambda m,g=-3,a=3:Pedalboard([HighpassFilter(38),LowShelfFilter(110,g),PeakFilter(1800,2.5,.8),HighShelfFilter(5000,a)])(m.astype('f4'),SR).astype(float)
def respiro(mus,a,b,nivel=.55):
    """trecho sem grave, criando expectativa antes do impacto"""
    f=sosfiltfilt(butter(2,420,'high',output='sos',fs=SR),mus)*nivel/.55*.8;i,j=int(a*SR),int(b*SR);w=np.zeros(mus.shape[1]);w[i:j]=1;c=int(.03*SR);w=uniform_filter1d(w,c);return mus*(1-w)+f*w
