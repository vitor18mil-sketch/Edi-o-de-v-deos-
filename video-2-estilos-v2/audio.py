import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
sr=44100;D=27.;N=int(D*sr);rng=np.random.default_rng(3)
def load(f):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
flt=lambda x,f,t,o=2:sosfilt(butter(o,f,t,fs=sr,output="sos"),x,axis=0)
db=lambda d:10**(d/20)
def put(b,x,t,g=1.):
    i=int(round(t*sr));x=x if x.ndim==2 else np.stack([x,x],1);j=max(0,-i);i=max(0,i);x=x[j:j+N-i];b[i:i+len(x)]+=x*g
def fade(x,a=.004,b=.01):
    x=x.copy();n,m=int(a*sr),int(b*sr);x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
# --- música: cada capítulo muda de gênero, no mesmo andamento (120 BPM)
X={k:load(f"../video-2-estilos/audio/{k}.mp3") for k in "VPEQC"}
def onset(x):
    m=x.mean(1);h=220;n=(len(m)-1024)//h;w=np.lib.stride_tricks.sliding_window_view(m,1024)[::h][:n]*np.hanning(1024)
    return np.maximum(np.diff(np.log1p(np.abs(np.fft.rfft(w))[:,:200]),axis=0),0).sum(1),(np.arange(n-1)*h+h+512)/sr
def fit(X,s,d,nome):
    best=(-1,0)
    for o in np.arange(-.12,.121,.004):
        a=max(0,s+o);e,t=onset(X[int(a*sr):int((a+d)*sr)]);p=((t-(a-s-o)+.25)%.5)-.25;v=(e*np.exp(-(p/.022)**2)).sum()/e.sum();best=max(best,(v,o))
    print(nome,"ajuste %.0f ms"%(best[1]*1000));return max(0,s+best[1])
rms=lambda x:np.sqrt((x**2).mean());mus=np.zeros((N,2))
def seg(k,s,d,t,alvo,tail=.12):
    x=X[k];a=fit(x,s,min(d,6),k);y=x[int(a*sr):int((a+d+tail)*sr)];y=y*alvo/rms(y[:int(5*sr)]);put(mus,fade(y,.003,tail),t);return a

seg("V",0,5.5,0,.16,.35);seg("E",0,4,5.5,.115,.5);seg("C",0,4,9.5,.135,.3);seg("Q",0,3.75,13.5,.16,.02);seg("P",0,3.5,17.5,.12,.2);seg("V",10,5.95,21,.15,.05)
# --- efeitos sintetizados
T=lambda d:np.arange(int(d*sr))/sr
nz=lambda d:rng.standard_normal(int(d*sr))
def click():t=T(.05);return (np.sin(2*np.pi*2600*t)*np.exp(-t*220)+.6*nz(.05)*np.exp(-t*500)+.7*np.sin(2*np.pi*240*t)*np.exp(-t*90))*.5
def pop(f=420):t=T(.13);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*30))/30))*np.exp(-t*32)*np.minimum(1,t*900)*.6
def sweep(d,f0,f1,pk=.6,q=.6):
    x=nz(d+.1);n=int(d*sr);o=np.zeros((n,2));K=1024;w=np.hanning(K)
    for k in range(0,n-K,K//4):
        p=k/n;fc=f0*(f1/f0)**p;S=np.fft.rfft(x[k:k+K]*w);f=np.fft.rfftfreq(K,1/sr)+1;S*=np.exp(-(np.log(f/fc)/q)**2);y=np.fft.irfft(S)*w
        e=(p/pk)**2 if p<pk else ((1-p)/(1-pk))**1.6;pan=.5+.35*np.sin((p-.5)*np.pi);o[k:k+K]+=np.stack([y*np.sqrt(1-pan),y*np.sqrt(pan)],1)*e
    return o/np.abs(o).max()*.6
def boom(d=1.4,f=46):t=T(d);return np.tanh(1.6*np.sin(2*np.pi*(f*t+70*(1-np.exp(-t*22))/22))*np.exp(-t*3.2/d*1.4))*.8+flt(nz(d),1800,"low")*np.exp(-t*16)*.35
def riser(d):t=T(d);p=t/d;s=sweep(d,300,7000,.97,.5);to=np.sin(2*np.pi*np.cumsum(110*2**(2*p))/sr)*p**2*.18;return s+np.stack([to,to],1)
def shut():return np.concatenate([click()[:int(.03*sr)],np.zeros(int(.02*sr)),click()*.7])
def bell(f):t=T(1.6);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.5+k*1.6))/k for k in(1,2.76,5.4))*.16
def coin():t=T(.38);f=np.where(t<.07,988,1319);return np.sign(np.sin(2*np.pi*np.cumsum(f)/sr))*np.exp(-t*9)*.22
def blip(f,d=.05):t=T(d);return np.sign(np.sin(2*np.pi*f*t))*np.exp(-t*26)*.2
def pulo(f0=260,f1=820,d=.2):t=T(d);return np.sign(np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/sr))*(1-t/d)*.16
def passo():return flt(nz(.09),900,"low")*np.exp(-T(.09)*60)*.8+click()[:int(.05*sr)].mean()*0
def soco():t=T(.35);return np.tanh(3*np.sin(2*np.pi*(150*t*np.exp(-t*6)))*np.exp(-t*12))*.7+flt(nz(.35),np.array([500,5000]),"band")*np.exp(-t*26)*.8
fx=np.zeros((N,2));W=lambda t,d=.45,a=300,b=4500,g=.5,pk=.65:put(fx,sweep(d,a,b,pk),t-d*pk,g)

