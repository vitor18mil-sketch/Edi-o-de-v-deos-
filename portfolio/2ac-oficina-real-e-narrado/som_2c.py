from mesa import *
import sys;sys.path.insert(0,'../of')
from mapa2 import VOZ,FIM
D=FIM/30;N=int(D*SR);b=lambda f:f/30
m=le('m/q2.mp3');k=(30/17*60)/105.;t0=9.753-b(272)*k
idx=(np.arange(N)/SR*k+t0-.004)*SR;mus=np.stack([np.interp(idx,np.arange(m.shape[1]),c,left=0,right=0) for c in m])
T4=int(b(68)*SR);c=int(.02*SR);y=mus[:,T4:2*T4+c].copy();w=np.linspace(0,1,c);mus[:,:T4]=y[:,:T4];mus[:,T4:T4+c]=mus[:,T4:T4+c]*w+y[:,T4:]*(1-w)
i=int(b(272)*SR);mus[:,:i]*=10**(4/20);mus=Pedalboard([Compressor(-22,2.2,15,220)])(EQ(mus,-2,2.5).astype('f4'),SR).astype(float)
voz,_=librosa.load('../of/voz/voz_2_lucas.mp3',sr=SR,mono=True);V=np.zeros(N)
for a,z,f in VOZ:
    y=voz[int(a*SR):int(z*SR)].copy();c=int(.012*SR);y[:c]*=np.linspace(0,1,c);y[-c:]*=np.linspace(1,0,c);i=int(f/30*SR);V[i:i+len(y)]+=y[:N-i]
V=Pedalboard([HighpassFilter(75),PeakFilter(260,-1.5,.9),PeakFilter(3400,1.8,.8),Compressor(-20,2.2,6,120)])(V[None].astype('f4'),SR)[0].astype(float);V*=10**((-16-me.integrated_loudness(V))/20)
M=Mesa(D,mus,-19.5);p=M.p
e=np.sqrt(np.maximum(0,uniform_filter1d(V**2,int(.05*SR))));env=np.clip(e[::48]/.045,0,1);g=0.;o=[]
for i in range(len(env)):v=env[i:i+90].max();g=g+(v-g)/(35 if v>g else 330);o.append(g)
du=np.interp(np.arange(N),np.arange(len(o))*48,o);M.mus*=10**(-7.5*du/20)
p('chiado_3',b(78),acima=2,dur=2.0,al='ini',hp=300,lp=7500,ent=.1,sai=.6)
p('larga_3',b(154),db=-15,semi=-4);p('larga_3',b(197),db=-14,semi=-5);p('larga_3',b(234),db=-13,semi=-6)
p('luzgar_1',b(275),db=-7)
p('recebe_2',b(318),db=-17);p('foto_1',b(354),db=-13);p('recebe_1',b(373),db=-16)
p('toque_2',b(454),db=-13,lp=8000)
p('pinca_2',b(468),db=-10);p('catraca_0',b(490),db=-15,dur=.6,al='ini')
p('poe_2',b(512),db=-10)
p('ar2_0',b(578),db=-19)
p('luzgar_1',b(702),db=-9);p('grave_1',b(748),db=-9);p('toque_2',b(790),db=-17,lp=8000)
fx=Pedalboard([Reverb(room_size=.18,damping=.6,wet_level=.06,dry_level=.97)])(M.fx[:,:N].astype('f4'),SR).astype(float)*10**(-3*du/20)
c=int(.9*SR);M.mus[:,-c:]*=np.linspace(1,0,c)**1.2
x0=Pedalboard([HighpassFilter(28),Compressor(-13,1.5,15,150)])((M.mus+fx).astype('f4'),SR).astype(float)+V;g=0.;teto=10**(-4.3/20)
for _ in range(9):
    x=x0*10**(g/20);L=int(.004*SR);q=np.minimum(1,teto/np.maximum(abs(x).max(0),1e-9));q=uniform_filter1d(minimum_filter1d(q,2*L+1),L);z=np.clip(x*q,-teto,teto);g+=-14-me.integrated_loudness(z.T)
wavfile.write('../of/final_2c.wav',SR,(z.T*32767).astype(np.int16));print('LUFS %.2f pico %.2f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())))
fala=du>.8;r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voz sobre o resto na fala: %.1f dB | celular %.1f dB'%(r(V[fala])-r((M.mus+fx)[:,fala]),r(sosfilt(HP3,V)[fala])-r(sosfilt(HP3,(M.mus+fx).mean(0))[fala])))
print('efeito x música no celular:',' '.join('%s@%d:%+d'%(n,round(t*30),cel(fx[:,int(a*SR):int(b_*SR)])-cel(M.mus[:,int(a*SR):int(b_*SR)])) for n,t,a,b_ in M.rel))
u=SR//2;print('volume a cada 0,5 s:',[int(round(r(z[:,i*u:(i+1)*u]))) for i in range(N//u)])
