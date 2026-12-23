import numpy as np,subprocess,sys
from pedalboard import Pedalboard,Reverb,Compressor,Limiter,HighpassFilter,LowpassFilter,Gain,Distortion,Delay,Chorus
import pyloudnorm as pyln
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.io import wavfile
SR=48000;DUR=22.0;N=int(SR*DUR);rng=np.random.default_rng(7);BT=.5
Z=lambda:np.zeros((2,N))
def poe(b,s,t,g=1.,pan=0.):
    i=int(t*SR);s=np.atleast_2d(s);s=np.vstack([s[0],s[-1]]);n=min(s.shape[1],N-i)
    if n>0 and i>=0:b[0,i:i+n]+=s[0,:n]*g*np.sqrt((1-pan)/2)*1.414;b[1,i:i+n]+=s[1,:n]*g*np.sqrt((1+pan)/2)*1.414
def T(d):return np.arange(int(d*SR))/SR
def fil(x,f,tp='low',o=4):return sosfilt(butter(o,f,tp,fs=SR,output='sos'),x)
def nota(m):return 440*2**((m-69)/12)
def serra(f,d,det=(-.09,0,.08)):
    t=T(d);return sum(2*((f*2**(c/12)*t+rng.random())%1)-1 for c in det)/len(det)
def kick():t=T(.42);f=48+170*np.exp(-t*34)+40*np.exp(-t*9);return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8.5))+.25*np.exp(-t*400)*rng.standard_normal(len(t))
def clap():
    t=T(.30);e=sum(np.where(t>=a,np.exp(-(t-a)*k),0) for a,k in((0,160),(.011,150),(.023,17)));return fil(fil(rng.standard_normal(len(t)),950,'high'),7500)*e*.9
def hat(d=.05,ab=0):t=T(.26 if ab else .07);return fil(rng.standard_normal(len(t)),7800,'high')*np.exp(-t*(14 if ab else 62))
def sub808(m,d,g0=0):t=T(d);f=nota(m)*2**(g0/12*np.exp(-t*14));x=np.sin(2*np.pi*np.cumsum(f)/SR);return np.tanh(2.2*x)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.04)*np.exp(-t*.9)
def pluck(m,d=.32,br=1.):
    t=T(d);x=serra(nota(m),d);c=np.exp(-t*13);return (fil(x,900)*.6+fil(x,4200*br+300)*c)*np.exp(-t*8)*np.minimum(1,t/.002)
def pad(ms,d,fc):
    x=np.vstack([sum(serra(nota(m),d,(-.13,.02,.11)) for m in ms),sum(serra(nota(m),d,(-.10,-.03,.14)) for m in ms)])/len(ms);t=T(d);return np.vstack([fil(c,fc) for c in x])*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25)
bat,bx,mel,pd_=Z(),Z(),Z(),Z();K,C=kick(),clap();kicks=[]
prog=[(41,(53,56,60,63)),(37,(53,56,61,65)),(44,(51,56,60,63)),(39,(51,55,58,63))] # Fm Db Ab Eb
for bar in range(11):
    t0=bar*2.;r,ac=prog[bar%4];intro=bar==0;dentro=9<=t0+.01+1<14.6 and bar in(5,6);drop=t0>=15.9 or bar==8;fim=bar==10
    pd=pad(ac,2.02,700 if intro else 1100 if dentro else 1900);poe(pd_,pd,t0,.16 if not intro else .20)
    if intro:
        for k in range(8):poe(bat,hat(),t0+k*.25,.05+.012*k)
        poe(bx,sub808(29,1.9),t0+.28,.42);continue
    for b in range(4):
        tb=t0+b*BT
        if fim and tb>=20.99:continue
        if 14.95<=tb<15.49:continue                # respiro antes do resultado
        if not(dentro and b in(1,3)):poe(bat,K,tb,.95);kicks.append(tb)
        if b in(1,3):poe(bat,C,tb,.50)
        poe(bat,hat(ab=1),tb+.25,.17,.2)
        for s in(0,.125,.25,.375):
            if rng.random()<.86:poe(bat,hat(),tb+s+(.012 if s in(.125,.375) else 0),.075+.05*rng.random(),-.25)
    pt=((0,.42,0),(.75,.22,0),(1.0,.40,0),(1.625,.30,12)) if not dentro else ((0,.9,0),(1.25,.6,0))
    for o,d,g in pt:
        if 14.95<=t0+o<15.49 or (fim and t0+o>=21):continue
        poe(bx,sub808(r-12+(0 if r>=40 else 0),d,g),t0+o,.62)
    arp=[0,2,1,3,2,1,3,2,0,2,1,3,2,3,1,2]
    for k,a in enumerate(arp):
        tt=t0+k*.125
        if 14.95<=tt<15.49 or (fim and tt>=21) or (k in(3,9,14)):continue
        poe(mel,pluck(ac[a]+12,br=1.5 if drop else .55 if dentro else 1.),tt,.17 if drop else .12,.45*np.sin(k*1.9))
