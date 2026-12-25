# a musica do Vitor, do compasso 15 ao 25, sem corte nem filtro; dois efeitos reais por baixo
import numpy as np,librosa,pyloudnorm as pl,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=48000;N=int(834/30*SR);t0=.054+15*4*60/95-.018
subprocess.run('ffmpeg -v error -y -i MUSICA.mp4 -vn -ar 48000 -ac 2 m.wav',shell=True)
y,_=librosa.load('m.wav',sr=SR,mono=False);i=int(t0*SR);x=y[:,i:i+N].copy();c=int(.012*SR)
x[:,:c]=x[:,:c]*np.linspace(0,1,c)+y[:,i+N:i+N+c]*np.linspace(1,0,c)          # emenda do looping: a cauda do fim entra no comeco
me=pl.Meter(SR);x*=10**((-14.2-me.integrated_loudness(x.T))/20);m=x.copy()
def ef(n,f,db,sai=.5,antes=9,hp=60):
    z,_=librosa.load(f's/{n}.mp3',sr=SR,mono=False);z=np.atleast_2d(z);z=z if z.shape[0]==2 else np.vstack([z,z]);z=sosfilt(butter(2,hp,'high',output='sos',fs=SR),z);p=int(librosa.feature.rms(y=z.mean(0),frame_length=512,hop_length=64)[0].argmax()*64)
    a=max(0,p-int(antes*SR));z=z[:,a:p+int(1.4*SR)];p-=a;k=int(sai*SR);z[:,-k:]*=np.linspace(1,0,k)**1.5;z=z/abs(z).max()*10**(db/20);j=int(f/30*SR)-p;x[:,j:j+z.shape[1]]+=z
ef('onda_1',380,-15);ef('fogo_1',531,-7,sai=.9,hp=260)
from scipy.ndimage import maximum_filter1d as mx,gaussian_filter1d as gs,minimum_filter1d as mn;e_=mx(abs(x).max(0),480);g_=gs(mn(np.minimum(1,.84/np.maximum(e_,1e-6)),1200),300);x=x*g_;pk=abs(x).max();x=x*min(1,10**(-1.2/20)/pk);wavfile.write('som.wav',SR,(x.T*32767).astype('i2'));wavfile.write('so_musica.wav',SR,(m.T*32767).astype('i2'))
db=lambda a:int(20*np.log10(np.sqrt((a**2).mean())+1e-7));b=1.6*0+4*60/95;print('LUFS %.1f pico %.1f'%(me.integrated_loudness(x.T),20*np.log10(abs(x).max())),'por compasso',[db(x[:,int(k*b*SR):int((k+1)*b*SR)]) for k in range(11)])
o=librosa.onset.onset_strength(y=x.mean(0),sr=SR,hop_length=128);on=librosa.onset.onset_detect(onset_envelope=o,sr=SR,hop_length=128,units='time',delta=.03);T=lambda c,t=1:int(round((c*4+t-1)*1800/95))
print('batida x imagem (ms)',[(T(c,t),int(1000*(on[abs(on-T(c,t)/30).argmin()]-T(c,t)/30))) for c,t in((0,2),(1,1),(1,2),(1,3),(1,4),(2,1),(2,1.5),(2,2),(2,2.5),(2,3),(2,3.5),(2,4),(2,4.5),(3,1),(3,2),(3,3),(5,2.5),(6,1),(7,1),(7,2),(8,1),(8,2),(9,1),(9,2))])
