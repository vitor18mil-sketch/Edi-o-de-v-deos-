import numpy as np,librosa,pyloudnorm as pl,warnings;warnings.filterwarnings('ignore')
from pedalboard import *
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,minimum_filter1d
SR=48000;D=17.3;N=int(D*SR);t=np.arange(N)/SR
def le(f,a=0,d=None):
    y,_=librosa.load(f,sr=SR,mono=False,offset=a,duration=d);return np.stack([y,y]) if y.ndim==1 else y[:2]
def em(y,i):
    o=np.zeros((2,N));a=max(0,-i);i=max(0,i);k=min(N-i,y.shape[1]-a);o[:,i:i+k]=y[:,a:a+k];return o
db=lambda x:10**(x/20)
rms=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9)
ref=int((2.0-.673)*SR);mu=em(le('mus/blues.mp3'),ref)
ch=le('fs/468911.mp3',4,D+.5)[:,:N];ch=Pedalboard([HighpassFilter(180),LowpassFilter(13000),PeakFilter(3200,2.5,.8)])(ch.astype('f4'),SR).astype(float)
ch*=db(-19-rms(ch))
# envelope: sozinha na abertura, recua nos golpes, volta na pausa da musica
ch*=np.interp(t,[0,.05,1.6,2.0,2.15,3.45,3.75,4.05,4.25,5.65,5.9,6.5,6.75,7.1,9.5,13.2,13.4,13.95,14.2,14.6,15.75,16.1,16.7,17.3],[.5,1.1,1.5,1.3,.5,.5,1.5,1.5,.6,.6,2.1,2.1,.7,0,0,0,2.0,2.0,.6,.35,.35,1.1,1.0,0])
def pico(f,p,db_,ini=0,lp=9000):
    y=le(f);y=Pedalboard([HighpassFilter(45),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float);e=uniform_filter1d((y**2).mean(0),1200);k=e.argmax()
    y=y/abs(y).max()*db(db_);f_=int(.02*SR);return em(y,int(p*SR)-k)
fo=pico('fs/244926.mp3',1.92,-5);fo*=np.interp(t,[0,.9,1.9,2.5,3.1],[0,.2,1,.6,0])
fl=pico('fs/186374.mp3',3.90,-9);fl*=np.interp(t,[0,3.5,3.8,4.4,4.6],[0,0,1,.7,0])
br=le('fs/637523.mp3',1,4);br=Pedalboard([HighpassFilter(120)])(br.astype('f4'),SR).astype(float);br*=db(-21-rms(br));br=em(br,int(6.9*SR));br*=np.interp(t,[6.9,7.1,8.3,8.5,9.05,9.2,9.6],[0,.9,.9,2.3,2.3,.8,0])
f2=sum(pico('fs/244926.mp3',p,d)*np.interp(t,[p-.6,p-.05,p+.35,p+.7],[0,1,.55,0]) for p,d in((6.97,-8),(9.45,-8),(14.45,-7)))
cr=pico('fs/364923.mp3',10.14,-13,lp=15000)*np.interp(t,[9.9,10.0,10.9,11.1],[0,1,1,0])+pico('fs/573577.mp3',12.96,-15,lp=15000)*np.interp(t,[12.75,12.85,13.3,13.45],[0,1,1,0])+pico('fs/364923.mp3',13.76,-14,lp=15000)*np.interp(t,[13.5,13.6,14.2,14.4],[0,1,1,0])
mu*=db(-15-rms(mu[:,int(2*SR):int(4.4*SR)]))
mu*=np.interp(t,[0,16.45,16.6,D],[1,1,0,0])
def doma(y,alvo):
    k=np.abs(y).max(0);e=np.maximum(uniform_filter1d(k,240),k*.0+1e-6);return np.tanh(y/alvo)*alvo
br=doma(br*1.15,db(-13))
hh=lambda z,a,b:rms(Pedalboard([HighpassFilter(300)])(z[:,int(a*SR):int(b*SR)].astype('f4'),SR))
c2=np.zeros_like(cr)
for a_,b_,p,q_,al in((9.9,11.1,10.1,10.3,-2),(12.75,13.45,12.92,13.09,-2)):
    z=cr.copy();z[:,:int(a_*SR)]=0;z[:,int(b_*SR):]=0
    for _ in range(5): z=doma(z*db(hh(mu,p,q_)+al-hh(z,p,q_)),db(-7))
    c2+=z
cr=c2;mu*=1-.3*np.interp(t,[10.05,10.1,10.3,10.5,12.84,12.92,13.09,13.25],[0,1,1,0,0,.7,.7,0])
x=mu+ch+fo+fl+br+f2+cr;x[:,-int(.1*SR):]*=np.linspace(1,0,int(.1*SR));x[:,:200]*=np.linspace(0,1,200)
m=pl.Meter(SR);g=0;T=db(-1.8);L=int(.004*SR)
for _ in range(8):
    y=x*db(g);k=uniform_filter1d(minimum_filter1d(np.minimum(1,T/np.maximum(abs(y).max(0),1e-9)),2*L+1),L);z=y*k;g+=-14-m.integrated_loudness(z.T)
wavfile.write('somw.wav',SR,(z.T*32767).astype('int16'))
print('LUFS',m.integrated_loudness(z.T),'pico',20*np.log10(abs(z).max()),'ganho',g,'limitador min',20*np.log10(k.min()))
print('dB/0,25s',[int(rms(z[:,int(i*SR/4):int((i+1)*SR/4)])) for i in range(69)])
print('golpes',np.round(librosa.onset.onset_detect(y=mu.mean(0),sr=SR,units='time',delta=.15),3))

y=x*db(g);r=20*np.log10(np.minimum(1,T/np.maximum(abs(y).max(0),1e-9)));print('onde o limitador age',[(i/4,round(float(r[int(i*SR/4):int((i+1)*SR/4)].min()),1)) for i in range(69) if r[int(i*SR/4):int((i+1)*SR/4)].min()<-2])
h=lambda z:rms(Pedalboard([HighpassFilter(300)])(z.astype('f4'),SR))
print('efeito x musica (celular)',[(n,round(h(e[:,int(a*SR):int(b*SR)])-h(mu[:,int(a*SR):int(b*SR)]),1)) for n,e,a,b in(('chapa pausa',ch,5.9,6.5),('brasa pausa',br,8.5,9.05),('croc1',cr,10.1,10.3),('croc2',cr,12.92,13.09),('chapa pausa 2',ch,13.55,14.0))])