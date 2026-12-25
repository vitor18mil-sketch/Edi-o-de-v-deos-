# remix da batida de hip-hop na grade do video: 150 bpm, compasso = 48 quadros = 1,6 s
# uso: remix.py <musica> <fase> <mapa de compassos> <saida>
import numpy as np,librosa,sys,pyloudnorm as pl
from pedalboard import *
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR=48000;BAR=1.6;BT=.4;N=int(28.8*SR);F=lambda f:f/30
nome,fase,mapa,saida=sys.argv[1],float(sys.argv[2]),[int(v) for v in sys.argv[3].split(',')],sys.argv[4]
def le(p):
    y,_=librosa.load(p,sr=SR,mono=False);return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
ABRE=float(sys.argv[5]);FECHA=float(sys.argv[6]);M=le(f's/{nome}.mp3');seco=np.zeros((2,N+SR*4));rev=np.zeros_like(seco);fx=np.zeros_like(seco)
fd=lambda y,a=.003,b=.004:y*np.concatenate([np.linspace(0,1,max(1,int(a*SR))),np.ones(max(0,y.shape[1]-int(a*SR)-int(b*SR))),np.linspace(1,0,max(1,int(b*SR)))])[:y.shape[1]]
def peg(bar,bt=0,n=4,extra=0):
    a=int((fase+bar*BAR+bt*BT-.004)*SR);return M[:,a:a+int((n*BT+extra)*SR)].copy()
def poe(y,t,g=0,envio=None,dst=None,a=.003,b=.006):
    y=fd(y,a,b)*10**(g/20);i=int(round(t*SR))-int(.004*SR)
    if i<0:y=y[:,-i:];i=0
    d=seco if dst is None else dst;j=min(d.shape[1]-i,y.shape[1]);d[:,i:i+j]+=y[:,:j]
    if envio is not None:rev[:,i:i+j]+=y[:,:j]*10**(envio/20)
pb=lambda y,*p:Pedalboard(list(p))(y.astype('f4'),SR).astype(float)
lp=lambda y,f:pb(y,LowpassFilter(f),LowpassFilter(f));hp=lambda y,f:pb(y,HighpassFilter(f),HighpassFilter(f))
def varre(y,f0,f1,tipo='low',exp=1.):
    """filtro que abre ou fecha aos poucos"""
    n=y.shape[1];o=np.zeros_like(y);bl=512;zi=None;from scipy.signal import sosfilt_zi
    for i in range(0,n,bl):
        f=f0*(f1/f0)**((i/n)**exp);s=butter(4,min(f,20000),tipo,output='sos',fs=SR)
        if zi is None:zi=np.stack([sosfilt_zi(s)*c for c in y[:,0]],1)
        o[:,i:i+bl],zi=sosfilt(s,y[:,i:i+bl],axis=1,zi=zi)
    return o
def fita(y,dur,sobe=False):
    """parada de fita: a rotacao cai ate zero (ou sobe a partir de zero)"""
    n=int(dur*SR);t=np.arange(n)/n;v=(1-t)**1.3 if not sobe else t**1.3;p=np.cumsum(v);p=np.minimum(p,y.shape[1]-2);k=p.astype(int);u=p-k;return (y[:,k]*(1-u)+y[:,k+1]*u)*(1 if sobe else np.sqrt(np.maximum(v,0))+.0)
def tom(y,st):
    r=2**(st/12);n=int(y.shape[1]/r);return np.stack([np.interp(np.arange(n)*r,np.arange(y.shape[1]),c) for c in y])
def gagueja(y,t,partes,g=0,st=None,env=None):
    """repete a primeira fatia em passos cada vez mais curtos (partes em batidas)"""
    p=t
    for i,b in enumerate(partes):
        z=y[:,:int(b*BT*SR)]
        if st:z=tom(y,st*i/len(partes))[:,:int(b*BT*SR)]
        poe(z,p,g+(-1.5 if i%2 else 0),env,b=min(.012,b*BT*.25));p+=b*BT