def F(n,a=0,d=None,g=1.,fi=.004,fo=.02):
    x=load(f"som/fs/{n}.mp3");x=x[int(a*sr):int((a+d)*sr) if d else None];return fade(x/np.abs(x).max()*g,fi,fo)
def pan(x,a,b):p=np.linspace(a,b,len(x));return np.stack([x[:,0]*np.cos(p*np.pi/2),x[:,1]*np.sin(p*np.pi/2)],1)*1.35
# gancho: um clique por produto, sem estridência
put(fx,boom(.8,50),0,.9)
for i in range(1,6):put(fx,shut(),i*.25,.8);put(fx,pop(300+i*45),i*.25,.35)
W(1.5,.4,300,4000,.35,.93)
# carro entra, empurra o titulo, freia
W(1.75,.75,140,1500,.7,.35);put(fx,soco(),1.6,.55);put(fx,F("freio",.1,.9),1.62,.8);put(fx,boom(.4,64),2.2,.4)
# espuma e jato: gravacoes reais
for k,t in enumerate((2.32,2.62,2.86)):put(fx,F("bolhas",0,.68),t,.8+.15*k)
j=F("jato",0,1.3,1,.05,.3);put(fx,pan(j,.12,.9),3.1,1.15)
W(4.35,.5,900,6000,.25,.3);put(fx,boom(.5,56),3.62,.35)
put(fx,pop(380),3.97,.8);put(fx,click(),3.97,.5);put(fx,bell(1318),4.2,.35);put(fx,bell(1760),4.32,.35)
# aquarela
W(5.75,.9,300,2600,.35,.5);put(fx,bell(1568),6.05,.3);put(fx,bell(2093),6.6,.28);put(fx,bell(1760),7.0,.22);put(fx,pop(300),7.55,.35)
# atravessa o anel
W(9.58,.75,200,6000,.8,.9);put(fx,boom(1.8,38),9.6,.85);put(fx,F("vidro",.18,.8),9.75,.55)
W(10.6,1.0,150,1000,.2,.5);put(fx,bell(988),10.55,.3);put(fx,pop(360),11.27,.7);put(fx,click(),11.27,.4)
# quadrinho: papel rasga, socos secos
put(fx,F("rasgo",0,.36),13.2,1.1);put(fx,soco(),13.5,.9);put(fx,boom(.6,52),13.5,.7)
put(fx,F("soco1"),13.75,.5);put(fx,F("rasgo",.72,.5),14.42,.5);put(fx,soco(),14.5,.55)
for i in range(3):put(fx,F("soco2"),14.75+i*.25,.36+.05*i);put(fx,boom(.2,80),14.75+i*.25,.35)
put(fx,F("soco1"),15.5,.75);put(fx,boom(.6,50),15.5,.7);put(fx,soco(),16.0,.8);put(fx,F("soco1"),16.25,.5);put(fx,F("soco2"),16.5,.6);put(fx,pop(330),16.5,.6)
# defeito digital curto e loja de pixel
for i in range(6):put(fx,blip([520,390,300,220,330,520][i],.075),17.25+i/12,.75)
for i in range(15):put(fx,blip(620+40*(i%4)),17.62+i/15,.5)
put(fx,pulo(700,300,.3),18.4,.4);put(fx,soco(),18.73,.3);put(fx,coin(),18.75,.7);put(fx,coin(),19.2,.55)
for i in range(9):put(fx,blip(520),19.42+i/14,.5)
# resumo
W(21.3,.6,3500,350,.45,.4)
for i in range(4):put(fx,pop(340+i*60),21.22+i*.08,.5)
put(fx,pop(260),21.4,.6);put(fx,pop(300),21.6,.6)
for i in range(5):put(fx,pop(420+i*55),22+i*.25,.6);put(fx,click(),22+i*.25,.5)
# entra no celular
W(24.1,.75,250,5000,.7,.6);put(fx,boom(1.4,42),24.15,.85);put(fx,pop(300),24.3,.5);put(fx,bell(988),24.55,.35);put(fx,bell(1318),24.6,.3)
put(fx,sweep(.2,900,3500,.7),24.78,.25);put(fx,pop(560),24.96,.9);put(fx,bell(1568),24.98,.3);put(fx,pop(400),25.5,.45)
du=np.zeros(N)
for t,d in((0,.3),(2.3,.8),(3.1,1.25),(9.4,.5),(13.2,.5),(24.0,.4)):du[int(t*sr):int((t+d)*sr)]=1
k=np.ones(int(.1*sr))/int(.1*sr);du=np.convolve(du,k,"same")
mix=mus*(1-.42*du[:,None])*.95+fx*.42;n=int(.35*sr);mix[-n:]*=np.linspace(1,0,n)[:,None]**.7
np.tanh(mix*.9,out=mix)
import wave,re
def w(f,x):
    with wave.open(f,"wb") as o:o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((x.clip(-1,1)*32767).astype("<i2").tobytes())
