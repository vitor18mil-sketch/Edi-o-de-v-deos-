import numpy as np,librosa,soundfile as sf,pyloudnorm as P
from pedalboard import Pedalboard as B,Reverb,HighpassFilter as H,LowShelfFilter as L,PeakFilter as K,Limiter
s=44100;D=29.2;N=int(D*s)
def le(f,**k):
    y,_=librosa.load(f,sr=s,mono=False,**k);return (np.stack([y,y]) if y.ndim==1 else y).astype('f4')
m=le('rf/m.wav',offset=3.735);n=int(.03*s);m[:,:n]*=np.linspace(0,1,n);q=int(.20*s);T=m.shape[1]
cauda=np.zeros((2,N),'f4');cauda[:,T-int(.55*s):T]=m[:,-int(.55*s):]*np.hanning(int(.55*s)*2)[:int(.55*s)]
cauda=B([Reverb(room_size=.88,damping=.45,wet_level=.55,dry_level=0,width=1)])(cauda,s);f=np.ones(N);a=int(26.6*s);f[a:]=np.linspace(1,0,N-a)**1.5;cauda*=f
M=np.zeros((2,N),'f4');m[:,-q:]*=np.linspace(1,0,q)**.8;M[:,:T]=m;M=B([H(30),L(75,-1.5),K(420,1.2,.7)])(M,s)+cauda
X=np.zeros((2,N),'f4')
def poe(f,t,pk,pico=None,g0=0,pan=0,corta=None):
    y=le(f);e=np.abs(y).max(0);p=e.argmax() if pico is None else int(pico*s)
    if corta:y=y[:,:int(corta*s)];y[:,-400:]*=np.linspace(1,0,400)
    y=y/np.abs(y).max()*10**(pk/20);i=int(t*s)-p;j=max(0,-i);y=y[:,j:];i=max(0,i);k=min(y.shape[1],N-i);X[0,i:i+k]+=y[0,:k]*(1-max(0,pan));X[1,i:i+k]+=y[1,:k]*(1+min(0,pan))
A=[(.72,1.80),(2.42,3.06),(3.34,3.86),(4.02,4.44)]
for k,(a,b) in enumerate(A):
    poe('fs/mouseclick_534103.mp3',a,-13,.031,pan=-.2,corta=.12);poe('b/arrasta_3.mp3',a+(b-a)*.5,-21,pan=.1 if k%2 else -.1);poe('b/encaixa_3.mp3',b,-12,pan=.2)
for i in range(8):poe('b/puxa_%d.mp3'%(3 if i%2 else 1),4.62+i*.17+.2,-25,pan=(-.3,.3)[i%2]);poe('b/encaixa_3.mp3' if i%2 else 'fs/uisnap_668358.mp3',4.95+i*.17,-19 if i%2 else -22,pan=(.35,-.35)[i%2])
for t in(6.3,6.58,6.86):poe('b/encaixa_1.mp3',t,-19)
poe('fs/mouseclick_534103.mp3',7.12,-13,.031,corta=.12)
X=B([H(120),Reverb(room_size=.35,damping=.6,wet_level=.10,dry_level=.95)])(X,s)
X*=3.7;me=P.Meter(s);g=10**((-15-me.integrated_loudness(M.T))/20);o=M*g+X
for _ in range(3):o=o*10**((-15-me.integrated_loudness(o.T))/20);o=B([Limiter(-3.4,90)])(o,s) if np.abs(o).max()>10**(-3.4/20) else o
pk=np.abs(librosa.resample(o,orig_sr=s,target_sr=4*s)).max();print('LUFS',round(me.integrated_loudness(o.T),2),'pico',round(20*np.log10(pk),2))
for a,b in((0,2),(2,4.6),(4.7,8.6),(8.8,12.4),(12.5,16.4),(16.7,20.6),(20.6,22.4),(22.6,24.4),(24.5,25.5),(25.7,28)):
    r=lambda z:20*np.log10(np.sqrt((z[:,int(a*s):int(b*s)]**2).mean())+1e-6);print(a,b,'total',round(float(r(o)),1),'efeitos',round(float(r(X)),1))
sf.write('som.wav',o.T,s,subtype='PCM_24')
# corrente so de efeitos + versao sem a musica, para postar com a faixa oficial do aplicativo
x=X.copy();x*=10**(-3/20)/max(1e-6,np.abs(x).max())*.35;sf.write('som-efeitos.wav',x.T,s)
