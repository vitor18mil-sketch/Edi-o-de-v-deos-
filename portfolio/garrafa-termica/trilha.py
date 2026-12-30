import numpy as np,librosa,soundfile as sf,subprocess as sp,sys;import tempo as T
SR=48000;N=int(T.DUR*SR);B='fx/'
m,_=sf.read('mus/soul.wav',dtype='float32');m=m[int(T.T0*SR):int(T.T0*SR)+N].T.copy();fi=np.ones(N,'f4');n=int(.02*SR);fi[:n]=np.linspace(0,1,n);k=int(1.5*SR);fi[-k:]=np.cos(np.linspace(0,np.pi/2,k))**1.6;m*=fi
fx=np.zeros((2,N),'f4');L=[]
def le(f):
    y,_=librosa.load(B+f,sr=SR,mono=False);y=np.stack([y,y]) if y.ndim==1 else y;return y
def corta(y,a,b):   # passa-faixa suave
    F=np.fft.rfft(y,axis=1);f=np.fft.rfftfreq(y.shape[1],1/SR);F*=1/np.sqrt(1+(a/np.maximum(f,1))**4)/np.sqrt(1+(f/b)**4);return np.fft.irfft(F,y.shape[1],axis=1).astype('f4')
def poe(f,t,db,ini=None,dur=None,pico=None,a=70,b=15000,ent=.004,sai=.08,pan=0.):   # poe o pico do som exatamente em t
    y=corta(le(f),a,b);p=int(np.argmax(np.abs(y).max(0))) if pico is None else int(pico*SR);i0=max(0,p-int((ini if ini is not None else .25)*SR));i1=min(y.shape[1],p+int((dur or 2.)*SR));z=y[:,i0:i1].copy();z/=np.abs(z).max()+1e-9;e=np.ones(z.shape[1],'f4');n=max(2,int(ent*SR));e[:n]=np.linspace(0,1,n);k=min(int(sai*SR),z.shape[1]-1);e[-k:]*=np.linspace(1,0,k)**1.5;z*=e*10**(db/20);z*=np.array([[1-max(pan,0)],[1+min(pan,0)]]);s=int(t*SR)-(p-i0);c=max(0,-s);z=z[:,c:];s=max(s,0);z=z[:,:N-s];fx[:,s:s+z.shape[1]]+=z;L.append((f,round(t,2)))
D,S=T.D,T.S
v=corta(le('vento_97397.mp3'),110,9000)[:,:N];v/=np.sqrt((v**2).mean());t=np.arange(v.shape[1])/SR;ev=np.interp(t,[0,.05,1.5,4.9,5.38,6.2,9,22],[.4,.8,1,1,.7,.10,.03,.0]);fx[:,:v.shape[1]]+=v*ev*10**(-25/20)
poe('racha_177211.mp3',2.76,-17,.05,.8);poe('racha_177217.mp3',S[2],-11,.10,1.0);poe('racha_177211.mp3',4.86,-14,.04,.45,pan=.3)
poe('estilha_719973.mp3',D[0],-4,.02,.9);poe('estilha_637612.mp3',D[0]+.05,-8,.06,2.2,sai=.9);poe('giro_855719.mp3',D[0]+.22,-15,.3,.5,b=6000)
poe('abre_448402.mp3',D[1],-10,.30,.9,sai=.3)
poe('fecha_392240.mp3',D[3],-6,.05,.6,sai=.3)
poe('giro_855719.mp3',12.12,-12,.34,.5,b=7000);poe('giro_855720.mp3',13.52,-12,.23,.23,b=7000)
poe(sys.argv[1] if len(sys.argv)>1 else 'queda_641040.mp3',D[4],-4,.02,.9,a=60,sai=.4);poe('racha_177217.mp3',D[4]+.10,-9,.06,1.6,sai=.6)
poe('rosca_164425.mp3',15.62,-12,.32,.30);poe('vapor_666289.mp3',D[5]+.03,-13,.06,2.3,a=300,sai=1.6)
poe('fecha_392240.mp3',D[6],-11,.03,.35,a=200,sai=.2)
def lufs(x):
    sf.write('mus/_t.wav',x.T,SR);r=sp.run(['ffmpeg','-hide_banner','-nostats','-i','mus/_t.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;r=r[r.rindex('Summary'):];return float(r.split('I:')[1].split('LUFS')[0]),float(r.split('Peak:')[1].split('dBFS')[0])
a,_=lufs(m);m*=10**((-16.2-a)/20);x=m+fx*.80
def limita(x,teto):   # limitador com antecipacao, sem distorcer
    p=np.abs(x).max(0);w=int(.004*SR);from_=np.lib.stride_tricks.sliding_window_view(np.pad(p,(w,w)),2*w+1).max(1);g=np.minimum(1,teto/np.maximum(from_,1e-6));k=np.hanning(2*w+1);k/=k.sum();g=np.convolve(np.pad(g,(w,w),'edge'),k,'valid');r=np.exp(-1/(.09*SR));o=np.empty_like(g);c=1.
    for i,q in enumerate(g):c=q if q<c else r*c+(1-r)*q;o[i]=c
    return x*o,20*np.log10(o.min())
for _ in range(3):
    i,p=lufs(x);x*=10**((-15-i)/20);x,red=limita(x,10**(-2.9/20))
i,p=lufs(x);print('LUFS',i,'pico',p,'limitador',round(red,1),'dB');sf.write('trilha.wav',x.T,SR,subtype='PCM_24');np.save('mus/fx.npy',fx)
for a,b in((0,5.3),(5.38,7.4),(7.5,11.6),(11.7,13.7),(13.8,15.8),(15.9,18),(18,21)):s=slice(int(a*SR),int(b*SR));q=lambda z:20*np.log10(np.sqrt((z[:,s]**2).mean())+1e-9);print(f'{a}-{b}: musica {q(m):.1f} efeitos {q(fx*.8):.1f}')