w("som/mix.wav",mix/np.abs(mix).max()*.9);w("som/musica.wav",mus/np.abs(mus).max()*.8)
def lufs(f):
    r=subprocess.run(["ffmpeg","-nostats","-i",f,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;return float(r[r.rindex("I:")+2:].split()[0])
g=-14-lufs("som/mix.wav")
for _ in range(4):
    subprocess.run(["ffmpeg","-v","error","-y","-i","som/mix.wav","-af",f"volume={g}dB,aresample=192000,alimiter=limit=0.76:level=false:attack=4:release=80,aresample=48000","som/final.wav"],check=True);g+=-14-lufs("som/final.wav")
print("LUFS",lufs("som/final.wav"));print(subprocess.run("ffmpeg -i som/final.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E 'I:|Peak:|LRA:'",shell=True,capture_output=True,text=True).stdout)
x=load("som/final.wav");e=[20*np.log10(rms(x[i:i+sr//4])+1e-6) for i in range(0,N-100,sr//4)]
print("nivel a cada 0,25 s:"," ".join("%d"%v for v in e))
for n,y in(("musica",mus*.95),("efeitos",fx*.42)):print(n," ".join("%d"%(20*np.log10(rms(y[i:i+sr//2])+1e-6)) for i in range(0,N-100,sr//2)))
d=np.abs(np.diff(x.mean(1)));print("maior salto entre amostras",d.max().round(2),"em",round(d.argmax()/sr,2))

for n,y in(("musica",mus),("efeitos",fx*.42)):q=np.abs(np.diff(y.mean(1)));print(n,"salto",q.max().round(2),round(q.argmax()/sr,2),"| top:",sorted(set(np.round(np.argsort(q)[-300:]/sr,1)))[:12])
m=mus.mean(1);i=int(25.76*sr);q=np.abs(np.diff(m));print("batidas parecidas:",[round(float(q[int((25.76-b)*sr)-3000:int((25.76-b)*sr)+3000].max()),2) for b in(0,1,2,3,4)])
