# 2B: mixagem com efeitos realistas; cada um entra com o PICO no quadro do impacto
import numpy as np,librosa,pyloudnorm as pl,sys
from pedalboard import *
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;N=int(round(512/30*SR));F=lambda f:f/30.
def le(p):
    y,_=librosa.load(p,sr=SR,mono=False);return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
# música (funk tocado, 112 -> 112,5 BPM): entra na batida 7, compasso forte cai nos quadros 144 e 336 e o fim é o fim dela
m=le('../sfx/m/m2.mp3');u0=60/112;k=112.5/112;t0=.040+7*u0-.004
idx=(np.arange(N)/SR*k+t0)*SR;mus=np.stack([np.interp(idx,np.arange(m.shape[1]),c,left=0,right=0) for c in m])
mus=Pedalboard([HighpassFilter(38),LowShelfFilter(110,-2.5),PeakFilter(1800,2.,.8),HighShelfFilter(5000,2.5)])(mus.astype('f4'),SR).astype(float)
fx=np.zeros((2,N+SR*3))
def P(n,f,db,semi=0,pan=0,fim=None,hp=60,lp=16000,alinha='pico',dur=None,sobe=0,ini=0):
    """n: arquivo; f: quadro em que o pico (ou o fim) cai; db: nível de pico"""
    y=le(f'../sfx/b/{n}.mp3')
    if ini:y=y[:,int(ini*SR):]
    if semi:r=2**(semi/12);L=int(y.shape[1]/r);y=np.stack([np.interp(np.arange(L)*r,np.arange(y.shape[1]),c) for c in y])
    if dur:y=y[:,:int(dur*SR)]
    y=Pedalboard([HighpassFilter(hp),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float)
    e=librosa.feature.rms(y=y.mean(0),frame_length=256,hop_length=64)[0];L=y.shape[1]
    if alinha=='pico':a=F(f)-e.argmax()*64/SR
    elif alinha=='fim':z=np.where(e>e.max()*.12)[0][-1]*64/SR;a=F(f)-z
    else:a=F(f)-np.where(e>e.max()*.1)[0][0]*64/SR
    y=y/abs(y).max()*10**(db/20);c=int(.004*SR);y[:,:c]*=np.linspace(0,1,c);c=min(L//3,int(.08*SR));y[:,-c:]*=np.linspace(1,0,c)
    if sobe:c=int(sobe*SR);y[:,:c]*=np.linspace(0,1,c)**1.5
    y=y*np.array([[min(1,1-pan)],[min(1,1+pan)]]);i=int(a*SR)
    if i<0:y=y[:,-i:];i=0
    j=min(fx.shape[1]-i,y.shape[1]);fx[:,i:i+j]+=y[:,:j]
# A: roda, chiado, tranco
P('giro_1',0,-19,alinha='ini',lp=5000,dur=2.2);P('chiado_3',66,-19,alinha='fim',hp=300,lp=8500,sobe=.35);P('tranco_0',66,-5)
P('ar_2',75,-15)
# B: parafusadeira num toque só, porcas no chão, roda saindo
P('parafusa_2',82,-13,alinha='ini',lp=9000,dur=.72);P('porcas_2',106,-19,pan=.25);P('tiraroda_1',111,-7);P('ar_3',119,-12,pan=-.35)
# C: desmonte, etiquetas, foco
P('desmonta_1',150,-3);P('tranco_0',150,-5,-4)
for i,(f,pn) in enumerate(((156,-.2),(160,-.2),(164,-.2),(168,-.2))):P('clique_1',f,-20,(0,1,-1,2)[i],pn,dur=.25)
P('ar_3',198,-11,-1);P('ar_2',240,-13)
# D: pastilha velha cai, nova chega
P('cai_2',247,-6);P('ar2_0',263,-19);P('nova_0',268,-8);P('ar2_0',332,-14,-2)
# E: remontagem
P('nova_2',352,-9,-2);P('pinca_2',360,-6);P('roda_1',373,-4);P('tranco_0',373,-8,-3);P('parafusa_0',382,-13,alinha='ini',lp=9000,dur=.55);P('torque_0',401,-14)
P('ar_2',411,-14)
# F: roda chega, chamada
P('pneu_3',424,-13);P('toque_2',429,-17,lp=8000)
fx=fx[:,:N];fx=Pedalboard([Reverb(room_size=.18,damping=.6,wet_level=.06,dry_level=.97)])(fx.astype('f4'),SR).astype(float)
# música sai da frente dos impactos
e=uniform_filter1d(abs(fx).max(0),int(.03*SR));at=np.zeros(N);g=0.;s=np.clip(e[::48]/.30,0,1);o=[]
for v in s:g=v if v>g else g+(v-g)*(1/260);o.append(g)
du=np.interp(np.arange(N),np.arange(len(o))*48,o);mus=mus*(1-.42*du)
me=pl.Meter(SR);mus*=10**((-17.5-me.integrated_loudness(mus.T))/20)
in_=int(.02*SR);mus[:,:in_]*=np.linspace(0,1,in_);fo=int(.12*SR);mus[:,-fo:]*=np.linspace(1,0,fo)**1.3;fx[:,-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))
mix=mus+fx*.95
def lim(x,teto):
    L=int(.004*SR);a=np.abs(x).max(0);g=np.minimum(1,teto/np.maximum(a,1e-9));g=minimum_filter1d(g,2*L+1);g=uniform_filter1d(g,L);return np.clip(x*g,-teto,teto)
b=Pedalboard([HighpassFilter(28),Compressor(-14,1.8,12,140)])(mix.astype('f4'),SR).astype(float);g=0.
for _ in range(9):z=lim(b*10**(g/20),10**(-4.3/20));g+=-14-me.integrated_loudness(z.T)
wavfile.write('final.wav',SR,(z.T*32767).astype(np.int16));wavfile.write('so_fx.wav',SR,(np.clip(fx.T,-1,1)*32767).astype(np.int16))
print('LUFS %.2f pico %.2f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())))
u=int(16/30*SR/2);print([int(round(20*np.log10(np.sqrt((z[:,i*u:(i+1)*u]**2).mean())+1e-6))) for i in range(N//u)])
# confere: distância entre o pico real do efeito e o quadro pedido
for f in(66,150,247,268,352,360,373):
    i=int(F(f)*SR);w=abs(fx[:,i-4800:i+4800]).max(0);print(f,'erro %.0f ms'%((uniform_filter1d(w,128).argmax()-4800)/48),end=' | ')
print()

from scipy.signal import butter,sosfilt
cel=sosfilt(butter(4,300,'high',output='sos',fs=SR),z.mean(0));cm=sosfilt(butter(4,300,'high',output='sos',fs=SR),mus.mean(0));cf=sosfilt(butter(4,300,'high',output='sos',fs=SR),fx.mean(0));d=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
print('no celular, efeito acima da música (dB):',{f:round(d(cf[int(F(f)*SR):int(F(f)*SR)+4800])-d(cm[int(F(f)*SR):int(F(f)*SR)+4800])) for f in(10,50,66,84,106,111,150,161,212,247,268,352,360,373,384,401,424,435)})