for tt in(21.0,):poe(bat,K,tt,1.);poe(bat,C,tt,.6);poe(bx,sub808(29,1.0),tt,.7);poe(mel,pad((53,56,60,65),1.0,2600),tt,.25)
# preenchimento antes do resultado
for k in range(8):poe(bat,C,14.0+k*.125*(1 if k<4 else 1),.12+.045*k)
side=np.ones(N)
for k in kicks:
    i=int(k*SR);n=int(.24*SR);e=1-.72*(1-np.linspace(0,1,n))**1.6;m=min(n,N-i);side[i:i+m]=np.minimum(side[i:i+m],e[:m])
mel=Pedalboard([Delay(.375,.28,.22),Reverb(room_size=.55,wet_level=.20,dry_level=.85)])(mel.astype(np.float32),SR);pd_=Pedalboard([Chorus(mix=.35),HighpassFilter(170),Reverb(room_size=.7,wet_level=.3,dry_level=.7)])(pd_.astype(np.float32),SR)
bat=Pedalboard([Compressor(-16,3,6,90),Reverb(room_size=.18,wet_level=.05,dry_level=.97)])(bat.astype(np.float32),SR);bx=Pedalboard([Distortion(5),LowpassFilter(900),Gain(-5)])(bx.astype(np.float32),SR)
mus=bat*.85+bx*.80*side+(mel*1.5+pd_*1.4)*side
# ---------- efeitos reais, no quadro
def carrega(n):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'som/fs/{n}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).T.astype(float)
fx=Z()
def ef(n,t,d,db,de=None,a=.01,s=.08,hp=None,vel=1.):
    x=carrega(n)
    if vel!=1:q=np.arange(0,x.shape[1]-1,vel);x=np.vstack([np.interp(q,np.arange(x.shape[1]),c) for c in x])
    if de is None:# trecho mais cheio
        e=np.convolve((x**2).sum(0)[::240],np.ones(max(1,int(d*200))),'valid');de=e.argmax()*240/SR
    y=x[:,int(de*SR):int((de+d)*SR)].copy();n_=y.shape[1];tt=np.arange(n_)/SR;y*=np.minimum(1,tt/a)*np.minimum(1,(n_/SR-tt)/s)
    if hp:y=np.vstack([fil(c,hp,'high') for c in y])
    y*=10**(db/20)/max(1e-6,np.sqrt((y**2).mean()));y=np.clip(y,-1,1);poe(fx,y,t)
ef('impacto',.27,1.2,-15,0);ef('sub',.28,1.4,-17,0);ef('lama',.34,.8,-24,0)
ef('woosh2',1.86,.5,-25);ef('escova2',2.02,1.45,-22,a=.04);ef('bolhas',2.3,1.1,-30)
ef('jato2',3.50,.98,-22,a=.05,s=.12);ef('jato',4.52,1.42,-19,a=.04,s=.2);ef('gotas',5.7,.8,-30)
ef('luva',6.05,1.40,-24,a=.05);ef('pano',7.52,1.42,-24,a=.04)
ef('aspira',9.0,1.48,-23,a=.05,s=.12);ef('escova',10.52,1.42,-26,a=.03);ef('escova2',12.02,1.2,-24,1.5,a=.03,vel=1.15);ef('pano',13.27,1.18,-24,.4,a=.03,vel=1.1)
ef('brilho',14.5,1.0,-25,a=.03,s=.3);ef('riser',14.45,1.04,-21,1.7,a=.2,s=.03);ef('boom',15.5,1.6,-16,0);ef('impacto',15.5,.9,-20,0,vel=.8);ef('brilho',15.55,1.7,-23,s=.5)
ef('woosh',17.1,1.0,-24);ef('brilho',17.5,1.4,-26,s=.5);ef('woosh2',18.86,.5,-25);ef('boom',19.0,1.5,-19,0)
duck=np.ones(N);e=np.sqrt(np.convolve((fx**2).mean(0),np.ones(2400)/2400,'same'));duck=1-.34*np.clip(e/.09,0,1)
mix=mus*duck*.62+fx*1.15;mix[:,-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))**1.3
mix=Pedalboard([HighpassFilter(28),Compressor(-14,2,12,140)])(mix.astype(np.float32),SR);me=pyln.Meter(SR)
from scipy.ndimage import minimum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
def lim(x,teto):# limitador com antecipação
    p=np.abs(resample_poly(x,4,1,axis=1)).max(0);p=p[:x.shape[1]*4].reshape(-1,4).max(1);g=np.minimum(1,teto/np.maximum(p,1e-9));g=uniform_filter1d(minimum_filter1d(g,481),481);return x*g
base=Pedalboard([LowpassFilter(17500),LowpassFilter(17500)])(mix,SR).astype(float);g=0.
for _ in range(6):mix=lim(base*10**(g/20),10**(-3.0/20));g+=-14.0-me.integrated_loudness(mix.T)
wavfile.write('som/final.wav',SR,(np.clip(mix.T,-1,1)*32767).astype(np.int16));print('LUFS %.2f pico %.2f'%(me.integrated_loudness(mix.T),20*np.log10(abs(mix).max())))
w=int(.05*SR);r=np.sqrt((mix.mean(0)[:N//w*w].reshape(-1,w)**2).mean(1));print('mais baixos',[(round(i*.05,2),round(20*np.log10(r[i]+1e-9))) for i in np.argsort(r[:430])[:5]])
