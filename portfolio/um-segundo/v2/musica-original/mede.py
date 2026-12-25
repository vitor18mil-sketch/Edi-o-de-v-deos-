import librosa,numpy as np,sys,json
from concurrent.futures import ProcessPoolExecutor
def um(n):
    y,sr=librosa.load(n+'.mp3',sr=22050);S=np.abs(librosa.stft(y,n_fft=1024,hop_length=128));fr=sr/128;f=librosa.fft_frequencies(sr=sr,n_fft=1024)
    o=librosa.onset.onset_strength(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S**2,sr=sr,n_mels=64)),sr=sr,hop_length=128);o=o/o.max();lo=np.maximum(0,np.diff(S[(f<130)].sum(0),prepend=0));lo/=lo.max()+1e-9
    B=[]
    for bpm in np.arange(93.6,96.41,.05):
        p=60/bpm*fr/2;N=int(len(o)/p)-1
        for ph in np.arange(0,p*2,1.0):
            i=(ph+p*np.arange(N)).astype(int);i=i[i<len(o)-1];v=np.maximum(o[i],o[i+1]);B.append((v[::2].mean()*1.0+v[1::2].mean()*.45,bpm,ph))
    s,bpm,ph=max(B);b=60/bpm*fr;db=[]
    for k in range(4):
        i=(ph+b*(k+4*np.arange(40))).astype(int);i=i[i<len(lo)-3];db.append(float(np.mean([lo[j-1:j+3].max() for j in i if j>0])))
    P=[];bar=4*60/bpm;t0=ph/fr
    for k in range(int((len(y)/sr-t0)/bar)):
        s_=y[int((t0+k*bar)*sr):int((t0+(k+1)*bar)*sr)];F=abs(np.fft.rfft(s_))**2/len(s_)**2;q=np.fft.rfftfreq(len(s_),1/sr);P.append((int(10*np.log10(F[q<120].sum()+1e-12)),int(10*np.log10(F[q>2000].sum()+1e-12))))
    return n,round(s,2),round(bpm,2),round(t0,3),[round(d,2) for d in db],P
if __name__=='__main__':
    import glob
    with ProcessPoolExecutor(4) as x:
        for r in x.map(um,sorted(g[:-4] for g in glob.glob('*_?.mp3'))):print(*r[:5]);print('   ',*[f'{a}/{b}' for a,b in r[5]])
