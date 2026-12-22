import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
sr=44100;D=37.;N=int(D*sr);rng=np.random.default_rng(3)
def load(f):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
flt=lambda x,f,t,o=2:sosfilt(butter(o,f,t,fs=sr,output="sos"),x,axis=0)
db=lambda d:10**(d/20)
def put(b,x,t,g=1.):
    i=int(round(t*sr));x=x if x.ndim==2 else np.stack([x,x],1);j=max(0,-i);i=max(0,i);x=x[j:j+N-i];b[i:i+len(x)]+=x*g
def fade(x,a=.004,b=.01):
    x=x.copy();n,m=int(a*sr),int(b*sr);x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
# --- música: cada trecho alinhado à grade de 0,5 s
A,B,C=[load(f"audio/{k}.mp3") for k in("A2","B1","C1")]
def onset(x):
    m=x.mean(1);h=220;n=(len(m)-1024)//h;w=np.lib.stride_tricks.sliding_window_view(m,1024)[::h][:n]*np.hanning(1024)
    return np.maximum(np.diff(np.log1p(np.abs(np.fft.rfft(w))[:,:200]),axis=0),0).sum(1),(np.arange(n-1)*h+h+512)/sr
def fit(X,s,d,nome):
    best=(-1,0)
    for o in np.arange(-.12,.121,.004):
        a=max(0,s+o);e,t=onset(X[int(a*sr):int((a+d)*sr)]);p=((t-(a-s-o)+.25)%.5)-.25;v=(e*np.exp(-(p/.022)**2)).sum()/e.sum();best=max(best,(v,o))
    print(nome,"ajuste %.0f ms"%(best[1]*1000));return max(0,s+best[1])
def seg(X,s,d,t,g,nome,tail=.02):
    a=fit(X,s,min(d,4),nome);put(mus,fade(X[int(a*sr):int((a+d+tail)*sr)],.003,tail+.01)*g,t)
