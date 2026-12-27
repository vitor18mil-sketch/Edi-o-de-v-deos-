# mistura: tres climas no mesmo tom (la menor, 120 bpm); a queda troca o clima na batida, nunca ha silencio
import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,sys
from pedalboard import *
from scipy.ndimage import uniform_filter1d as uf
SR=48000;Fq=2000;N=216*Fq;M=pl.Meter(SR)
def le(p,a=0,d=None):
    y,_=librosa.load(p,sr=SR,mono=False,offset=a,duration=d);return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
def fx(x,*p):return Pedalboard(list(p))(x.astype('f4'),SR)
def lufs(x,a):
    t=x if x.shape[1]>SR*.5 else np.tile(x,(1,3));return x*10**((a-M.integrated_loudness(t.T))/20)
from scipy.ndimage import minimum_filter1d as mf
def lim(x,t=10**(-2.6/20)):                        # limitador limpo: olha 4 ms a frente e volta suave, sem distorcer
    g=np.minimum(1,t/(abs(x).max(0)+1e-9));g=mf(g,int(.008*SR));g=uf(uf(g,int(.006*SR)),int(.004*SR));print('limitador: maximo %.1f dB, %.1f%% do tempo acima de 1 dB'%(-20*np.log10(g.min()),100*(g<.891).mean()));return x*g
def cola(o,x,i,g=1.):
    i=int(i);
    if i<0:x=x[:,-i:];i=0
    n=min(x.shape[1],o.shape[1]-i);o[:,i:i+n]+=x[:,:n]*g
def ramp(x,a,b):
    x=x.copy();a=int(a);b=int(b)
    if a:x[:,:a]*=np.linspace(0,1,a)**.5
    if b:x[:,-b:]*=np.linspace(1,0,b)
    return x
A,V_,Z=sys.argv[1:4]
at=dict(a0=.555,a1=.045,b0=.05,b1=.05)[A]
mu=np.zeros((2,N))
fl=lufs(le(f'm/{A}.mp3',at,2.6),-20.5);fl=ramp(fl,120,.45*SR);fl=np.concatenate([fl,np.zeros((2,SR))],1);fl=fx(fl,HighpassFilter(160),Reverb(room_size=.7,damping=.4,wet_level=.28,dry_level=.85,width=1.));cola(mu,fl[:,:int(2.9*SR)],0)
# sobe um folego antes da queda: a propria caixinha ao contrario
rv=fx(np.concatenate([fl[:,:SR],np.zeros((2,SR//2))],1),Reverb(room_size=.9,wet_level=1,dry_level=0))[:,:int(.75*SR)][:,::-1];rv=lufs(rv,-18)*np.linspace(0,1,rv.shape[1])**2;cola(mu,rv,48*Fq-rv.shape[1])
def ale(p,a):return le(f'm/{p}.mp3',a,3.98)
ve=lufs(ale('ve0',.045),-12.5)+lufs(fx(ale('ve1',.045),HighpassFilter(1800)),-23);ve=ve[:,:int(3.98*SR)];n=int(3.5*SR)   # corpo de uma, brilho da outra
seco=ve[:,:n].copy();seco=fx(seco,HighpassFilter(38),LowShelfFilter(75,-3,.7),PeakFilter(330,2.,.7),PeakFilter(1900,3.5,.7),HighShelfFilter(5000,2,.7));cola(mu,ramp(seco,60,500),48*Fq)
sob=ve[:,n-int(.02*SR):];sob=np.concatenate([sob,np.zeros((2,int(1.6*SR)))],1);sob=fx(sob,LowpassFilter(420),LowpassFilter(900),Reverb(room_size=.9,damping=.7,wet_level=.7,dry_level=.5));cola(mu,ramp(sob,300,.8*SR),132*Fq-.02*SR,.8)   # a bateria afunda junto com a bola
az=lufs(le(f'm/{Z}.mp3',.045,4.2),-22);e_=np.sqrt(uf((az**2).mean(0),SR//2)+1e-9);az=az*np.clip(np.median(e_[:SR*2])/e_,.8,2.2)     # segura o piano por igual ate o fim
az=fx(az,HighpassFilter(90),LowpassFilter(5200),PeakFilter(700,1.5,.7),Reverb(room_size=.88,damping=.35,wet_level=.38,dry_level=.8,width=1.));cola(mu,ramp(az,120,.3*SR),132*Fq)
gr=lufs(le('m/az1.mp3',.03,3.9),-25);cola(mu,ramp(fx(gr,HighpassFilter(45)),.2*SR,.4*SR),132*Fq)
# ---------- efeitos: gravacoes reais (Freesound, CC0), pico no quadro exato
ef=np.zeros((2,N))
def som(p,a,b,pico,q,g,*f,fim=.08,ini=60):
    x=le(p,a,b-a);x=x/abs(x).max();k=int(np.argmax(uf(abs(x).sum(0),96)))
    x=ramp(x,ini,fim*SR)
    if f:x=fx(x,*f)
    i=int(q*Fq)-(k if pico else 0);cola(ef,x,i,g);print(p,'pico no quadro %.2f'%((i+k)/Fq))
som('s/quica_630483.mp3',0,.34,1,48.3,.62,HighpassFilter(70),PeakFilter(260,4,.9))
som('s/vento_877978.mp3',0,.75,1,63.5,.20,HighpassFilter(250),fim=.25)
som('s/freia_185346.mp3',.03,.62,0,98.6,.26,HighpassFilter(220),PeakFilter(1500,2,.8),fim=.16)
som('s/agua_243519.mp3',.95,2.6,1,132.4,.42,HighpassFilter(60),fim=.7)
b=le('s/bolha_539820.mp3',.1,4.2);b=fx(b,LowpassFilter(2600),HighpassFilter(180),Reverb(room_size=.6,wet_level=.3,dry_level=.7));b=lufs(b,-29);b=ramp(b,.25*SR,2.2*SR);cola(ef,b,135*Fq)
mx=mu+ef;mx=mx*10**((-15.5-M.integrated_loudness(mx.T))/20)
pre=mx.copy();mx=lim(mx);mx=mx*10**((min(-15.5-M.integrated_loudness(mx.T),-2.3-20*np.log10(abs(mx).max())))/20)
mx[:,-int(.35*SR):]*=np.linspace(1,0,int(.35*SR));sf.write('final.wav',mx.T,SR,subtype='PCM_24')
red=20*np.log10((uf(abs(pre).max(0),480)+1e-9)/(uf(abs(mx).max(0),480)+1e-9));print('LUFS %.1f pico %.1f | reducao max %.1f dB'%(M.integrated_loudness(mx.T),20*np.log10(abs(mx).max()),np.percentile(red-np.median(red),99.8)))
from scipy.signal import butter,sosfilt
h=sosfilt(butter(4,300,'high',fs=SR,output='sos'),mx,axis=1)
for a,b_,n_ in((0,48,'flutua'),(48,132,'vermelho'),(132,180,'azul ini'),(180,208,'azul')):
    q=lambda z:20*np.log10(np.sqrt((z[:,a*Fq:b_*Fq]**2).mean()));print(n_,'rms %.1f  acima de 300 Hz %.1f'%(q(mx),q(h)))
r=np.sqrt((mx.reshape(2,-1,Fq)**2).mean((0,2)));print('quadros abaixo de -38 dB:',[i for i in range(1,206) if 20*np.log10(r[i])<-38])
