# remix da musica original no desenho do video: 3 compassos de batida, 4 de queda (sem bateria e baixo, com eco e reverb) e 4 de volta. Nada de silencio nem corte.
import numpy as np,librosa,sys,pyloudnorm as pl
from pedalboard import Pedalboard,Reverb,Delay,HighpassFilter,LowpassFilter
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d as mx,gaussian_filter1d as gs,minimum_filter1d as mn,uniform_filter1d as uf
SR=48000;BT=60/95;B=4*BT;N=int(round(834/30*SR));T0=dict(noturno_1=.058,alma_1=.058,jazz_1=.052,alma_0=.052,kalimba_0=.058,jazz_0=.058,trap_0=.064,noturno_0=.064,kalimba_1=.064)
le=lambda f:librosa.load(f,sr=SR,mono=False)[0].astype('f4');db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-7)
def faz(n,ini=5):
    off=T0[n]+ini*B-.034;corta=lambda y,extra=0:np.pad(y,((0,0),(0,SR*4)))[:,int(off*SR):int(off*SR)+N+extra]
    X=corta(le(f'mus/{n}.mp3'),4000);st={k:corta(le(f'mus/st/{n}/{k}.mp3'),4000) for k in('drums','bass','other','piano','guitar','vocals')}
    L=X.shape[1];t=np.arange(L)/SR;a,b=3*B+.030,7*B+.030;c=.018
    q=np.clip((t-a+c)/c,0,1)*np.clip((b-t)/c,0,1)                               # 1 durante a queda
    mel=st['other']+st['piano']+st['guitar']+st['vocals'];mel=mel*np.clip((b-t)/c,0,1)*np.clip((t-a+c)/c,0,1)
    esc=Pedalboard([LowpassFilter(1500)])(mel,SR);ab=np.clip((t-a)/(b-a),0,1)**1.6;mel=esc*(1-ab)+mel*ab             # comeca abafada e vai abrindo
    eco=Pedalboard([Delay(BT*.75,.45,1.),HighpassFilter(220),LowpassFilter(4200)])(mel,SR);rev=Pedalboard([Reverb(room_size=.93,damping=.35,wet_level=1,dry_level=0,width=1)])(mel+eco*.6,SR)
    # as ultimas batidas de bateria antes da queda ecoam para dentro dela (dub)
    d=st['drums']*np.clip((t-(a-BT*1.02))/.01,0,1)*np.clip((a-t)/.01,0,1);dub=Pedalboard([Delay(BT*.75,.62,1.),HighpassFilter(350),LowpassFilter(5000),Reverb(room_size=.8,wet_level=.35,dry_level=.7)])(d,SR)
    # subida: a propria pancada da volta, com reverb, tocada ao contrario
    i=int(b*SR);g=np.pad(X[:,i:i+int(.5*SR)],((0,0),(0,int(2.2*SR))));g=Pedalboard([Reverb(room_size=.95,damping=.2,wet_level=1,dry_level=0),HighpassFilter(300)])(g,SR)[:,int(.02*SR):];w=int(2*BT*SR);g=g[:,:w][:,::-1]*np.linspace(0,1,w)**1.6
    sob=np.zeros_like(X);sob[:,i-w:i]=g*np.clip((w-np.arange(w))/300,0,1)
    ref=db(X[:,:int(3*B*SR)]);ga=lambda z,alvo,m:z*10**((ref+alvo-db(z[:,m]))/20);m=(t>a+.2)&(t<b-.2)
    fim=np.clip((b+.9-t)/.9,0,1)
    corpo=ga(mel*1.+eco*.45+rev*.55,-6.5,m);e=np.sqrt(np.maximum(uf(uf((corpo.astype("f8")**2).mean(0),int(.45*SR)),int(.45*SR)),0))+1e-6;corpo=corpo*np.clip(10**((ref-6.5)/20)/e,.5,6)**.8;corpo=ga(corpo,-6.5,m)*fim;du=ga(dub,-15,(t>a)&(t<a+B))*(t>=a-.05)*np.clip((a+2.2*B-t)/B,0,1);sb=ga(sob,-9,(t>b-.7)&(t<b))
    y=X*(1-q)+corpo+du+sb;x=y[:,:N].copy();k=int(.012*SR);x[:,:k]=x[:,:k]*np.linspace(0,1,k)+y[:,N:N+k]*np.linspace(1,0,k)
    M=pl.Meter(SR)
    for _ in range(3):
        x*=10**((-14.2-M.integrated_loudness(x.T))/20);e=mx(abs(x).max(0),480);x=x*gs(mn(np.minimum(1,.80/np.maximum(e,1e-6)),1200),300)
    wavfile.write(f'mus/pronta_{n}.wav',SR,(x.T*32767).astype('i2'))
    o=librosa.onset.onset_strength(y=x.mean(0),sr=SR,hop_length=128);on=librosa.onset.onset_detect(onset_envelope=o,sr=SR,hop_length=128,units='time',delta=.03)
    F=lambda c,h=1:int(round((c*4+h-1)*1800/95));er=[int(1000*(on[abs(on-F(c,h)/30).argmin()]-F(c,h)/30)) for c,h in((1,1),(1,2),(1,3),(1,4),(2,1),(2,2),(2,3),(2,4),(6,1),(7,1),(7,2),(8,1),(8,2),(9,1),(9,2))]
    dip=[db(x[:,j:j+2400]) for j in range(0,N-2400,2400)];return n,'LUFS %.1f pico %.1f'%(M.integrated_loudness(x.T),20*np.log10(abs(x).max())),[int(db(x[:,int(h*B*SR):int((h+1)*B*SR)])) for h in range(11)],'batidas(ms)',er,'ponto mais baixo %.0f em %.1fs'%(min(dip),np.argmin(dip)*.05),'emenda',round(float(abs(x[:,0]-x[:,-1]).max()),3)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as x:
        for r in x.map(faz,sys.argv[1:]):print(*r)
