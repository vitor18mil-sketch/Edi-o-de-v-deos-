import sys,numpy as np,librosa,pyloudnorm as pl,warnings;warnings.filterwarnings('ignore')
from pedalboard import *
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,minimum_filter1d
Q=sys.argv[1];D={'s':15.0,'p':14.6}[Q];SR=48000;N=int(round(D*SR));t=np.arange(N)/SR
db=lambda x:10**(x/20);rms=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);I=lambda a,b:np.interp(t,a,b)
def le(f,a=0,d=None,hp=90,lp=14000):
    y,_=librosa.load(f,sr=SR,mono=False,offset=a,duration=d);y=np.stack([y,y]) if y.ndim==1 else y[:2];return Pedalboard([HighpassFilter(hp),LowpassFilter(lp)])(y.astype('f4'),SR).astype(float)
def em(y,i):
    o=np.zeros((2,N));a=max(0,-i);i=max(0,i);k=min(N-i,y.shape[1]-a);o[:,i:i+k]=y[:,a:a+k];return o
H=lambda z,a,b:rms(Pedalboard([HighpassFilter(300)])(z[:,int(a*SR):int(b*SR)].astype('f4'),SR))
mu,_=librosa.load('m/'+{'s':'s_house','p':'p_funk'}[Q]+'.mp3',sr=SR,mono=False);mu=em(mu,0)*db(-15-rms(mu));E={}
if Q=='s':
    c=mu[:,int(10.50*SR):].copy();c[:,:900]*=np.linspace(0,1,900);mu=mu+em(c,int((10.50+2.667)*SR))*db(-5)
# textura: nivel relativo a musica no trecho (acima de 300 Hz); impacto: pico no quadro exato
def tex(n,f,a,t0,t1,rel,env,hp=150,lp=12000):
    y=le(f'fx/{f}.mp3',a,t1-t0,hp,lp);z=em(y,int(t0*SR))*I(*env);E[n]=z*db(H(mu,t0+.1,t1-.1)+rel-H(z,t0+.1,t1-.1))
def pic(n,f,p,nivel,a=0,d=None,hp=90,lp=14000):
    y=le(f'fx/{f}.mp3',a,d,hp,lp);e=uniform_filter1d((y**2).mean(0),900);y[:,-900:]*=np.linspace(1,0,900);E[n]=em(y/abs(y).max()*db(nivel),int(p*SR)-e.argmax())
if Q=='p':
    tex('agua','272032',6,3.55,5.3,2,([3.55,3.75,4.5,4.9,5.3],[0,1,1,.6,0]))
    tex('agua2','272032',14,10.9,11.9,-4,([10.9,11.1,11.45,11.9],[0,1,.8,0]))
    tex('arfar','724909',1,5.1,6.5,-9,([5.1,5.25,6.3,6.5],[0,1,1,0]))
    pic('palma','771247',9.27+.01,-3,7.2,.7);pic('latido','800278',13.89,-4)
else:
    tex('agua','486441',4,2.68,5.5,-7,([2.68,2.85,5.2,5.5],[0,1,1,0]))
    pic('spray','536408',5.98,-8);pic('spray2','536408',6.62,-14)
    tex('secador','447382',5,8.0,10.56,-8,([8.0,8.15,10.3,10.55],[0,1,1,0]),200,9000)
    pic('sopro','389170',10.56,-9,lp=9000)
x=mu+sum(E.values());x*=I([0,.004,D-.45,D-.02,D],[0,1,1,0,0]);m=pl.Meter(SR);g=0;T=db(-1.8);L=int(.004*SR)
for _ in range(8):
    y=x*db(g);k=uniform_filter1d(minimum_filter1d(np.minimum(1,T/np.maximum(abs(y).max(0),1e-9)),2*L+1),L);z=y*k;g+=-14-m.integrated_loudness(z.T)
wavfile.write(f'som_{Q}.wav',SR,(z.T*32767).astype('int16'));print(Q,'LUFS',round(m.integrated_loudness(z.T),2),'pico',round(20*np.log10(abs(z).max()),2),'limitador',round(20*np.log10(k.min()),1))
print('0,25s',[int(rms(z[:,int(i*SR/4):int((i+1)*SR/4)])) for i in range(int(D*4))])
for n,e in E.items():
    w=np.where(abs(e).max(0)>abs(e).max()*.15)[0];a,b=w[0]/SR,w[-1]/SR;print(n,round(a,2),round(b,2),'efeito-musica',round(H(e,a,b)-H(mu,a,b),1))
print('golpes',np.round(librosa.onset.onset_detect(y=mu.mean(0),sr=SR,units='time',delta=.2),2))
