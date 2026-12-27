import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,sys
from pedalboard import *
SR=48000;F=lambda f:int(round(f*2000));NF=int(sys.argv[3]) if len(sys.argv)>3 else 144;N=F(NF);T1=84;T0=60
def ab(p,a=0,b=None):
    y,_=librosa.load(p,sr=SR,mono=False);y=y if y.ndim>1 else np.vstack([y,y]);return y[:,int(a*SR):int(b*SR) if b else None].astype('f4')
S={'alarme':ab('s/alarme_743963.mp3',.75,6),'hey':ab('s/hey2_57204.mp3',.085,.62),'panela':ab('s/panela2_148992.mp3',.535,2.2),'fur':ab('s/fur2_26344.mp3',.04,2.6),'mart':ab('s/martelo_386226.mp3',0,.4),'vento':ab('s/vento_743004.mp3',0,1.4)}
for k in S:S[k]=S[k]/abs(S[k]).max()
def env(y,at,dur,fo):
    y=y[:,:int(dur*SR)].copy();n=y.shape[1];a=int(at*SR);
    if a:y[:,:a]*=np.linspace(0,1,a)
    k=min(n,int(fo*SR));y[:,-k:]*=np.linspace(1,0,k)**1.6;return y
def pan(y,p):return y*np.array([[np.cos((p+1)*np.pi/4)],[np.sin((p+1)*np.pi/4)]],'f4')*1.3
def poe(D,y,q,g,p=0,desl=0):
    i=max(0,F(q)-int(desl*SR));n=min(y.shape[1],D.shape[1]-i)
    if n>0:D[:,i:i+n]+=pan(y,p)[:,:n]*g