rms=lambda x:np.sqrt((x**2).mean());gA,gB,gC=[.16/rms(x[sr//2:4*sr]) for x in(A,B,C)];gB*=.72;gC*=.95
mus=np.zeros((N,2))
i=fit(A,16,2,"hook");h=flt(flt(A[int(i*sr):int((i+2)*sr)],260,"low",4),40,"high");put(mus,fade(h)*gA*.9,0)
seg(A,0,13,2,gA,"drop",.05);seg(B,0,4,15,gB,"editorial",.25);seg(A,16,4,19,gA,"antes/depois");seg(C,0,4,23,gC,"cinema",.2);seg(A,8,4,27,gA,"servicos")
i=fit(A,20,2,"fecho");x=A[int(i*sr):int((i+2)*sr)];x=flt(x,np.array([60,900]),"band");x*=np.linspace(.25,1,len(x))[:,None];put(mus,fade(x)*gA*1.1,31.5)
tail=C[int(5.0*sr):int(9.6*sr)];tail=tail/np.abs(tail).max();put(mus,fade(tail,.004,.8)*.42,33.5)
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
fx=np.zeros((N,2));W=lambda t,d=.45,a=300,b=4500,g=.5,pk=.65:put(fx,sweep(d,a,b,pk),t-d*pk,g)
for t in(0.01,.25,.5,1.0):put(fx,click(),t,.8);put(fx,boom(.5,60),t,.34 if t!=.5 else .75)
put(fx,riser(1.0),1.0,.42);W(2.08,.7,250,6000,.7);put(fx,boom(1.6),2.0,.7)
put(fx,click(),2.55,.6);W(2.85,.5,300,2500,.35);put(fx,click(),3.1,.6)
for i in range(12):put(fx,pop(500+i*35),4.35+i*.045+(.06 if i>4 else 0),.2)
W(4.9,.35,800,6000,.25);W(5.95,.6,200,5000,.65);put(fx,boom(.7,55),6.05,.5)
put(fx,pop(260),6.12,.8);W(6.6,.4,500,3000,.35)
for i in range(13):put(fx,pop(600+rng.integers(0,400)),6.72+i*.022,.13)
put(fx,shut(),7.1,.5);W(7.25,.35,500,5000,.3);W(7.6,.45,300,3500,.4);put(fx,pop(300),7.85,.6);put(fx,click(),7.98,1.0);put(fx,pop(200),8.05,.9);W(8.15,.5,300,6000,.45)
put(fx,pop(380),8.45,.7);put(fx,bell(1320),8.5,.5);put(fx,pop(520),8.75,.7);put(fx,bell(1760),8.75,.5);W(9.75,.6,3500,250,.5,.75)
for t in(10,10.5,11,11.5,12,12.35,12.75,13.5,14,14.5):put(fx,shut(),t,.5)
W(9.86,.3,500,5000,.3);W(12.6,.35,400,5000,.4);put(fx,boom(1.2,42),13.0,1.0);W(13.0,.4,300,7000,.6,.8);W(13.65,.45,3000,400,.35)
W(15.3,1.1,250,1800,.32,.45);[put(fx,bell(f),t,.55) for f,t in((1318,15.5),(1568,16.6),(1760,17.65),(2093,18.1))]
W(19.15,.5,300,4000,.5)
for a,g in((19.85,.45),(21.0,.45),(21.8,.5),(22.4,.35)):W(a,.55,500,5500,g)
put(fx,riser(.8),22.2,.3);put(fx,boom(2.2,38),23.0,1.0);W(23.25,.9,150,1800,.55,.4)
for i,t in enumerate((23.6,24.05,24.5,24.95)):W(t,.5,200,2200,.28)
put(fx,boom(1.8,44),25.0,.5);W(27.1,.6,4000,250,.5,.5)
for i in range(4):put(fx,click(),27.5+i*.5,.6);W(27.5+i*.5,.3,600,6000,.38,.7);put(fx,boom(.4,62),27.5+i*.5,.45)
W(30.9,.8,250,6000,.7,.85);put(fx,pop(180),31.0,.8)
for t,g in((31.5,.45),(31.95,.45),(32.5,1.),(33.0,.6)):put(fx,click(),t,.7);put(fx,boom(.6,56),t,g*.8)
put(fx,riser(1.3),32.2,.42);put(fx,boom(2.6,36),33.5,1.15);W(33.5,.5,300,8000,.55,.75);W(33.75,.45,500,4000,.3);put(fx,pop(330),34.02,.6)
# --- voz
V=load("audio/narracao-original.mp3").mean(1);V=flt(V,85,"high");V=V+.35*flt(V,3200,"high",1)
env=np.sqrt(np.convolve(V**2,np.ones(441)/441,"same"))+1e-6;ref=np.percentile(env,85);V*=np.minimum(1,(env/ref)**-.35)
V=V/np.sqrt((V[env>ref*.3]**2).mean())*.17
vo=np.zeros((N,2))
# (início, fim, onde toca): cortes SEMPRE no meio de uma pausa real da gravação
FR=[(0,2.03,.08),(2.03,4.80,1.98),(4.80,6.25,4.62),(6.25,9.85,5.93),(9.85,15.12,9.80),(15.12,19.13,15.26),(19.13,25.12,20.02),(25.12,26.87,28.95),(26.87,28.3,34.0)]
def nivel(t):a=V[max(0,int((t-.02)*sr)):int((t+.02)*sr)];return 20*np.log10(np.sqrt((a**2).mean())+1e-7)
quieto=lambda x:x if x in(0,28.3) else float(min(np.arange(x-.12,x+.12,.005),key=nivel))
FR=[(quieto(a),quieto(b),t+quieto(a)-a) for a,b,t in FR];print('cortes:',[(round(a,2),round(nivel(a)) if a else '-') for a,_,_ in FR])
for a,b,_ in FR:
    for x in(a,b):assert x in(0,28.3) or nivel(x)<-50,f"corte em cima da voz: {x}s ({nivel(x):.0f} dB)"
assert all(FR[n][1]==FR[n+1][0] for n in range(len(FR)-1)) and all(p[2]+p[1]-p[0]<=q[2]+.15 for p,q in zip(FR,FR[1:]))
act=np.zeros(N)
for a,b,t in FR:put(vo,fade(np.stack([V[int(a*sr):int(b*sr)]]*2,1),.01,.02),t);act[int((t-.08)*sr):int((t+b-a)*sr)]=1
ir=np.random.default_rng(1).standard_normal((int(.25*sr),2))*np.exp(-T(.25)*26)[:,None];ir/=np.sqrt((ir**2).sum());vo+=.05*np.stack([fftconvolve(vo[:,c],ir[:,c])[:N] for c in(0,1)],1)
k=np.ones(int(.16*sr))/int(.16*sr);du=np.convolve(np.convolve(act,k,"same"),k,"same")
mid=flt(mus,np.array([350,4500]),"band",1)
mus2=mus*(1-.52*du[:,None])-mid*.25*du[:,None]*(1-.52*du[:,None])
mix=mus2*.95+fx*.42*(1-.42*du[:,None])+vo*1.4
np.tanh(mix*.9,out=mix)
import wave
def w(f,x):
    with wave.open(f,"wb") as o:o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((x.clip(-1,1)*32767).astype("<i2").tobytes())
w("audio/mix.wav",mix/np.abs(mix).max()*.9)
v=20*np.log10(np.sqrt((vo[act>0]**2).mean())*1.25);m=20*np.log10(np.sqrt((mus2[act>0]**2).mean())*.95);print("voz acima da musica: %.1f dB"%(v-m))
import json
w("audio/voz.wav",vo/np.abs(vo).max()*.8);w("audio/musica.wav",mus2/np.abs(mus2).max()*.8)
def lufs(f):
    r=subprocess.run(["ffmpeg","-nostats","-i",f,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;return float(r[r.rindex("I:")+2:].split()[0])
g=-14-lufs("audio/mix.wav")
for _ in range(3):
    subprocess.run(["ffmpeg","-v","error","-y","-i","audio/mix.wav","-af",f"volume={g}dB,aresample=192000,alimiter=limit=0.76:level=false:attack=4:release=80,aresample=48000","audio/final.wav"],check=True);g+=-14-lufs("audio/final.wav")
print("ganho",round(g,2))
print(subprocess.run("ffmpeg -i audio/final.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E 'I:|Peak:|LRA:'",shell=True,capture_output=True,text=True).stdout)
