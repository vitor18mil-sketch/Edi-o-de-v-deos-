# remix: 4 estilos no mesmo tom (re menor) e velocidade; lado esquerdo/direito; 12 compassos a partir do quadro 84
import numpy as np,librosa,soundfile as sf,pyloudnorm as pl,os
from pedalboard import *
SR=48000;BAR=2*SR;T1=84*2000;NB=12;N=T1+NB*BAR;ON=.0485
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
def lado(y,p,ou=-15):
    """p=-1 esquerda, 1 direita: o lado forte leva a soma, o outro fica baixo; grave no meio"""
    lo=fx(y,LowpassFilter(130),LowpassFilter(130));hi=y-lo;m=hi.mean(0)*1.25;f=10**(ou/20);L,R=(1,f) if p<0 else (f,1);return np.stack([m*L,m*R]).astype('f4')+lo.mean(0)*.95
H,R_,S_,E=ST['hip'],ST['rock'],ST['samba'],ST['eletro']
Z=lambda k,ps:sum(k[p] for p in ps if p in k)
# 0-1 hip-hop; a virada recebe a palheta do rock vindo da esquerda
poe(peda(H['tudo'],0,2),0);poe(lado(peda(R_['guitar']+R_['drums'],1.75,2),-1),1.75,.75)
poe(peda(fx(S_['drums'],HighpassFilter(2500)),0,1.75),0,.22)
# 2 rock so na esquerda, 3 samba so na direita
poe(lado(peda(R_['tudo'],0,1),-1),2,1.02);poe(lado(peda(S_['tudo'],0,1),1),3,1.0)
# 4 conversa: um tempo de cada lado, e no fim os dois; a base do hip-hop segura
poe(peda(H['drums']+H['bass'],2,3),4,.62)
for i,(k,p) in enumerate(((R_,-1),(S_,1),(R_,-1),(S_,1))):poe(lado(peda(Z(k,('guitar','drums','piano')),1+i/4,1+(i+1)/4),p),4+i/4,.95)
for a,(k,p) in((4.875,(R_,-1)),):poe(lado(peda(Z(k,('guitar','drums')),1.875,2),p),a,.7)
# 5-6 eletronica: abre aos poucos, bumbo inteiro
e=peda(E['tudo'],0,2);n=e.shape[1];lo=fx(e,LowpassFilter(160),LowpassFilter(160));hi=e-lo;o=np.zeros_like(hi);bl=1200
fil=Pedalboard([LowpassFilter(900)])
for i in range(0,n,bl):t=min(1,i/n*1.15);fil[0].cutoff_frequency_hz=1100*(15)**t;o[:,i:i+bl]=fil(hi[:,i:i+bl],SR,reset=(i==0))
poe(o*np.linspace(1.0,1.0,n)+lo,5,1.0)
# 7 cada encaixe traz um estilo
poe(peda(E['tudo'],2,3),7,.80);poe(peda(H['drums']+H['bass'],2.0,2.75),7.25,.42);poe(lado(peda(R_['guitar'],2.25,2.75),-1,-10),7.5,.75);poe(lado(peda(Z(S_,('drums','guitar')),2.75,3),1,-10),7.75,.85);poe(lado(peda(R_['drums'],3.75,4),-1,-6),7.75,.45)
# 8-11 remix
def remix(b,s,q,g=1.):
    k=fx(E['drums'],LowpassFilter(5000));hd=fx(H['drums'],HighpassFilter(170));sd=fx(S_['drums'],HighpassFilter(260));bs=H['bass']
    t=np.arange(int((q)*BAR)+400)%(BAR//4)/SR;du=1-.55*np.exp(-t/.09)
    P=lambda y,o=0:peda(y,(s+o)%4,(s+o)%4+q)
    poe(P(k),b,.62*g);poe(P(hd),b,.55*g);poe(lado(P(sd),1,-7),b,.62*g);x=P(bs);poe(x*du[:x.shape[1]],b,.72*g)
    poe(lado(P(R_['guitar']),-1,-9),b,.95*g);poe(lado(P(Z(S_,('guitar','piano'))),1,-9),b,.85*g);x=P(E['other']);poe(x*du[:x.shape[1]],b,.80*g)
remix(8,0,1);remix(9,1,1);remix(10,0,1);remix(11,1,.5)
fim=sum((peda(ST[k][p],0,.22) for k,p in(('eletro','other'),('rock','guitar'),('hip','bass'),('eletro','drums'),('hip','drums'))));fim=np.pad(fim,((0,0),(0,int(1.6*SR))));fim=fx(fim,Reverb(room_size=.75,wet_level=.28,dry_level=.8));poe(fim,11.5,.40)
mu=D[:,:N]
# nivel percebido igual em cada trecho (sem compressor)
c=np.ones(N);al=[(0,2),(2,3),(3,4),(4,5),(5,7),(7,8),(8,11.5)];tg=[-15.3,-15.3,-15.3,-15.3,-15.6,-15.0,-14.3];gs=[]
for (a,b),t in zip(al,tg):
    v=M.integrated_loudness(mu[:,T1+int(a*BAR):T1+int(b*BAR)].T);gs.append(10**((t-v)/20));c[T1+int(a*BAR):]=gs[-1]
from scipy.ndimage import uniform_filter1d as uf,maximum_filter1d as mf
c=uf(c,960);mu=mu*c;print('ganhos dB',np.round(20*np.log10(gs),1))
# barulhos reais por cima do hip-hop: mesma receita do teste
b=ab('mix.wav');x=np.zeros((2,N),'f4');x[:,:T1]=b[:,:T1];x+=mu
S={'alarme':ab('s/alarme_743963.mp3')[:,int(.75*SR):6*SR],'panela':ab('s/panela2_148992.mp3')[:,int(.535*SR):int(2.2*SR)],'mart':ab('s/martelo_386226.mp3')[:,:int(.4*SR)]}
for k in S:S[k]/=abs(S[k]).max()
def g_(y,f,gan,p,d):
    y=y[:,:int(d*SR)].copy();n=y.shape[1];q=n//2;y[:,-q:]*=np.linspace(1,0,q);y=y*np.array([[np.cos((p+1)*np.pi/4)],[np.sin((p+1)*np.pi/4)]])*1.3;i=f*2000;x[:,i:i+n]+=y*gan
for o in(0,48):
    for q in(0,24,30):g_(S['mart'],84+o+q,.15,.05,.22)
    for q in(12,36):g_(S['panela'],84+o+q,.10,-.3,.42)
    for i,q in enumerate((6,18,30,42)):g_(S['alarme'][:,int((.4+.31*i)*SR):],84+o+q,.09,-.35,.11)
cl=ab('s/fecha_2.mp3')[:,int(.24*SR):int(.5*SR)];cl/=abs(cl).max()
for q in(432,444,456,468):g_(cl,q,.30,0,.26)
x=fx(x,HighpassFilter(36),LowShelfFilter(75,-2.5,.7));fo=int(.35*SR);x[:,-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))
x*=10**((-15.2-M.integrated_loudness(x.T))/20)
p=abs(librosa.resample(x,orig_sr=SR,target_sr=SR*2)).max(0)[::2][:N];q=np.minimum(1,10**(-2.6/20)/np.maximum(mf(p,480),1e-6));x*=uf(q,480)
print('LUFS %.1f'%M.integrated_loudness(x.T),'limitador %.1f dB (%.1f%% do tempo >1 dB)'%(-20*np.log10(q.min()),100*(q<.89).mean()),'pico %.1f'%(20*np.log10(abs(x).max())))
sf.write('remix.wav',x.T,SR,subtype='PCM_24')
from scipy.signal import butter,sosfilt
h=sosfilt(butter(4,300,'high',fs=SR,output='sos'),x);db=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-6)
print('por tempo: esq/dir/>300Hz')
for bb in range(NB):print(bb,[(round(db(x[0,i:i+BAR//4])),round(db(x[1,i:i+BAR//4])),round(db(h.mean(0)[i:i+BAR//4]))) for i in range(T1+bb*BAR,T1+(bb+1)*BAR,BAR//4)])