R=np.zeros((2,N),'f4')                                   # mundo barulhento
mega=Pedalboard([HighpassFilter(500),LowpassFilter(3600),PeakFilter(1700,5,1.),Reverb(room_size=.35,wet_level=.18,dry_level=.9)])
poe(R,env(S['alarme'],.002,2.9,.3),0,.70,-.35)
poe(R,mega(env(S['hey'],.002,.53,.15),SR),12,.40,.4);poe(R,mega(env(S['hey'],.002,.53,.15),SR),43,.30,.4)
poe(R,env(S['panela'],0,1.1,.7),26,.40,-.3);poe(R,env(S['panela'],0,.8,.6),45,.28,-.3)
poe(R,env(S['fur'],.01,.95,.12),34,.42,.45)
poe(R,env(S['mart'],0,.3,.1),49,.95,0)
poe(R,env(S['vento'],.01,.85,.2),47,.75,0,.0)
# o fone entra: o mundo abafa
ab_=Pedalboard([LowpassFilter(420),LowpassFilter(420),Reverb(room_size=.6,wet_level=.4,dry_level=.8)])(np.pad(R,((0,0),(0,0))),SR)
f=np.arange(N)/2000;k=np.clip((f-(T0-4.5))/3.5,0,1);k=k*k*(3-2*k);queda=np.interp(f,[0,T0,T0+3,T1-6,T1],[1,1,.8,.35,0])
# depois de 60 continua o alarme ao longe, abafado
poe(R0:=np.zeros((2,N),'f4'),env(S['alarme'][:,int(2.6*SR):],.05,1.3,.5),T0-4,1.0,-.2)
R0=Pedalboard([LowpassFilter(420),LowpassFilter(420),Reverb(room_size=.6,wet_level=.4,dry_level=.8)])(R0,SR)
x=R*(1-k)*(f<T1)+(ab_*1.5*k+R0*k)*queda
fe=ab('s/fecha_2.mp3',.24,.62);poe(x,env(fe/abs(fe).max(),.002,.38,.2),T0,1.9,0,.018)
ar=Pedalboard([HighpassFilter(250),LowpassFilter(1500),Reverb(room_size=.8,wet_level=.7,dry_level=.4)])(env(S['alarme'][:,int(2.6*SR):],.12,1.05,.25),SR);poe(x,ar,T0+1,.22,0)
rv=env(S['panela'],0,1.0,.2)[:,::-1].copy();rv=Pedalboard([HighpassFilter(300),LowpassFilter(5000),Reverb(room_size=.7,wet_level=.4,dry_level=.6)])(rv,SR);rv[:,-1200:]*=np.linspace(1,0,1200);poe(x,rv,T1-rv.shape[1]/2000,.22,0)
# musica: comeca no tempo 84, e os barulhos viram a bateria dela
mu=ab(sys.argv[1]);on=float(sys.argv[2]);mu=mu[:,int(on*SR):];g=.95;m=np.zeros((2,N),'f4');n=min(N-F(T1),mu.shape[1]);m[:,F(T1):F(T1)+n]=mu[:,:n]/abs(mu).max()*g;m[:,F(T1):F(T1)+96]*=np.linspace(0,1,96)
B=np.zeros((2,N),'f4');sala=Pedalboard([HighpassFilter(160),Reverb(room_size=.25,wet_level=.14,dry_level=.95)])
for b in(0,24,30,48):poe(B,env(S['mart'],0,.22,.1),T1+b,.26,.05)
for b in(12,36):poe(B,env(S['panela'],0,.42,.36),T1+b,.17,-.3)
for i,b in enumerate((6,18,30,42,54)):poe(B,env(S['alarme'][:,int((.4+.31*i)*SR):],.001,.11,.09),T1+b,.15,-.35)
for b in(24,48):poe(B,mega(env(S['hey'],.002,.4,.15),SR),T1+b,.13,.4,.012)
for b in(33,36,39,57):poe(B,env(S['fur'][:,int(.35*SR):],.003,.075,.03),T1+b,.10,.45)
x=x+m+sala(B,SR);x=Pedalboard([HighpassFilter(36),LowShelfFilter(75,-2.5,.7)])(x.astype('f4'),SR)
fo=int(.10*SR);x[:,-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))
M=pl.Meter(SR)
# ruido e musica no mesmo nivel percebido
a,b=x[:,:F(T0)],x[:,F(T1):];la,lb=M.integrated_loudness(a.T),M.integrated_loudness(b.T);c=np.interp(f,[0,T0-2,T1-1,T1],[10**((-16.5-la)/20)]*2+[10**((-16.5-la)/20),10**((-15-lb)/20)]);x=x*c
from scipy.ndimage import maximum_filter1d as mf,uniform_filter1d as uf
p=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*2)).max(0)[::2][:N];lim=10**(-2.5/20);q=np.minimum(1,lim/np.maximum(mf(p,480),1e-6));x=x*uf(q,480);print('onde',(np.argsort(q[::2000])[:6]).tolist());print('limitador max dB %.1f'%(-20*np.log10(q.min())),'LUFS %.1f'%M.integrated_loudness(x.T),'niveis',round(la,1),round(lb,1),'pico %.1f'%(20*np.log10(abs(x).max())))
sf.write('mix.wav',x.T,SR,subtype='PCM_24')
e=np.sqrt((x.mean(0)[:N//500*500].reshape(-1,500)**2).mean(1))
print([(b,round(20*np.log10(e[b*4:b*4+8].max()/(e[max(0,b*4-5):b*4-1].mean()+1e-6)),1)) for b in(0,13,26,34,49,84,96,108,120,132)])

y=x[:,F(T1):];mm=m[:,F(T1):]
def bd(z):
    S=abs(np.fft.rfft(z.mean(0)*np.hanning(z.shape[1])))**2;fq=np.fft.rfftfreq(z.shape[1],1/SR);v=np.array([10*np.log10(S[(fq>=a)&(fq<b)].sum()+1e-9) for a,b in((40,75),(75,150),(150,400),(400,1000),(1000,2500),(2500,6000),(6000,14000))]);return v-v[1:4].mean()
print('faixas mix-musica',(bd(y)-bd(mm)).round(1))
print('nivel por 0,25 s',[round(20*np.log10(np.sqrt((x[:,i:i+12000]**2).mean())+1e-6)) for i in range(0,N,12000)])

from scipy.signal import butter,sosfilt
h=sosfilt(butter(4,300,'high',fs=SR,output='sos'),x.mean(0));print('celular(>300Hz) por quadro 44-86',[round(20*np.log10(np.sqrt((h[F(k):F(k+1)]**2).mean())+1e-6)) for k in range(44,87)]);print('mega',[round(20*np.log10(np.sqrt((h[F(k):F(k+1)]**2).mean())+1e-6)) for k in range(10,18)])
