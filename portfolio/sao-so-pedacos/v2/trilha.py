# trilha 2: SO a gravacao do Vitor, continua do inicio ate a virada; na virada a frase do comeco entra uma vez, inteira, ate o acorde final
import numpy as np,soundfile as sf,pyloudnorm as pl
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
S=48000;D=.0496;o=sf.read('o.wav')[0].mean(1)
at=lambda a,b,k=.12:a+np.argmax(np.abs(o[int(a*S):int(b*S)])>k*np.abs(o[int(a*S):int(b*S)]).max())/S
n1=at(.15,.25);h=at(13.84,13.92,.5);print('primeira nota',round(n1,4),'virada na gravacao',round(h,4))
i0=int(round(D*S));fim=int((13.862)*S);V=(fim/S-D)+.003;n=int(18.9*S);y=np.zeros(n)
a=o[i0:fim].copy();j=int(.006*S);a[-j:]*=np.cos(np.linspace(0,np.pi/2,j));y[:len(a)]+=a
p0=int((n1-.003)*S);b=o[p0:p0+n-int((V-.003)*S)].copy()*1.1;c=int((3.62-n1+.45)*S);m=len(b);e=np.ones(m);e[c:]=np.cos(np.linspace(0,np.pi/2,m-c))**1.5;j=int(.002*S);e[:j]*=np.linspace(0,1,j);q=int((V-.003)*S);y[q:q+m]+=b*e
M=pl.Meter(S);Y=np.stack([y,y],1);Y*=10**((-16.0-M.integrated_loudness(Y))/20)
L=10**(-2.6/20);env=np.abs(Y).max(1);w=int(.005*S);g=np.minimum(1,L/np.maximum(maximum_filter1d(env,2*w+1),1e-6))
# solta devagar, para nao bombear
r=np.exp(-1/(.12*S));x=1.;G=np.empty(n)
for i,v in enumerate(g):x=v if v<x else 1-(1-x)*r if 1-(1-x)*r<v else v;G[i]=x
G=uniform_filter1d(G,w);Y*=G[:,None];Y=np.clip(Y,-L,L)
print('virada no video',round(V,4),'LUFS',round(M.integrated_loudness(Y),2),'pico',round(20*np.log10(abs(Y).max()),2),'limitou max dB',round(20*np.log10(G.min()),1),'tempo limitando >1dB %',round(100*np.mean(G<.89),1));sf.write('trilha.wav',Y,S,subtype='PCM_24')
