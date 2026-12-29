import numpy as np,librosa,soundfile as sf,pyloudnorm as pn,sys
from pedalboard import Pedalboard,HighShelfFilter,PeakFilter,LowShelfFilter,Limiter,HighpassFilter,Reverb
S=48000;B=60/90;N=int(640/30*S)
m,_=librosa.load('mus/b1.mp3',sr=S,mono=False);m=m[:,int(.04*S):];m=m[:,:N];m=np.pad(m,((0,0),(0,N-m.shape[1])))
m=Pedalboard([HighpassFilter(28),LowShelfFilter(78,-6),PeakFilter(480,2.6,.6),PeakFilter(1000,1.2,.8),HighShelfFilter(5500,2.0)])(m,S)
mt=pn.Meter(S);m*=10**((-16-mt.integrated_loudness(m.T))/20)
# abertura mais presente (era baixa), sobe com curva
t=np.arange(N)/S;m*=np.interp(t,[0,4.6,5.2],[1.55,1.4,1.0])
# final: o motivo da abertura volta (1 compasso, duas vezes) e emenda com o comeco
b4=int(4*B*S);ab=m[:,:b4+int(.03*S)].copy()
for i,k in enumerate((24,28)):
    a=int(k*B*S);z=ab[:,:min(ab.shape[1],N-a)].copy();h=int(.03*S);z[:,:h]*=np.linspace(0,1,h);
    if a+z.shape[1]<N:z[:,-h:]*=np.linspace(1,0,h)
    m[:,a:a+z.shape[1]]+=z*(.75 if i==0 else 1)
# golpe da logo: o ataque da propria musica (batida 8), com cauda longa
a=int(24*B*S);h=m[:,int(8*B*S)-int(.012*S):int(9.0*B*S)].copy();n=h.shape[1];h*=np.exp(-np.arange(n)/S*2.6);h[:,-int(.05*S):]*=np.linspace(1,0,int(.05*S));h=np.pad(h,((0,0),(0,int(3.2*S))));h=Pedalboard([Reverb(room_size=.86,damping=.35,wet_level=.33,dry_level=.95,width=1)])(h,S)
g=np.ones(N);k=int(.4*S);g[a:]=np.interp(np.arange(N-a)/S,[0,1.6,4*B,4*B+.4],[1.4,1.4,1.4,1.15]);m*=g;a-=int(.012*S);e=min(N-a,h.shape[1]);m[:,a:a+e]+=h[:,:e]*1.05
fx=np.zeros_like(m)
def poe(f,b,db,pan=0,ini=0,fim=None,cauda=.0):
    y,_=librosa.load(f'fs/{f}.mp3',sr=S,mono=False);y=np.stack([y,y]) if y.ndim==1 else y[:2];y=y[:,int(ini*S):int(fim*S) if fim else None].copy();e=np.convolve(y.mean(0)**2,np.ones(480)/480,'same');pk=e.argmax();y/=np.abs(y).max()+1e-9
    k=int(.008*S);y[:,:k]*=np.linspace(0,1,k);k=min(int(.06*S),y.shape[1]//3);y[:,-k:]*=np.linspace(1,0,k);y*=10**(db/20);y*=np.array([[min(1,1-pan)],[min(1,1+pan)]])
    a=int(b*B*S)-pk;i=max(0,-a);a=max(0,a);n=min(y.shape[1]-i,N-a);fx[:,a:a+n]+=y[:,i:i+n];print(f,'pico em',round(pk/S,2))
poe('quica_269718',3,-9,-.3);poe('quica_269718',3.45,-13,-.45);poe('quica_269718',3.8,-17,-.5)
poe('mergulho_425700',7.93,-9);poe('lamina_240640',11.14,-12,.1);poe('tecido_244978',12.45,-14,.2);poe('quica_269718',31.0,-15,-.1);poe('suga_674291',23.98,-13)
fx=Pedalboard([HighpassFilter(90),Reverb(room_size=.35,wet_level=.12,dry_level=.9)])(fx,S)
x=m+fx
for _ in range(3):
    x*=10**((-15-mt.integrated_loudness(x.T))/20);x=Pedalboard([Limiter(threshold_db=-3.0,release_ms=90)])(x,S)
    p=np.abs(librosa.resample(x,orig_sr=S,target_sr=S*2)).max();x*=min(1,10**(-2.5/20)/p)
x*=10**((-15-mt.integrated_loudness(x.T))/20);print('LUFS',round(mt.integrated_loudness(x.T),2),'pico',round(20*np.log10(np.abs(librosa.resample(x,orig_sr=S,target_sr=S*2)).max()),2));print('dB por batida',[int(20*np.log10(np.sqrt((x[:,int(k*B*S):int((k+1)*B*S)]**2).mean())+1e-6)) for k in range(32)])
sf.write('som.wav',x.T,S,subtype='PCM_24')
