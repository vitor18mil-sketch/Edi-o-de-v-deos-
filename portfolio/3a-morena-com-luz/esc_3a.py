from ouvir import *
P=dict(secador='a hair dryer blowing air in a hair salon',torneira='clean water pouring gently from a tap into a basin');ks=list(P);T=temb([P[k] for k in ks]);B=temb(['synthetic electronic noise','low quality distorted recording','traffic noise','people talking'])
for i,k in enumerate(ks):
    for j in range(4):
        y,sr=librosa.load(f'fsd/{k}_{j}.mp3',sr=48000);n=int(len(y)/sr)
        for a in range(0,min(n-3,20),4):
            z=y[a*sr:(a+4)*sr];v=aemb(z);r=librosa.feature.rms(y=z,hop_length=2400)[0];print(f'{k}_{j} {a:2d}s parece {v@T[i]:.2f} ruim {(B@v).max():.2f} nivel {20*np.log10(r.mean()+1e-6):.0f} variação {20*np.log10((np.percentile(r,95)+1e-6)/(np.percentile(r,10)+1e-6)):.0f}')
D=temb(['professional premium commercial background music for a beauty salon','cheap stock music','warm elegant feminine pop','aggressive music'])
for m in('sal0','sal1'):
    y,sr=librosa.load(f'm/{m}.mp3',sr=48000);v=np.mean([aemb(y[a*sr:(a+7)*sr]) for a in(0,5,9)],0)
    o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=256);t=np.arange(len(o))*256/sr;g=max(((np.interp(np.arange(p,15,60/q),t,o).mean(),q,p) for q in np.arange(116,125,.05) for p in np.arange(0,.52,.01)));low=librosa.onset.onset_strength(y=librosa.effects.preemphasis(y,coef=-.97),sr=sr,hop_length=256,fmax=150)
    bt=np.arange(g[2],15,60/g[1]);print(m,'comercial %.2f barata %.2f quente %.2f agressiva %.2f'%tuple(D@v),'grade',[round(float(x),3) for x in g],'grave por batida',[round(float(np.interp(b,t,low)),1) for b in bt[:16]])
