import numpy as np,librosa,soundfile as sf,pyloudnorm as pl
from pedalboard import *
from scipy.ndimage import uniform_filter1d as uf,minimum_filter1d as mf
from scipy.signal import butter,sosfiltfilt,resample_poly
SR=48000;Fq=1600;N=306*Fq;M=pl.Meter(SR)
le=lambda p,a=0,d=None:(lambda y:y if y.ndim>1 else np.stack([y,y]))(librosa.load(p,sr=SR,mono=False,offset=a,duration=d)[0])
fx=lambda x,*p:Pedalboard(list(p))(x.astype('f4'),SR)
def lim(x,t=10**(-2.6/20)):
    g=np.minimum(1,t/(abs(x).max(0)+1e-9));g=mf(g,int(.008*SR));g=uf(uf(g,int(.006*SR)),int(.004*SR));print('limitador max %.1f dB, %.1f%% do tempo acima de 1 dB'%(-20*np.log10(g.min()),100*(g<.891).mean()));return x*g
y=le('m/s1.mp3');mo=y.mean(0)
# golpe exato da abertura
f=sosfiltfilt(butter(4,[1500,9000],'band',fs=SR,output='sos'),mo);e=np.log(uf(f**2,240)+1e-7);d=e[480:]-e[:-480];a=int(9.45*SR);b=int(9.85*SR);k=a+int(d[a:b].argmax())+240;print('golpe em %.3f s'%(k/SR))
g=sosfiltfilt(butter(4,[35,140],'band',fs=SR,output='sos'),mo);eg=np.log(uf(g**2,960)+1e-6);dg=eg[1440:]-eg[:-1440];print('grave entra em %.3f'%((a+int(dg[a:b].argmax())+720)/SR))
k=int(9.640*SR);i0=k-72*Fq;x=y[:,i0:i0+N];print('trecho %.2f a %.2f de %.2f'%(i0/SR,(i0+N)/SR,y.shape[1]/SR))
if x.shape[1]<N:x=np.pad(x,((0,0),(0,N-x.shape[1])))
x=fx(x,HighpassFilter(34),LowShelfFilter(95,-4.5,.7),PeakFilter(420,1.5,.7),PeakFilter(2400,2.,.7),HighShelfFilter(6500,2.,.7))
# dentro do lago a musica continua inteira, so que abafada pela agua; abre na gota
ag=fx(x,LowShelfFilter(160,-4,.7),LowpassFilter(1900),Reverb(room_size=.85,damping=.5,wet_level=.42,dry_level=.75,width=1.))
r=lambda t,a,b:np.clip((t-a)/(b-a),0,1);t=np.arange(N)/Fq;w=r(t,124,142)*(1-r(t,212,216));w=w*w*(3-2*w)
rm=lambda q:np.sqrt((q[:,150*Fq:210*Fq]**2).mean());ag*=rm(x)/rm(ag)*10**(-1.5/20);mu=x*np.cos(w*np.pi/2)+ag*np.sin(w*np.pi/2)
mu*=10**((-15.5-M.integrated_loudness(mu.T))/20)
ef=np.zeros((2,N))
def som(p,q,g,*f,ini=.0,dur=None,fim=.1):
    z=le(p,ini,dur);z=z/abs(z).max();k=int(uf(abs(z).sum(0),240).argmax());n=int(fim*SR);z[:,-n:]*=np.linspace(1,0,n)
    if f:z=fx(np.pad(z,((0,0),(0,SR//2))),*f)
    i=int(q*Fq)-k;c=max(0,-i);z=z[:,c:];i=max(i,0);n=min(z.shape[1],N-i);ef[:,i:i+n]+=z[:,:n]*g;print(p,'pico no quadro %.1f'%q)
som('s/683102_6253486.mp3',72.4,.40,HighpassFilter(160),Reverb(room_size=.6,wet_level=.22,dry_level=.85))
som('s/351256_2247456.mp3',127.5,.34,HighpassFilter(110),PeakFilter(500,5,.7),HighShelfFilter(1500,5,.7),dur=1.5,fim=.6)
som('s/792932_71257.mp3',162.3,.20,Reverb(room_size=.7,wet_level=.3,dry_level=.8))
som('s/683102_6253486.mp3',216.4,.52,Reverb(room_size=.75,wet_level=.28,dry_level=.85))
mx=mu+ef;mx*=10**((-15.3-M.integrated_loudness(mx.T))/20);mx=lim(mx);tp=20*np.log10(abs(resample_poly(mx,4,1,axis=1)).max());mx*=10**(min(-15.3-M.integrated_loudness(mx.T),-2.-tp)/20)
n=int(.45*SR);mx[:,-n:]*=np.cos(np.linspace(0,np.pi/2,n));mx[:,:96]*=np.linspace(0,1,96);sf.write('final.wav',mx.T,SR,subtype='PCM_24')
print('LUFS %.1f pico %.1f'%(M.integrated_loudness(mx.T),20*np.log10(abs(resample_poly(mx,4,1,axis=1)).max())))
h=sosfiltfilt(butter(4,300,'high',fs=SR,output='sos'),mx,axis=1)
for a,b,nm in((0,72,'espera'),(72,144,'sol'),(144,216,'lago'),(216,300,'barcos')):
    q=lambda z:20*np.log10(np.sqrt((z[:,a*Fq:b*Fq]**2).mean()));print('%-7s nivel %.1f | acima de 300 Hz %.1f'%(nm,q(mx),q(h)))
z=np.sqrt((mx.reshape(2,-1,Fq)**2).mean((0,2)));print('quadros quase mudos:',[i for i in range(1,296) if 20*np.log10(z[i])<-38])
