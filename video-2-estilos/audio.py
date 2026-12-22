import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
sr=44100;D=40.;N=int(D*sr);rng=np.random.default_rng(3)
def load(f):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
flt=lambda x,f,t,o=2:sosfilt(butter(o,f,t,fs=sr,output="sos"),x,axis=0)
db=lambda d:10**(d/20)
def put(b,x,t,g=1.):
    i=int(round(t*sr));x=x if x.ndim==2 else np.stack([x,x],1);j=max(0,-i);i=max(0,i);x=x[j:j+N-i];b[i:i+len(x)]+=x*g
def fade(x,a=.004,b=.01):
    x=x.copy();n,m=int(a*sr),int(b*sr);x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
# --- música: cada capítulo muda de gênero, no mesmo andamento (120 BPM)
X={k:load(f"audio/{k}.mp3") for k in "VPEQC"}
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
seg("V",0,10,0,.16);seg("P",0,6,10,.135);seg("E",0,6,16,.115,.3);seg("Q",0,6,22,.15);seg("C",0,6,28,.15,.3);seg("V",10,5.95,34,.16,.05)
# respiro da faixa em 8,7 s: um trecho dela mesma por baixo, para não parecer falha
a=fit(X["V"],0,6,"V");y=X["V"][int((a+2.45)*sr):int((a+3.0)*sr)];put(mus,fade(y*.16/rms(X["V"][:5*sr])*.8,.05,.12),8.45)
# abertura abafada; abre quando a mão para o feed
n=int(1.0*sr);ab=flt(mus[:n+2000],380,"low",4);r=np.clip((np.arange(n+2000)-n+900)/900,0,1)[:,None];mus[:n+2000]=ab*1.1*(1-r)+mus[:n+2000]*r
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
# abertura: corrida, mão freia, 5 estilos piscando, salto
for i in range(5):put(fx,passo(),.08+i*.192,.25+.16*i)
W(.95,1.0,300,3500,.45,.93);put(fx,boom(.9,52),1.0,.95);put(fx,click(),1.0,.8)
for i in range(4):put(fx,pop(430+i*110),1.52+i*.135,.55);put(fx,click(),1.52+i*.135,.4)
put(fx,boom(.5,60),2.12,.4);W(3.34,.3,250,900,.25);W(3.62,.4,400,3000,.4)
# trocas de estilo
for b in(4,10,16,22,28,34):W(b+.02,.75,220,6500,.85,.6);put(fx,boom(1.0,48),b+.06,.62);put(fx,pop(230),b-.18,.6)
# 1 comércio: ingredientes, preço, clique
put(fx,boom(.35,70),4.36,.4)
for i,q in enumerate((.5,.75,1,1.25,1.5,1.75)):put(fx,pop(260+i*55),4+q+.16,.75);put(fx,boom(.25,85),4+q+.16,.35)
put(fx,pop(520),6.02,.5);put(fx,pop(600),6.27,.5);put(fx,bell(1318),6.55,.5);put(fx,bell(1760),6.62,.5);W(7.25,.3,500,4000,.25);put(fx,click(),7.95,1.2);put(fx,pop(380),7.97,.7);W(8.1,.6,900,6000,.35,.3);W(9.5,.35,400,3000,.35)
# 2 pixel: letras, pulos, bloco, moedas
for i in range(15):put(fx,blip(700+40*(i%4)),10.35+i/22,.45)
for h in(11,12,13,14):put(fx,pulo(),h-.3,.75);put(fx,soco(),h,.3);put(fx,coin(),h+.03,.95)
put(fx,boom(.9,50),13,.6);put(fx,coin(),14.12,.8);put(fx,pulo(300,1100,.28),15.5,.8)
# 3 editorial: passos, brilho
for i in range(5):put(fx,passo(),16.7+i*.61,.42)
for t,f,g in((18.9,1568,.35),(19.4,2093,.45),(19.95,2637,.5),(20.15,1760,.4),(20.6,2349,.25)):put(fx,bell(f),t,g)
W(19.2,1.0,1500,7000,.13,.6);W(21.5,.35,400,3000,.35)
# 4 quadrinhos: painéis, passos rápidos, POW, latas
put(fx,pop(340),22.55,.8)
for i in range(20):put(fx,passo(),22.4+i*.263,.34)
W(22.98,.3,300,3000,.4);put(fx,boom(.5,62),23.02,.6);put(fx,boom(.4,66),23.66,.45);put(fx,soco(),24.0,1.15);put(fx,boom(.9,46),24.0,.7)
for q in(2.5,2.75,3):put(fx,soco(),22+q+.12,.5);put(fx,bell(880),22+q+.12,.22)
put(fx,boom(.5,60),25.27,.55);W(25.6,.25,600,5000,.3);put(fx,soco(),25.64,.8);W(27.5,.35,400,3000,.35)
# 5 cinema: grave longo, brilho nos frascos, preço
put(fx,boom(2.4,36),28.1,.7);W(29.6,1.5,120,900,.22,.5);W(30.75,.6,300,3500,.28);W(31.65,.6,300,4500,.35);put(fx,boom(1.4,40),31.7,.5)
put(fx,bell(1318),32.4,.4);put(fx,bell(1976),32.47,.4);W(33.5,.35,400,3000,.35)
# fecho: pouso no play, trocas na batida, assinatura
put(fx,boom(1.8,40),34.38,1.0);W(34.4,.6,3000,300,.35,.25);W(35.3,.35,400,4000,.35)
for i in range(5):put(fx,pop(420+i*60),34.95+i*.07,.35)
for i in range(6):put(fx,pop(300+i*45),35.5+i*.5,.6);put(fx,click(),35.5+i*.5,.6)
W(36.1,.6,300,3000,.25);put(fx,boom(1.2,44),39.0,.45);put(fx,bell(988),39.0,.5);put(fx,bell(1318),39.03,.4);put(fx,pop(360),37.52,.8);put(fx,bell(1318),37.55,.4)
# --- voz
V=load("audio/t1.mp3").mean(1);V=flt(V,85,"high");V=V+.35*flt(V,3200,"high",1)
env=np.sqrt(np.convolve(V**2,np.ones(441)/441,"same"))+1e-6;ref=np.percentile(env,85);V*=np.minimum(1,(env/ref)**-.35)
FV=round(len(V)/sr,3);V=V/np.sqrt((V[env>ref*.3]**2).mean())*.17
vo=np.zeros((N,2))
# (início, fim, onde toca): cortes SEMPRE no meio de uma pausa real da gravação
FR=[(0,2.76,.2),(2.76,6.92,4.2),(6.92,11.4,10.33),(11.4,16.05,16.18),(16.05,19.33,22.35),(19.33,23.8,28.26),(23.8,FV,34.3)]
def nivel(t):a=V[max(0,int((t-.02)*sr)):int((t+.02)*sr)];return 20*np.log10(np.sqrt((a**2).mean())+1e-7)
quieto=lambda x:x if x in(0,FV) else float(min(np.arange(x-.12,x+.12,.005),key=nivel))
FR=[(quieto(a),quieto(b),t+quieto(a)-a) for a,b,t in FR];print('cortes:',[(round(a,2),round(nivel(a)) if a else '-') for a,_,_ in FR])
for a,b,_ in FR:
    for x in(a,b):assert x in(0,FV) or nivel(x)<-50,f"corte em cima da voz: {x}s ({nivel(x):.0f} dB)"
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
