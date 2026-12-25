# som do teste: relogio real no comeco, musica na rajada, silencio e impacto no fim. pico no quadro exato
import numpy as np,librosa,pyloudnorm as pl
from pedalboard import *
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;N=int(168/30*SR);T=lambda f:f/30;fx=np.zeros((2,N+SR*3));mu=np.zeros_like(fx)
def le(p):
    y,_=librosa.load(p,sr=SR,mono=False);return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
def pic(y):return int(librosa.feature.rms(y=y.mean(0),frame_length=256,hop_length=64)[0].argmax()*64)
def poe(n,t,db,pres=0,dur=None,al='pico',ini=0,sai=.08,ent=.003,hp=40,lp=16000,dst=fx,pan=0,semi=0):
    y=le(f's/{n}.mp3')
    if semi:r=2**(semi/12);L=int(y.shape[1]/r);y=np.stack([np.interp(np.arange(L)*r,np.arange(y.shape[1]),c) for c in y])
    y=Pedalboard([HighpassFilter(hp),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float);a=t-(pic(y)/SR if al=='pico' else 0)
    if ini:y=y[:,int(ini*SR):];a=t
    if dur:y=y[:,:int(dur*SR)]
    c=int(ent*SR);y[:,:c]*=np.linspace(0,1,c);c=min(y.shape[1]//2,int(sai*SR));y[:,-c:]*=np.linspace(1,0,c)**1.4
    if pres:
        y=Pedalboard([LowShelfFilter(120,-5)])(y.astype('f4'),SR)+Pedalboard([HighpassFilter(280),Compressor(-34,3,2,90),Gain(pres)])(y.astype('f4'),SR)
    y=y/abs(y).max()*10**(db/20);i=int(a*SR)
    if i<0:y=y[:,-i:];i=0
    j=min(dst.shape[1]-i,y.shape[1]);dst[:,i:i+j]+=y[:,:j]*np.array([[1-max(0,pan)],[1+min(0,pan)]])
# relogio: um tique por batida ate o mergulho; volta no fim
for f,p in((0,-.2),(12,.2),(24,-.2),(36,.2)):poe('tique_2',T(f)+.01*(f==0),-9 if f<36 else -13,pan=p,semi=0 if f%24==0 else -2)
poe('abre_3',T(22),-13,dur=.8,sai=.4)
poe('sobe_3',T(47.6),-9,sai=.01)
import sys
M,fase,bpm=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);b=60/bpm;c0=int(sys.argv[4])
poe(M,T(48),-5.5,dur=T(72.4),ini=fase+c0*b-.004,sai=.02,dst=mu,ent=.002)
poe('final_0',T(48),-6,pres=4,dur=.75,sai=.5);poe('fogos_0',T(48),-9,dur=.4,sai=.2,lp=7000);poe('bate_3',T(48),-6,pres=12,dur=.9,sai=.5)
poe('turbina_0',T(85.5),-12,dur=.5,sai=.2);poe('fogos_1',T(93),-11,dur=.5,sai=.2);poe('gota_2',T(114),-12,sai=.1)
poe('bate_3',T(120),-1.5,pres=16,sai=.8,semi=-3);poe('final2_1',T(120),-4,sai=.9,pres=6);poe('final_0',T(120),-4,sai=.6);poe('bate_0',T(121),-9,pres=12,sai=.6)
poe('gota_0',T(132),-17);poe('tique_2',T(144),-12,pan=-.2);poe('tique_2',T(156),-13,pan=.2,semi=-2)
mu=Pedalboard([LowShelfFilter(140,-7),PeakFilter(2400,4,.7),HighShelfFilter(6000,4)])(mu.astype('f4'),SR).astype(float)*1.55
rv=Pedalboard([Reverb(room_size=.55,damping=.5,wet_level=.16,dry_level=.92)])(fx.astype('f4'),SR).astype(float)
x=(mu+rv)[:,:N];c=int(.42*SR);x[:,-c:]*=np.linspace(1,0,c)**1.5
x=Pedalboard([HighpassFilter(28),Compressor(-13,1.7,10,120)])(x.astype('f4'),SR).astype(float);me=pl.Meter(SR,block_size=.4);g=0.;teto=10**(-2.2/20)
for _ in range(10):
    y=x*10**(g/20);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(y).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(y*k,-teto,teto);g+=-14-me.integrated_loudness(z.T)
o=sys.argv[5];wavfile.write(o,SR,(z.T*32767).astype(np.int16));rm=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-7);HP=butter(4,300,'high',output='sos',fs=SR)
print(o,'LUFS %.1f pico %.1f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())),'nivel/batida',[int(rm(z[:,int(i*.4*SR):int((i+1)*.4*SR)])) for i in range(14)],'>300Hz',[int(rm(sosfilt(HP,z)[:,int(i*.4*SR):int((i+1)*.4*SR)])) for i in range(14)])
