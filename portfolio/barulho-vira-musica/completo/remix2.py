# remix: 4 estilos no mesmo tom (re menor) e velocidade; lado esquerdo/direito; 12 compassos a partir do quadro 84
import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,os
from pedalboard import *
SR=48000;BAR=2*SR;T1=84*2000;NB=12;N=T1+NB*BAR+16*2000;ON=.0485
M=pl.Meter(SR)
def ab(p):
    y,_=librosa.load(p,sr=SR,mono=False);y=y if y.ndim>1 else np.vstack([y,y]);return y.astype('f4')
ST={}
for n in('hip','rock_1','samba_0','eletro_1'):
    ch=ab(f'm2/{n}.mp3')[:,int(ON*SR):];g=10**((-16-M.integrated_loudness(ch[:,:4*BAR].T))/20);k=n.split('_')[0];ST[k]={'tudo':ch*g}
    for s in('drums','bass','guitar','piano','other'):
        y=ab(f'm2/st/{n}/{s}.mp3')[:,int(ON*SR):]
        if np.sqrt((y**2).mean())>1e-3:ST[k][s]=y*g
print({k:list(v) for k,v in ST.items()})
def fx(y,*e):return Pedalboard(list(e))(y.astype('f4'),SR)
def peda(y,b0,b1,off=0):
    """trecho do compasso b0 a b1 (tempos: fracao), com emendas de 6 ms"""
    a,b=int(b0*BAR),int(b1*BAR);z=y[:,a:b+400].copy();r=288;z[:,:r]*=np.linspace(0,1,r) if a else 1;n=min(z.shape[1],b-a+400);z=z[:,:n];z[:,-400:]*=np.linspace(1,0,400);return z
D=np.zeros((2,N+BAR*2),'f4')
def poe(y,b,g=1.):i=T1+int(round(b*BAR));n=min(y.shape[1],D.shape[1]-i);D[:,i:i+n]+=y[:,:n]*g
def lado(y,p,ou=-11):
    """p=-1 esquerda, 1 direita: o lado forte leva a soma, o outro fica baixo; grave no meio"""
    lo=fx(y,LowpassFilter(130),LowpassFilter(130));hi=y-lo;m=hi.mean(0)*1.12;f=10**(ou/20);L,R=(1,f) if p<0 else (f,1);return np.stack([m*L,m*R]).astype('f4')+lo.mean(0)*.95
