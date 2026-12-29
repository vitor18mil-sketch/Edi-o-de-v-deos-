import numpy as np,soundfile as sf,librosa,pyloudnorm as pl,sys
from pedalboard import *
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import butter,sosfilt
sr=44100;T=342/30;n=int(T*sr);db=lambda g:10**(g/20)
L=lambda f:(lambda y:np.vstack([y,y]) if y.ndim==1 else y)(librosa.load(f,sr=sr,mono=False)[0])
lu=lambda y:pl.Meter(sr).integrated_loudness(y.T)
M=int(sys.argv[1]) if len(sys.argv)>1 else 1
m=L(f'm/e{M}.mp3');m=np.pad(m,((0,0),(0,n)))
# ataque do refrao em 4,0 s
mo=m.mean(0);h=64;en=librosa.onset.onset_strength(y=mo[int(3.6*sr):int(4.5*sr)],sr=sr,hop_length=h);c=[i for i in librosa.onset.onset_detect(onset_envelope=en,sr=sr,hop_length=h,units='time')+3.6];a=min(c,key=lambda v:abs(v-4.02));print('refrao',a)
d=int((a-3.0)*sr);m=m[:,d:d+n]   # refrao em 3,0 s
import comp_t as C
t=np.arange(n)/sr;ab=np.interp(t*30+30,np.arange(373),[C.aberto(i)[1] for i in range(373)]);k=np.where(t<2.0,0.,ab);k=uniform_filter1d(k,int(.03*sr))
k=np.where((t>=2.985)&(t<3.45),np.maximum(k,np.clip((t-2.985)/.02,0,1)),k)      # a pancada do refrao entra inteira
# caixinha do elevador: a mesma musica por um alto-falante pequeno
cx=Pedalboard([HighpassFilter(420),HighpassFilter(420),LowpassFilter(3300),PeakFilter(1300,5,1.),Compressor(-22,3)])(m.astype('f4'),sr);cx=np.vstack([cx.mean(0)]*2);rv=Pedalboard([Reverb(room_size=.18,damping=.6,wet_level=.22,dry_level=.85,width=.4)])(cx.astype('f4'),sr)
rv*=db(-22.5-lu(rv[:,:3*sr]));ch=m*db(-13.6-lu(m[:,int(3*sr):int(8.5*sr)]))
y=rv*np.cos(k*np.pi/2)+ch*np.sin(k*np.pi/2)
# ultimo trecho: a luz cai, sobra a cauda
X=np.zeros((2,n))
def poe(f,t0,g,ini=0.,dur=None,fi=.0,fo=.05,hp=None,pico=True,ir=None):
    s=L(f)[:,int(ini*sr):];s=s[:,:int(dur*sr)] if dur else s;s=s/abs(s).max();q=s.shape[1];e=np.ones(q)
    if fi:e[:int(fi*sr)]*=np.linspace(0,1,int(fi*sr))
    j=min(q,int(fo*sr));e[-j:]*=np.linspace(1,0,j);s=s*e
    if hp:s=Pedalboard([HighpassFilter(hp)])(s.astype('f4'),sr)
    p=int((t0-(ir if ir else 0))*sr);u=max(0,-p);v=min(q,n-p);X[:,p+u:p+v]+=s[:,u:v]*db(g)
q=lambda x:(x-30)/30
poe('s/botao_2.mp3',27/30,-3,ir=.03)
poe('s/motor_1.mp3',1.38,-19,dur=1.6,fi=.12,fo=.2)
poe('s/ding_2.mp3',2.62,-15,dur=1.4,fo=.9)
poe('s/porta_1.mp3',q(118),-9,ir=.05,dur=.8,fo=.3)
poe('s/lava_1.mp3',q(118),-11,dur=2.0,fi=.05,fo=.35,hp=90)
for x in(176,266,330):poe('s/fecha_1.mp3',q(x),-8 if x<330 else -4,ir=.10,dur=.8,fo=.4)
for x in(178,193):poe('s/porta_1.mp3',q(x),-14,ir=.05,dur=.5,fo=.25)
for x in(208,268):poe('s/porta_1.mp3',q(x),-11,ir=.05,dur=.7,fo=.3)
poe('s/neve_1.mp3',q(208),-13,dur=2.0,fi=.08,fo=.4)
poe('s/nuvem_1.mp3',q(268),-15,dur=2.2,fi=.1,fo=.5)
poe('s/ding_2.mp3',q(338),-13,dur=1.1,fo=.7)
Y=y+X;Y=Pedalboard([HighpassFilter(34),LowShelfFilter(75,-2),PeakFilter(700,1.2,.6)])(Y.astype('f4'),sr);Y*=db(-15-lu(Y))
p=abs(Y).max(0);w=int(.005*sr);al=db(-3.0);g=np.minimum(1,al/np.maximum(maximum_filter1d(p,2*w+1),1e-9));g=uniform_filter1d(g,2*w+1);Y=np.clip(Y*np.minimum(g,al/np.maximum(p,al)),-al,al);j=int(.12*sr);Y[:,-j:]*=np.linspace(1,0,j)
sf.write(f't{M}.wav',Y.T,sr);r=librosa.feature.rms(y=Y.mean(0),hop_length=int(.4*sr),frame_length=int(.4*sr),center=False)[0];print('LUFS',round(lu(Y),1),'ganho',round(20*np.log10(g.min()),1),np.round(20*np.log10(r+1e-5)).astype(int))
