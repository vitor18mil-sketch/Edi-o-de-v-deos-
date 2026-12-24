# mixagem do salão narrado: música remontada em batidas de 0,5 s, voz na frente e só o secador, na cena em que ele aparece
from mesa import *
import sys;sys.path.insert(0,'../sc')
from voz_mapa import VOZ
D=36.5;N=int(D*SR);m=le('m/t0.mp3');ph,q=.04,60/119.95;c=int(.01*SR);out=np.zeros((2,N+SR))
def tr(b0,b1):
    L=int((b1-b0)*.5*SR);i=(ph+b0*q)*SR+np.arange(-c,L+c)*(q/.5);return np.stack([np.interp(i,np.arange(m.shape[1]),x,left=0) for x in m])
for b0,b1,d in((30,32,0),(0,32,2),(28,32,34),(32,48,38),(40,44,54),(48,76,58)):       # trechos da música (batidas) → batida no vídeo
    x=tr(b0,b1);x[:,:2*c]*=np.linspace(0,1,2*c);x[:,-2*c:]*=np.linspace(1,0,2*c);i=int(d*.5*SR)-c;j=max(0,-i);x=x[:,j:];i=max(0,i);x=x[:,:out.shape[1]-i];out[:,i:i+x.shape[1]]+=x
out[:,:c]=tr(30,31)[:,c:2*c]
mus=Pedalboard([Compressor(-22,1.8,15,220)])(EQ(out[:,:N],-1.5,2.5).astype('f4'),SR).astype(float);mus[:,:int(3.5*SR)]*=10**(-1.5/20)
voz,_=librosa.load('../sc/vz/bianca-v4.mp3',sr=SR,mono=True);V=np.zeros(N)
e10=np.array([20*np.log10(np.sqrt((voz[k*480:k*480+480]**2).mean())+1e-7) for k in range(len(voz)//480)]);cor=[0.]      # nível a cada 10 ms
for n in range(len(VOZ)-1):
    a,z=int((VOZ[n][1]-.15)*100),int((VOZ[n+1][0]+.25)*100);s_=uniform_filter1d(e10[a:z],5);k=a+int(s_.argmin());cor.append(k/100+.005)
    q=np.where(e10[k:]>-42)[0][0]+k;print('corte %.2f s, nível %.0f dB | fala real começa %.2f, no texto %.2f'%(cor[-1],e10[k],q/100,VOZ[n+1][0]))
cor.append(len(voz)/SR)
for n,(a,z,f) in enumerate(VOZ):
    y=voz[int(cor[n]*SR):int(cor[n+1]*SR)].copy();h=int(.010*SR);y[:h]*=np.linspace(0,1,h);y[-h:]*=np.linspace(1,0,h);i=int((f/30+1+cor[n]-a)*SR);j=max(0,-i);V[max(i,0):i+len(y)]+=y[j:][:N-max(i,0)]
V=Pedalboard([HighpassFilter(80),PeakFilter(260,-1.5,.9),PeakFilter(3400,1.8,.8),Compressor(-20,2.2,6,120)])(V[None].astype('f4'),SR)[0].astype(float);V*=10**((-16-me.integrated_loudness(V))/20)
M=Mesa(D,mus,-16.5)
e=np.sqrt(np.maximum(0,uniform_filter1d(V**2,int(.05*SR))));env=np.clip(e[::48]/.045,0,1);g=0.;o=[]
for i in range(len(env)):
    v=max(env[i:i+90]);g=g+(v-g)/(35 if v>g else 330);o.append(g)
du=np.interp(np.arange(N),np.arange(len(o))*48,o);M.mus*=10**(-6.5*du/20)
M.p('fs_secador',702/30,acima=-5,al='x',ini=4,dur=1.45,ent=.12,sai=.35,hp=160)
fx=M.fx[:,:N]*10**(-2*du/20);h=int(.6*SR);M.mus[:,-h:]*=np.linspace(1,0,h)**1.2
x0=Pedalboard([HighpassFilter(28),Compressor(-13,1.5,15,150)])((M.mus+fx).astype('f4'),SR).astype(float)+V;g=0.;teto=10**(-4.3/20)
for _ in range(9):
    x=x0*10**(g/20);L=int(.004*SR);k=np.minimum(1,teto/np.maximum(abs(x).max(0),1e-9));k=uniform_filter1d(minimum_filter1d(k,2*L+1),L);z=np.clip(x*k,-teto,teto);g+=-14-me.integrated_loudness(z.T)
wavfile.write('../sc/final2.wav',SR,(z.T*32767).astype(np.int16));print('LUFS %.2f pico %.2f'%(me.integrated_loudness(z.T),20*np.log10(abs(z).max())))
fala=du>.8;r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);print('voz sobre o resto na fala: %.1f dB | no celular %.1f dB'%(r(V[fala])-r((M.mus+fx)[:,fala]),r(sosfilt(HP3,V)[fala])-r(sosfilt(HP3,(M.mus+fx).mean(0))[fala])))
u=SR//2;print('volume a cada 0,5 s:',[int(round(r(z[:,i*u:(i+1)*u]))) for i in range(N//u)]);print('só música:',[int(round(r(M.mus[:,i*u:(i+1)*u]))) for i in range(N//u)])