H,R_,S_,E=ST['hip'],ST['rock'],ST['samba'],ST['eletro']
# no celular o rock e o samba sumiam: menos grave neles, para o nivel subir na parte que o celular toca
R_=dict(R_,tudo=fx(R_['tudo'],LowShelfFilter(150,-5.5,.7)));S_=dict(S_,tudo=fx(S_['tudo'],LowShelfFilter(170,-8,.7),HighShelfFilter(1800,2.,.7)))
Z=lambda k,ps:sum(k[p] for p in ps if p in k)
# 0-1 hip-hop; a virada recebe a palheta do rock vindo da esquerda
poe(peda(H['tudo'],0,2),0);poe(lado(peda(fx(R_['guitar'],HighpassFilter(180)),1.75,2),-1),1.75,.62)
# 2 rock so na esquerda, 3 samba so na direita
poe(lado(peda(R_['tudo'],0,1),-1),2,1.02);poe(lado(peda(S_['tudo'],0,1),1),3,1.0)
# 4 conversa: um tempo de cada lado, e no fim os dois; a base do hip-hop segura
# conversa limpa: cada tempo e de um lado so, a banda inteira dele; nada por baixo
for i,(k,p) in enumerate(((R_,-1),(S_,1),(R_,-1),(S_,1))):poe(lado(peda(k['tudo'],1+i/4,1+(i+1)/4),p),4+i/4,1.)
# 5-6 eletronica: abre aos poucos, bumbo inteiro
e=peda(E['tudo'],0,2);n=e.shape[1];lo=fx(e,LowpassFilter(160),LowpassFilter(160));hi=e-lo;o=np.zeros_like(hi);bl=1200
fil=Pedalboard([LowpassFilter(900)])
for i in range(0,n,bl):t=min(1,i/n*1.15);fil[0].cutoff_frequency_hz=1100*(15)**t;o[:,i:i+bl]=fil(hi[:,i:i+bl],SR,reset=(i==0))
poe(o*np.linspace(1.0,1.0,n)+lo,5,1.0)
# 7 cada encaixe traz um estilo: entra um, sai o anterior; bumbo e sintetizador seguem
al_=lambda y,h:fx(y,HighpassFilter(h),HighpassFilter(h))
poe(peda(E['tudo'],2,3),7,.92);poe(peda(al_(H['drums'],220),0,.25),7.0,.45);poe(lado(peda(al_(R_['guitar'],200),0,.25),-1,-8),7.25,.72);poe(lado(peda(al_(S_['drums'],260),.5,.75),1,-8),7.5,.62);poe(peda(al_(H['drums'],220),.75,1),7.75,.50)
# 8-11 remix
# um bumbo, um grave e um instrumento principal por vez; os outros respondem no espaco
def duck(q,f=.5):t=np.arange(int(q*BAR)+400)%(BAR//4)/SR;return 1-f*np.exp(-t/.085)
def base(b,s,q,per=.40):
    P=lambda y:peda(y,s%4,s%4+q)
    poe(P(fx(E['drums'],LowpassFilter(6000))),b,.66);x=P(fx(H['bass'],LowpassFilter(700)));poe(x*duck(q,.65)[:x.shape[1]],b,.70);poe(P(al_(H['drums'],300)),b,.40)
    if per:poe(lado(P(al_(S_['drums'],700)),1,-9),b,per)
def sint(b,s,q,g=.92):x=peda(al_(E['other'],260),s,s+q);poe(x*duck(q,.35)[:x.shape[1]],b,g)
def guit(b,s,q,g=.95):poe(lado(peda(al_(R_['guitar'],190),s,s+q),-1,-7),b,g)
def pian(b,s,q,g=1.3):poe(lado(peda(al_(S_['piano'],260),s,s+q),1,-7),b,g)
base(8,0,1,0);sint(8,0,.5);guit(8.5,.5,.5)                      # sintetizador pergunta, guitarra responde
base(9,1,1);sint(9,1,.5);pian(9.5,2.5,.5)                       # sintetizador pergunta, piano do samba responde
base(10,0,1);guit(10,0,.5);pian(10.5,3.5,.5)                    # guitarra a esquerda, piano a direita
base(11,1,.5);sint(11,0,.5)
fim=peda(E['tudo'],0,.22)+peda(H['bass'],0,.22)*.5;fim=np.pad(fim,((0,0),(0,int(1.6*SR))));fim=fx(fim,Reverb(room_size=.7,wet_level=.22,dry_level=.8));poe(fim,11.5,.62)
mu=D[:,:N]
# nivel percebido igual em cada trecho (sem compressor)
c=np.ones(N);al=[(0,2),(2,3),(3,4),(4,5),(5,7),(7,8),(8,11.5)];tg=[-15.3,-16.3,-16.4,-16.5,-15.6,-15.0,-14.3];gs=[]
for (a,b),t in zip(al,tg):
    v=M.integrated_loudness(mu[:,T1+int(a*BAR):T1+int(b*BAR)].T);gs.append(10**((t-v)/20));c[T1+int(a*BAR):]=gs[-1]
from scipy.ndimage import uniform_filter1d as uf,maximum_filter1d as mf
c=uf(c,960);mu=mu*c
# cauda continua: a reverberacao do proprio remix so aparece quando a musica respira, para nunca abrir buraco
cau=fx(np.concatenate([mu,np.zeros((2,SR))],1).astype('f4'),HighpassFilter(170),LowpassFilter(5000),Reverb(room_size=.86,damping=.45,wet_level=1.,dry_level=0.,width=1.))[:,:N]
env=np.sqrt(uf((mu**2).mean(0),2400)+1e-12);ec=np.sqrt(uf((cau**2).mean(0),9600)+1e-12);alvo=10**(-29/20);fal=np.clip((alvo-env)/alvo,0,1);fal=uf(fal,2400);fim_=T1+int(11.5*BAR);fal[fim_:]=0;fal[:T1+2000]=0
mu=mu+cau*np.minimum(alvo/ec,6.)*fal;print('ganhos dB',np.round(20*np.log10(gs),1))
# barulhos reais por cima do hip-hop: mesma receita do teste
b=ab('mix.wav');x=np.zeros((2,N),'f4');x[:,:T1]=b[:,:T1];x+=mu
S={'alarme':ab('s/alarme_743963.mp3')[:,int(.75*SR):6*SR],'panela':ab('s/panela2_148992.mp3')[:,int(.535*SR):int(2.2*SR)],'mart':ab('s/martelo_386226.mp3')[:,:int(.4*SR)]}
for k in S:S[k]/=abs(S[k]).max()
def g_(y,f,gan,p,d):
    y=y[:,:int(d*SR)].copy();n=y.shape[1];q=n//2;y[:,-q:]*=np.linspace(1,0,q);y=y*np.array([[np.cos((p+1)*np.pi/4)],[np.sin((p+1)*np.pi/4)]])*1.3;i=f*2000;x[:,i:i+n]+=y*gan
for o in(0,48):
    for q in(0,24,30):g_(S['mart'],84+o+q,.15,.05,.22)
    for q in(12,36):g_(S['panela'],84+o+q,.055,-.3,.30)
    for i,q in enumerate((6,18,30,42)):g_(S['alarme'][:,int((.4+.31*i)*SR):],84+o+q,.035,-.35,.09)
cl=ab('s/fecha_2.mp3')[:,int(.24*SR):int(.5*SR)];cl/=abs(cl).max()
for q in(432,444,456,468):g_(cl,q,.20,0,.26)
x=fx(x,HighpassFilter(36),LowShelfFilter(75,-2.5,.7));fo=int(.6*SR);x[:,-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))
x*=10**((-15.2-M.integrated_loudness(x.T))/20)
p=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*2)).max(0)[::2][:N];q=np.minimum(1,10**(-2.6/20)/np.maximum(mf(p,480),1e-6));x*=uf(q,480)
print('LUFS %.1f'%M.integrated_loudness(x.T),'limitador %.1f dB (%.1f%% do tempo >1 dB)'%(-20*np.log10(q.min()),100*(q<.89).mean()),'pico %.1f'%(20*np.log10(abs(x).max())))
sf.write('remix2.wav',x.T,SR,subtype='PCM_24')
from scipy.signal import butter,sosfilt
h=sosfilt(butter(4,300,'high',fs=SR,output='sos'),x);db=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-6)
print('por tempo: esq/dir/>300Hz')
for bb in range(NB):print(bb,[(round(db(x[0,i:i+BAR//4])),round(db(x[1,i:i+BAR//4])),round(db(h.mean(0)[i:i+BAR//4]))) for i in range(T1+bb*BAR,T1+(bb+1)*BAR,BAR//4)])
print('limitador age em (compasso, dB):',sorted({(round((i/2000-84)/48,2),round(-20*np.log10(q[i:i+500].min()),1)) for i in range(0,N,500) if q[i:i+500].min()<.84}))
