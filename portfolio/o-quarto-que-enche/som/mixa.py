# mixa.py MUSICA.wav PASTA_sfx SAIDA.wav : Sonho inteira + 3 efeitos no ponto certo
import sys,numpy as np,librosa,pyloudnorm as pl,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import maximum_filter1d as mx,minimum_filter1d as mn,gaussian_filter1d as gs
SR=48000;N=int(15.5*SR);t=np.arange(N)/SR;sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));m=librosa.load(sys.argv[1],sr=SR,mono=False)[0][:,:N]
db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-7);hp=lambda y,f:sosfiltfilt(butter(2,f,'high',fs=SR,output='sos'),y);lp=lambda y,f:sosfiltfilt(butter(2,f,'low',fs=SR,output='sos'),y)
le=lambda n:librosa.load(f'{sys.argv[2]}/{n}.mp3',sr=SR)[0]
def poe(y,ini,alvo,env):
    z=np.zeros(N);i=int(ini*SR);a=max(-i,0);s=y[a:a+N-max(i,0)];z[max(i,0):max(i,0)+len(s)]=s;k=env>.5;z*=env;return z*10**((alvo-db(z[k]))/20)
b=hp(le('bolhas_3'),250);s=le('saida_0');f=hp(le('fundo_2'),60);e=np.convolve(abs(s),np.ones(960)/960,'same');pk=e[:int(2*SR)].argmax()/SR
bo=poe(b,0,-33,sm(t/.15)*(1-.75*sm((t-1.9)/2))*(1-sm((t-5.0)/.9)))
# corpo da agua sem estalo no agudo, pico quando o vidro rompe
sa=poe(lp(s,7000),6.12-pk,-23,sm((t-5.7)/.3)*(1-sm((t-7.6)/1.6)))
ff=np.tile(f,3);fu=poe(ff,7.4,-29,sm((t-7.6)/1.6)*(1-.6*sm((t-11.9)/1.2))*(1-sm((t-14.2)/1.2)))
x=m+np.stack([bo*.9,bo])+np.stack([sa,sa*.92])+np.stack([fu,np.roll(fu,int(.011*SR))]);M=pl.Meter(SR)
for _ in range(3):
    x*=10**((-14.5-M.integrated_loudness(x.T))/20);p=mx(abs(x).max(0),480);x=x*gs(mn(np.minimum(1,.80/np.maximum(p,1e-6)),1200),300)
sf.write(sys.argv[3],x.T,SR,subtype='PCM_16');q=x.mean(0);print('pico da agua',round(pk,2),'LUFS %.1f pico %.1f'%(M.integrated_loudness(x.T),20*np.log10(abs(x).max())),[int(db(q[i:i+SR//2])) for i in range(0,N-SR//2+1,SR//2)])
