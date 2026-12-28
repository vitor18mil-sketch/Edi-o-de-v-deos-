import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,sys
from pedalboard import Pedalboard,Reverb,HighpassFilter,HighShelfFilter,PeakFilter,LowShelfFilter,Limiter
sr=48000;T=7.8;n=int(T*sr)
L=lambda f:librosa.load(f'so/{f}.mp3',sr=sr,mono=False)[0]
db=lambda x:10**(x/20)
def st(y):return np.vstack([y,y]) if y.ndim==1 else y
def ate(y,a,b):return st(y)[:,int(a*sr):int(b*sr)].copy()
def fade(y,i,o):
    k=np.ones(y.shape[1]);a,b=int(i*sr),int(o*sr)
    if a:k[:a]=np.sin(np.linspace(0,np.pi/2,a))**2
    if b:k[-b:]*=np.cos(np.linspace(0,np.pi/2,b))**2
    return y*k
def poe(B,y,t,g=0):
    a=int(t*sr)
    if a<0:y=y[:,-a:];a=0
    e=min(n,a+y.shape[1]);B[:,a:e]+=y[:,:e-a]*db(g)
def ini(y,t0,j=.05):   # ataque exato perto de t0
    m=abs(st(y).mean(0));a=int((t0-j)*sr);w=m[a:a+int(2*j*sr)];return (a+np.argmax(w>w.max()*.3))/sr
M=np.zeros((2,n))
m3=L('m3');m1=L('m1');B1=ini(m3,2*2.4+.04,.06);E1=ini(m1,6*2.4+.045,.06)+.055;print('ataques',B1,E1)
lu=lambda y:pl.Meter(sr).integrated_loudness(y.T)
su=ate(m3,B1-2.4,B1+2.4);es=ate(m1,E1-.004,E1+3.4)
gs=-19-lu(su[:,int(2.4*sr):]);ge=-14.5-lu(es[:,:int(2.4*sr)])
# cauda do suspense passa por baixo da entrada do esporte
poe(M,fade(su,.05,.02),0,gs);cau=Pedalboard([Reverb(room_size=.8,wet_level=1,dry_level=0)])(np.pad(su[:,-int(.8*sr):],((0,0),(0,int(1.2*sr)))).astype('f4'),sr)[:,int(.8*sr):];poe(M,fade(cau,.01,.4),4.8,gs-3)
poe(M,fade(es[:,:int(3.*sr)],0,.55),4.796,ge)
tt=np.arange(n)/sr;M*=db(6.5*np.clip(1-tt/2.2,0,1))
for q in(5.4,6.0):M*=1-.32*np.exp(-np.maximum(tt-q,0)/.09)*(tt>q-.012)
X=np.zeros((2,n))
cu=L('460241_9117851');pk=np.argmax(abs(st(cu).mean(0)))/sr;at=ini(cu,pk,.04);print('louca',pk,at);c=fade(ate(cu,at-.02,at+.45),.008,.2);c/=abs(c).max()
hp=Pedalboard([HighpassFilter(180)]);c=hp(c.astype('f4'),sr)
poe(X,c,1.2-.02,-5)
ec=Pedalboard([Reverb(room_size=.93,damping=.35,wet_level=.55,dry_level=.8,width=1)])(np.pad(c,((0,0),(0,int(1.3*sr)))),sr);poe(X,fade(ec,0,.5),3.6-.02,-9)
poe(X,c,5.4-.02,-6);poe(X,c,6.0-.02,-4.5)
g=L('494352_1402315');e=librosa.feature.rms(y=st(g).mean(0),hop_length=480)[0];d=np.convolve(e,np.r_[np.ones(20),-np.ones(20)]/20,'same');t0=d[:int(8*100)].argmax()/100;print('torcida sobe em',t0,np.round(20*np.log10(e[::50]+1e-5)))
to=fade(ate(g,max(0,t0-.65),t0+2.5),.12,.6);to=Pedalboard([HighpassFilter(160)])(to.astype('f4'),sr);to*=db(-20-lu(to));poe(X,to,5.45-min(t0,.65),0)
Y=M+X
Y=Pedalboard([HighpassFilter(32),LowShelfFilter(75,-2),PeakFilter(700,1.5,.6)])(Y.astype('f4'),sr)
g=-15.3-lu(Y);Y=Y*db(g)
# limitador simples com antecipacao
p=abs(Y).max(0);w=int(.005*sr);from scipy.ndimage import maximum_filter1d,uniform_filter1d
al=db(-3.3);k=np.minimum(1,al/np.maximum(maximum_filter1d(p,2*w+1),1e-9));k=uniform_filter1d(k,2*w+1);Y=np.clip(Y*np.minimum(k,al/np.maximum(p,al)),-al,al)
sf.write('t.wav',Y.T,sr);print('LUFS',lu(Y),'pico',20*np.log10(abs(Y).max()),'ganho min',20*np.log10(k.min()))
r=librosa.feature.rms(y=Y.mean(0),hop_length=4800,frame_length=4800)[0];print(np.round(20*np.log10(r+1e-5)).astype(int))