B=lambda i,*a,**k:peg(mapa[i],*a,**k)
T=lambda c,b=0:c*BAR+b*BT
# c0: a batida vem de longe, abafada; puxada para tras ate o golpe
poe(varre(peg(mapa[0]-1),900,3200,exp=2),T(0),ABRE,-14)
r=peg(mapa[1],0,1.5)[:,::-1];poe(hp(r,200)*np.linspace(0,1,r.shape[1])**2.2,T(1)-r.shape[1]/SR,-5,-12)
# c1-2: entra inteira; gagueja no fim
poe(B(1),T(1),0,-26);poe(B(2,0,3),T(2),0,-24);gagueja(B(2,2,1),T(2,3),[.5,.25,.25]);
# c3: golpe, tudo abre em reverb e o grave some
poe(peg(mapa[1],0,1),T(3),1,2);poe(hp(varre(B(3,1,3),1500,700),220),T(3,1),-9,-5)
# c4: volta crescendo, o filtro abre, caixa acelera
poe(varre(hp(B(4),160),700,7000,exp=1.6),T(4),-6,-12);gagueja(hp(B(4,1,1),180),T(4,2),[.5]*2+[.25]*2+[.125]*4,-7,7,-14)
# c5: queda: a batida anda para tras e some antes do golpe
r=B(5)[:,::-1];r=varre(r,7000,500);poe(hp(r,120)*np.linspace(1,.25,r.shape[1]),T(5),-8,-6)
# c6-7: volta de uma vez
poe(B(6),T(6),.8,-26);poe(B(7,0,3),T(7),.6,-24);gagueja(B(7,0,1),T(7,3),[.25,.25,.125,.125,.125,.125],0,9)
# c8: fogo; no giro a fita para, volta ao contrario
poe(B(8,0,4),T(8),.8,-24,b=.03)
z=fita(B(9,0,3),.42);poe(z,F(430),.5,-8);r=B(9,0,1.3)[:,::-1];poe(lp(tom(r,-5),2600)*np.linspace(.4,1,tom(r,-5).shape[1]),F(441),-4,-8)
# c9 meio-c10: debaixo da agua, abafada, abrindo ate a onda
u=np.concatenate([B(9,2,2),B(10)],1);w=varre(u,330,9000,exp=2.6);cho=pb(w,Chorus(rate_hz=.8,depth=.35,mix=.45));poe(cho,T(9,2),-1.5,-9)
# c11: onda, inteira; a fita para e o tempo para
poe(B(11,0,2.9),T(11),.8,-22);z=fita(B(11,2.9,2),.62);poe(z,T(11,2.9),.8,-3)
# c12-13: quase silencio: so a melodia, longe, com muito reverb; a caixa volta acelerando
poe(hp(lp(np.concatenate([peg(mapa[12]),peg(mapa[13])],1),2600),260),T(12,.5),-13,-6)
s=hp(peg(mapa[14],1,1),200);gagueja(s,T(13,1),[.5]*2+[.25]*4+[.125]*8,-9,12,-12)
# c14-15: a volta mais forte; picotada no segundo compasso; sugada no fim
poe(B(14),T(14),1.2,-24);poe(B(15,0,1),T(15),1.2,-22);gagueja(B(15,0,1),T(15,1),[.25,.25,.5],1.2);poe(B(15,2,.6),T(15,2),1.2,0)
r=B(15,2,2)[:,::-1];poe(hp(varre(r,5000,600),150)*np.linspace(1,.2,r.shape[1]),T(15,2),-7,-5)
# c16-17: golpe da marca, cauda longa, batida de longe que emenda no c0
poe(peg(mapa[16],0,1),T(16),.5,1);poe(varre(peg(mapa[0]-2),700,420),T(16,1)-BT,-7,-12,a=.3);poe(varre(peg(mapa[0]-2),2600,1500),T(17),FECHA,-12)
seco=pb(seco,LowShelfFilter(70,-2.5),PeakFilter(2600,2.2,.8),HighShelfFilter(7500,2))
rv=pb(hp(rev,190),Reverb(room_size=.93,damping=.35,wet_level=1.,dry_level=0.,width=1.))
rv=rv*.62
# ---------- efeitos: um por transformacao, pico no quadro exato
def pic(y):return int(librosa.feature.rms(y=y.mean(0),frame_length=256,hop_length=64)[0].argmax()*64)
def ef(n,f,db,dur=None,sai=.15,ini=0,st=0,lpf=None,al=True,ent=.004):
    y=le(f's/{n}.mp3');y=tom(y,st) if st else y
    if lpf:y=lp(y,lpf)
    y=hp(y,45);a=F(f)-(pic(y)/SR if al else 0);
    if dur:y=y[:,:int(dur*SR)]
    y=y/abs(y).max()*10**(db/20);poe(y,a+.004,0,None,fx,a=ent,b=sai)
for f,s_ in((0,0),(12,-2),(24,0),(36,-2)):ef('tique_2',f+.3*(f==0),-13,st=s_)
ef('sobe_3',47.5,-12,sai=.01)
ef('final2_1',48,-13,1.2,.8);ef('final2_1',144,-8,2.2,1.6);ef('bate_3',144,-3.5,1.4,.9)
ef('queda_1',266,-9,sai=.5,ent=.5)
ef('dobra_1',300,-1.5,sai=.6);ef('final2_1',300,-14,.9,.6)
ef('fogo_1',385,-6,sai=.7);ef('bate_3',384,-4,.8,.5);ef('final2_1',384,-13,.8,.6)
ef('agua_3',457,-7,sai=.5)
ef('onda_1',528,-10,sai=.9,ent=.2)
ef('gira_3',690,-9,sai=.4,ent=.15)
ef('final2_1',706,-10,1.6,1.1)
ef('logo_3',770,-7,sai=.9)
duck=np.ones(seco.shape[1])
for f in(144,384):i=int(F(f)*SR);k=int(.085*SR);duck[i-k:i-200]=.12          # respiro antes do golpe
for f,p in((144,.75),(300,.55),(385,.75),(706,.7),(770,.7)):
    i=int(F(f)*SR);k=int(.35*SR);duck[i:i+k]=np.minimum(duck[i:i+k],p+(1-p)*np.linspace(0,1,k)**1.5)
x=(seco*duck+rv+fx);c=x[:,N:N+SR*2];x=x[:,:N].copy();k=min(c.shape[1],N);x[:,:k]+=c[:,:k]*np.linspace(1,0,k)**2          # cauda entra no comeco: emenda
x=pb(x,HighpassFilter(28),Compressor(-14,1.8,12,140));me=pl.Meter(SR);g=0.;teto=10**(-2.0/20)
for _ in range(10):
    y=x*10**(g/20);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(y).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(y*k,-teto,teto);g+=-14-me.integrated_loudness(z.T)
wavfile.write(saida,SR,(z.T*32767).astype(np.int16));rm=lambda a:int(20*np.log10(np.sqrt((a**2).mean())+1e-7));HP=butter(4,300,'high',output='sos',fs=SR);h=sosfilt(HP,z)
print(saida,'LUFS %.1f pico %.1f LRA'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())));print('  compasso',[rm(z[:,int(i*1.6*SR):int((i+1)*1.6*SR)]) for i in range(18)]);print('  >300 Hz ',[rm(h[:,int(i*1.6*SR):int((i+1)*1.6*SR)]) for i in range(18)])
