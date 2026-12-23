from mesa import *
F=lambda f:f/30;D=656/30
m=le('m/o3.mp3')
# grade: 112 -> 112,5 BPM
y=m.mean(0);o=librosa.onset.onset_strength(y=y,sr=SR,hop_length=256);t=np.arange(len(o))*256/SR;best=max(((np.interp(np.arange(p,18,60/b),t,o).mean(),b,p) for b in(111.9,112,112.1,112.5) for p in np.arange(0,.54,.006)));print('grade',best)
_,bpm,ph=best;ph=ph if ph<.45 else ph-60/bpm;k=112.5/bpm;N=int(D*SR);idx=(np.arange(N)/SR*k+ph-.004)*SR;mus=np.stack([np.interp(idx,np.arange(m.shape[1]),c,left=0,right=0) for c in m]);mus=EQ(mus)
r=[int(round(20*np.log10(np.sqrt((mus[:,int(i*64/120*SR/1):int((i+1)*64/120*SR/1)]**2).mean())+1e-6))) for i in range(int(D/ (64/120)))];print('nível por batida',r)
np.save('/tmp/claude-0/s/699197924864/scratchpad/of/mus.npy',mus.astype('f4'))
# música: 32 batidas + repete as batidas 24-32 + acorde final com cauda no quadro 640
N=int(672/30*SR);B=lambda b:int(round(b*16/30*SR));src=mus
def cola(o,src,a,b,d):
    c=int(.006*SR);y=src[:,max(0,B(a)-c):B(b)+c].copy();i=B(d)-(c if B(a)>=c else 0);y[:,:c]*=np.linspace(0,1,c);y[:,-c:]*=np.linspace(1,0,c);y=y[:,:N-i];o[:,i:i+y.shape[1]]+=y
out=np.zeros((2,N));cola(out,src,0,32,0);cola(out,src,24,32,32);cola(out,src,32,36,40)
# o chiado do freio ganha espaço: música sem grave por 2 batidas
out=respiro(out,176/30,206/30)
M=Mesa(672/30,out,-17.);p=M.p
p('larga_1',F(1),db=-6)
p('ar2_0',F(63),db=-19);p('larga_2',F(65),db=-10);p('clique_1',F(80),db=-19,dur=.25);p('clique_1',F(96),db=-19,semi=2,dur=.25)
p('freia_1',F(177),acima=-4,dur=1.15,al='ini',hp=250,lp=9500,sai=.35)
p('raspa_2',F(210),acima=-7,dur=1.1,al='ini',sai=.3)
p('lanterna_2',F(258),db=-11);p('ar_2',F(302),db=-17)
p('pinca_2',F(355),db=-8);p('encaixa_1',F(386),db=-9);p('catraca_0',F(390),db=-14,dur=.75,al='ini');p('torquimetro_2',F(424),db=-13)
p('poe_2',F(450),db=-10)
p('ar2_0',F(511),db=-17);p('gravaaudio_2',F(531),db=-15);p('toque_2',F(547),db=-16,lp=8000)
M.fecha('../of/final_2a.wav',fim=.35)
