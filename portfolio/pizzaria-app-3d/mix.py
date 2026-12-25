import numpy as np,librosa,pyloudnorm as pl,json,os
from pedalboard import *
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,minimum_filter1d
SR=48000;N=int(816/30*SR);me=pl.Meter(SR);db=lambda x:10**(x/20);t=np.arange(N)/SR
# ---- voz: cortada sempre no silêncio entre frases
v,_=librosa.load('vz/lucas-v4.mp3',sr=SR);E=np.sqrt(np.convolve(v**2,np.ones(960)/960,'same'))
SEG=[(0,1.55,.2),(1.55,3.3,2.03),(3.3,5.05,3.92),(5.05,6.45,5.87),(6.45,7.55,7.42),(7.55,9.82,8.87),(9.82,11.55,11.54),(11.55,13.72,13.47),(13.72,15.75,16.32),(15.75,16.8,19.24),(16.8,len(v)/SR,20.96)]
voz=np.zeros(N)
for a,b,d in SEG:
    for k in(a,b):
        if 0<k<len(v)/SR-.05:assert E[int(k*SR)]<.012,('corte fora do silêncio',k,E[int(k*SR)])
    y=v[int(a*SR):int(b*SR)].copy();f=int(.01*SR);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);i=int(d*SR);voz[i:i+len(y)]+=y[:N-i]
voz=Pedalboard([HighpassFilter(85),PeakFilter(260,-1.5,1),PeakFilter(3400,2,.9),HighShelfFilter(9000,1.5),Compressor(-20,2.6,4,90)])(voz[None].astype('f4'),SR)[0].astype(float)
voz*=db(-15.2-me.integrated_loudness(voz))
# ---- música
m,_=librosa.load('../pz/m/t2.mp3',sr=SR,mono=False);m=m[:,:N];m=m*db(-19.5-me.integrated_loudness(m.T));fala=uniform_filter1d((uniform_filter1d(abs(voz),int(.05*SR))>.006).astype(float),int(.22*SR))
eq=Pedalboard([PeakFilter(2200,-3.5,.7)])(m.astype('f4'),SR).astype(float);m=m*(1-fala)+eq*fala;m*=db(-5.0*fala+2.2*(1-fala));m*=np.clip((N/SR-t)/.7,0,1)**.8
# ---- efeitos
fx=np.zeros((2,N));log=[];FO=json.load(open('../pz/fonte.json'))
def p(n,s,nivel,ini=None,dur=None,al='pico',hp=90,pn=0,sai=.05):
    f=f'../p4/b/{n}.mp3' if n.split('_')[0] in('tapa','papelao') else f'b/{n}.mp3' if n.split('_')[0] in('impressora','carimbo','corta','papel') else f'../pz/b/{n}.mp3' if os.path.exists(f'../pz/b/{n}.mp3') else f'../sfx/b/{n}.mp3';y,_=librosa.load(f,sr=SR,mono=False);y=np.atleast_2d(y);y=np.repeat(y,2,0) if len(y)==1 else y
    y0=y
    if ini and ini>0:y=y[:,int(ini*SR):]
    if ini==-1:
        q=np.convolve((y0.mean(0))**2,np.ones(int(dur*SR)),'valid');k=int(q.argmax());y=y0[:,k:]
    if dur:y=y[:,:int(dur*SR)]
    y=Pedalboard([HighpassFilter(hp)])(y.astype('f4'),SR).astype(float);e=librosa.feature.rms(y=y.mean(0),frame_length=256,hop_length=64)[0];a=s-(e.argmax()*64/SR if al=='pico' else 0);L=y.shape[1];z=min(L//4,int(.004*SR));y[:,:z]*=np.linspace(0,1,z);z=min(L//2,int(sai*SR));y[:,-z:]*=np.linspace(1,0,z)
    y=y/abs(y).max()*db(nivel)*np.array([[1-max(0,pn)],[1+min(0,pn)]]);i=int(a*SR);j=max(0,-i);i=max(0,i);k=min(L-j,N-i);fx[:,i:i+k]+=y[:,j:j+k];log.append((s,n))
p('tapa_2',.30,1,hp=60);p('ar2_2',2.14,-13);p('forno_3',2.2,-3,ini=-1,dur=1.6,al='ini',sai=.4);p('papelao_2',4.10,-7);p('ar2_0',6.3,-17)
p('grave_0',7.58,-7,hp=45);p('encaixe_0',7.6,-6);p('ar2_1',8.72,-11);p('encaixe_0',9.78,-3);p('encaixe_0',10.32,-2);p('ar2_0',11.3,-18)
for i,s in enumerate((11.85,12.25,12.65)):p('toque_2',s,-13-i)
p('ar2_0',14.6,-12);p('ar2_1',15.9,-19);p('grave_0',16.0,-9,hp=45);p('ar2_1',17.6,-13);p('ar2_2',20.4,-12)

for i,s in enumerate((20.62,20.86,21.22,21.72,22.05)):p('impressora_0',s,-6,ini=.5+.8*i,dur=.23,al='ini',sai=.04)
p('carimbo_0',22.54,-5);p('grave_1',22.54,-15,hp=60);p('ar2_0',23.95,-14)
x=voz+m+fx;x=Pedalboard([HighpassFilter(30),Compressor(-13,1.6,10,120)])(x.astype('f4'),SR).astype(float);G=0;teto=db(-2.4)
for _ in range(8):
    y=x*db(G);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(y).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(y*k,-teto,teto);G+=-14-me.integrated_loudness(z.T)
wavfile.write('mix4.wav',SR,(z.T*32767).astype(np.int16));rm=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9);F=fala>.9;hp=lambda y:Pedalboard([HighpassFilter(300),HighpassFilter(300)])(np.atleast_2d(y).astype('f4'),SR)
print('LUFS %.2f'%me.integrated_loudness(z.T),'| voz sobre música na fala: %.1f dB, no celular %.1f dB'%(rm(voz[F])-rm(m[:,F]),rm(hp(voz)[:,F])-rm(hp(m)[:,F])))
for s,n in log:
    i=slice(max(0,int((s-.03)*SR)),int((s+.1)*SR));print(f'{n}@{s} {rm(fx[:,i])-rm((voz+m)[:,i]):+.0f}',end=' | ')
print();print('vol 0,5s',[int(round(rm(z[:,i*SR//2:(i+1)*SR//2]))) for i in range(54)])
mu=librosa.resample(z.mean(0),orig_sr=SR,target_sr=16000);wavfile.write('mix4_16.wav',16000,(mu*32767).astype(np.int16))
