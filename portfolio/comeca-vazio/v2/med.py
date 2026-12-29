import librosa,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor as P
def f(n):
    y,s=librosa.load(f'mus/{n}.mp3',sr=22050);on=librosa.onset.onset_strength(y=y,sr=s,hop_length=128);t=librosa.times_like(on,sr=s,hop_length=128)
    # fase da grade de 90 bpm
    best=max(((sum(on[min(len(on)-1,int(round((o+k*.6667/2)*s/128)))] for k in range(60)),o) for o in np.arange(-.05,.3,.01)));
    bpm=librosa.beat.beat_track(onset_envelope=on,sr=s,hop_length=128,start_bpm=90)[0]
    b=2.6667;S=np.abs(librosa.stft(y,hop_length=512));fr=librosa.fft_frequencies(sr=s);T=librosa.times_like(S,sr=s)
    r=[]
    for k in range(8):
        m=(T>=k*b)&(T<(k+1)*b);r.append('/'.join(str(int(20*np.log10(np.sqrt((S[a][:,m]**2).mean())+1e-6))) for a in [(fr<120),(fr>=120)&(fr<2000),(fr>=2000)]))
    return n,round(float(np.ravel(bpm)[0]),1),'fase',round(best[1],2),r
with P(4) as p:
    for r in p.map(f,['a0','a1','a2','b0','b1','b2']):print(*r)
