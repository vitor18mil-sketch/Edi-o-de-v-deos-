# trilha: trecho estereo ate 13,40 s + repique da gravacao do Vitor ate a virada (13,83 s) + a frase do comeco de novo, no compasso
import numpy as np,soundfile as sf,librosa,pyloudnorm as pl
from scipy.signal import fftconvolve,firwin2,butter,sosfiltfilt
SR=48000
r,_=sf.read('r.wav');o,_=sf.read('o.wav');om=o.mean(1);rm=r.mean(1)
def loc(c,w=.5):        # quanto a gravacao (o) atrasa em relacao a referencia (r), perto de c
    a=rm[int((c-w)*SR):int((c+w)*SR)];b=om[int((c-w-.2)*SR):int((c+w+.2)*SR)];hp=butter(4,300,'high',fs=SR,output='sos');a,b=sosfiltfilt(hp,a),sosfiltfilt(hp,b)
    k=fftconvolve(b,a[::-1],'valid');return k.argmax()/SR-.2,k.max()/np.sqrt((a**2).sum()*(b**2).sum())
for c in(1,4,7,10,12,12.8):print('atraso em',c,[round(float(x),4) for x in loc(c)])
D=loc(12.8)[0]
# acorde da virada: parece com qual?
def cr(y,t,d=.17):return librosa.feature.chroma_stft(y=y[int(t*SR):int((t+d)*SR)].astype('f4'),sr=SR,n_fft=8192,hop_length=2048).mean(1)
def onset(y,a,b):
    H=librosa.onset.onset_strength(y=y[int(a*SR):int(b*SR)].astype('f4'),sr=SR,hop_length=64,n_fft=512);return a+H.argmax()*64/SR
v=onset(om,13.7,14.0)-D;print('virada em',round(v,3))
q=cr(om,v+D+.01)
for t in(.067,3.52,3.556,6.98,10.40,12.12):x=cr(rm,t+.01);print('acorde',t,round(float((q*x).sum()/np.linalg.norm(q)/np.linalg.norm(x)),3))
# iguala o timbre da gravacao ao trecho estereo
P=lambda y:np.abs(librosa.stft(y.astype('f4'),n_fft=4096)).mean(1)
a,b=10.45,13.38;g=P(rm[int(a*SR):int(b*SR)])/(P(om[int((a+D)*SR):int((b+D)*SR)])+1e-6);g=np.exp(np.convolve(np.log(g+1e-6),np.ones(25)/25,'same'));f=np.linspace(0,SR/2,len(g));g=np.clip(g,.2,6);g[f>9000]=g[f>9000].min();fir=firwin2(2049,f,g,fs=SR)
oe=fftconvolve(om,fir)[1024:1024+len(om)]
np.save('v.npy',v)
V=v;C=13.40;IN=.067;FIM=18.9;n=int(FIM*SR);Y=np.zeros((n,2))
def poe(seg,t,fi=.004,fo=.01,k=1.):
    seg=seg*k;i=int(fi*SR);j=int(fo*SR);seg=seg.copy();seg[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None];seg[-j:]*=np.cos(np.linspace(0,np.pi/2,j))[:,None];p=int(t*SR);m=min(len(seg),n-p);Y[p:p+m]+=seg[:m]
x=.02
poe(r[:int(C*SR)],0,.001,x)
lv=np.sqrt((rm[int(13.05*SR):int(13.38*SR)]**2).mean()/(oe[int((13.05+D)*SR):int((13.38+D)*SR)]**2).mean());print('nivel',lv)
# a gravacao e mono e abafada: os agudos (>7 kHz) e a abertura estereo continuam com a propria cauda do repique, caindo
seg=np.repeat(oe[int((C-x+D)*SR):int((V+D-.006)*SR),None],2,1)*lv;m=len(seg);a0,a1=int(13.17*SR),int((C-.005)*SR);g_=r[a0:a1];w=int(.05*SR);U=np.zeros((m+len(g_),2));pp=0
ga=np.sqrt((sosfiltfilt(butter(4,7000,'high',fs=SR,output='sos'),rm)[int(13.15*SR):int(13.22*SR)]**2).mean()/(sosfiltfilt(butter(4,7000,'high',fs=SR,output='sos'),rm)[int(13.32*SR):int(13.39*SR)]**2).mean());tau=.17/np.log(max(ga,1.05));print('queda dos agudos tau',round(tau,3))
b_=r[int(12.70*SR):a1];S0=b_[::-1][:m]*1.0;S0=np.pad(S0,((0,max(0,m-len(S0))),(0,0)))   # lado: o mesmo acorde, espelhado no tempo (emenda sem salto)
e=np.exp(np.arange(len(g_))/SR/tau)[:,None];g_=g_*e;fa=np.ones(len(g_));fa[:w]=np.sin(np.linspace(0,np.pi/2,w));fa[-w:]=np.cos(np.linspace(0,np.pi/2,w))
while pp<m:U[pp:pp+len(g_)]+=g_*fa[:,None];pp+=len(g_)-w
U=U[:m]*np.exp(-(np.arange(m)/SR+C-x-13.17)/tau)[:,None];lp=butter(4,7000,'low',fs=SR,output='sos');hi=butter(4,7000,'high',fs=SR,output='sos');mid=U.mean(1,keepdims=True)
seg=sosfiltfilt(lp,seg,axis=0)+sosfiltfilt(hi,U,axis=0)+sosfiltfilt(lp,S0*.92-(S0*.92).mean(1,keepdims=True),axis=0)
poe(seg,C-x,x,.012)
pre=.006;t0=V-pre
dur=3.52-IN+pre
poe(r[int((IN-pre)*SR):int((IN+dur+.02-pre)*SR)],t0,.003,.02,1.45)
tf=t0+dur-pre;s=r[int(3.514*SR):int((3.514+FIM-tf)*SR)].copy();m=len(s);e=np.ones(m);j=int(.45*SR);e[j:]=np.cos(np.linspace(0,np.pi/2,m-j))**1.6
# no fim fica so o acorde soando
poe(s*e[:,None],tf,.003,.02,1.45)
print('ultimo acorde',round(tf,3))
M=pl.Meter(SR);Y*=10**((-14.6-M.integrated_loudness(Y))/20)
# passagem quieta por baixo da assinatura: sobe 3 dB, devagar, sem mexer nos toques fortes
q_=np.arange(n)/SR;Y*=(10**(3.2/20*np.clip(np.minimum((q_-14.75)/.5,(17.28-q_)/.12),0,1)))[:,None]
# limitador suave, so nos picos
L=10**(-2.6/20);env=np.abs(Y).max(1);w=int(.004*SR);from scipy.ndimage import maximum_filter1d,uniform_filter1d
G=np.minimum(1,L/np.maximum(uniform_filter1d(maximum_filter1d(env,2*w),w),1e-6));G=np.minimum(uniform_filter1d(G,w),1);Y*=G[:,None]
print('LUFS',round(M.integrated_loudness(Y),2),'pico',round(20*np.log10(np.abs(Y).max()),2),'limitou ate',round(20*np.log10(G.min()),1),'dB em',round(float((G<.97).mean()*100),1),'%')
sf.write('trilha.wav',Y,SR,subtype='PCM_24')
z=Y.mean(1);print('niveis',' '.join(f'{k*.25:.2f}:{20*np.log10(np.sqrt((z[int(k*.25*SR):int((k+1)*.25*SR)]**2).mean())+1e-6):.0f}' for k in range(46,73)))
