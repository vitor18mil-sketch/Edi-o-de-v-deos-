# mixagem do comercial narrado: música remontada na grade do vídeo, voz na frente, poucos efeitos e no quadro certo
from mesa import *
import sys;sys.path.insert(0,'../pc')
from mapa import VOZ,FIM
D=FIM/30;N=int(round(D*SR));m=le('m/n1.mp3');F=.046
def tr(o,d,a,b,g=0,cauda=.0):
    """d: tempo no vídeo; a..b: trecho da música"""
    c=int(.008*SR);i=int(d*SR);y=m[:,int(max(0,a+F)*SR)-c:int((b+F+cauda)*SR)].copy();y[:,:c]*=np.linspace(0,1,c);z=int(max(cauda,.008)*SR);y[:,-z:]*=np.linspace(1,0,z)**2;i-=c
    if i<0:y=y[:,-i:];i=0
    y=y[:,:N-i];o[:,i:i+y.shape[1]]+=y*10**(g/20)
mus=np.zeros((2,N));b=lambda f:f/30
tr(mus,0,8-b(65),8,5,.3);tr(mus,b(65),8,14,5,.4);tr(mus,b(245),0,5,5,.02);tr(mus,b(395),16,28,0,.35);tr(mus,b(755),10,14,5,.05);tr(mus,b(875),24,32,0)
mus=Pedalboard([Compressor(-22,2.2,15,220)])(EQ(mus,-2,2.5).astype('f4'),SR).astype(float)
voz,_=librosa.load('../pc/voz/voz_2_moretti.mp3',sr=SR,mono=True);V=np.zeros(N)
for a,z,f in VOZ:
    y=voz[int(a*SR):int(z*SR)].copy();c=int(.012*SR);y[:c]*=np.linspace(0,1,c);y[-c:]*=np.linspace(1,0,c);i=int(f/30*SR);V[i:i+len(y)]+=y[:N-i]
V=Pedalboard([HighpassFilter(75),PeakFilter(260,-1.5,.9),PeakFilter(3400,1.8,.8),Compressor(-20,2.2,6,120)])(V[None].astype('f4'),SR)[0].astype(float);V*=10**((-16-me.integrated_loudness(V))/20)
M=Mesa(D,mus,-19.5);p=M.p
e=np.sqrt(np.maximum(0,uniform_filter1d(V**2,int(.05*SR))));env=np.clip(e[::48]/.045,0,1);g=0.;o=[]
for i,v in enumerate(env):
    v=max(env[i:i+90]);g=g+(v-g)/(35 if v>g else 330);o.append(g)
du=np.interp(np.arange(N),np.arange(len(o))*48,o);M.mus*=10**(-7.5*du/20)
p('brilho_3',b(66),db=-15,sai=.4)
p('poeira_3',b(97),acima=-2,dur=.95,al='ini',sai=.15)
p('esponjaseca_0',b(141),acima=0,dur=1.05,al='ini',sai=.15)
p('luzgar_1',b(245),db=-9)
p('marca_3',b(303),db=-17);p('marca_3',b(316),db=-18,semi=2)
p('varre_0',b(370),db=-17)
p('jato_3',b(395),acima=-2,dur=1.5,al='ini',sai=.2)
p('esponja_1',b(440),acima=-4,dur=1.,al='ini',sai=.12)
p('politriz_2',b(470),acima=-5,dur=1.,al='ini',sai=.1)
p('politriz_2',b(560),acima=-3,dur=1.16,al='ini',sai=.1,ini=.6)
p('pincelmolhado_1',b(596),acima=-3,dur=.46,al='ini',sai=.06)
p('pincelar_3',b(610),acima=-3,dur=.62,al='ini',sai=.1)
p('secagem_2',b(632),acima=-3,dur=1.35,al='ini',sai=.4)
p('varre_1',b(716),db=-17)
p('chave_3',b(769),db=-14)
p('pegachave_0',b(809),db=-14)
p('motor_3',b(823),db=-11,dur=2.3,al='ini',sai=.7)
p('grave_1',b(875),db=-7)
p('envia_0',b(949),db=-13);p('envia_1',b(974),db=-16);p('recebe_2',b(1014),db=-14)
fx=Pedalboard([Reverb(room_size=.18,damping=.6,wet_level=.06,dry_level=.97)])(M.fx[:,:N].astype('f4'),SR).astype(float)*10**(-3*du/20)
c=int(.9*SR);M.mus[:,-c:]*=np.linspace(1,0,c)**1.2
x0=Pedalboard([HighpassFilter(28),Compressor(-13,1.5,15,150)])((M.mus+fx).astype('f4'),SR).astype(float)+V;g=0.;teto=10**(-4.3/20)
for _ in range(9):
    x=x0*10**(g/20);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(x).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(x*k,-teto,teto);g+=-14-me.integrated_loudness(z.T)
wavfile.write('../pc/final.wav',SR,(z.T*32767).astype(np.int16));print('LUFS %.2f pico %.2f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())))
fala=du>.8;r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voz sobre música+efeitos na fala: %.1f dB | na faixa do celular %.1f dB'%(r(V[fala])-r((M.mus+fx)[:,fala]),r(sosfilt(HP3,V)[fala])-r(sosfilt(HP3,(M.mus+fx).mean(0))[fala])))
print('efeito x música no celular:',' '.join('%s@%d:%+d'%(n,round(t*30),cel(fx[:,int(a*SR):int(b_*SR)])-cel(M.mus[:,int(a*SR):int(b_*SR)])) for n,t,a,b_ in M.rel))
u=SR//2;print('volume a cada 0,5 s:',[int(round(r(z[:,i*u:(i+1)*u]))) for i in range(N//u)])
