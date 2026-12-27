# onde o remix embola: acordes por meio compasso de cada instrumento e "aspereza" por tempo
import librosa,numpy as np,sys
N='C C# D D# E F F# G G# A A# B'.split();ON=.0485
def cro(p,off=ON):
    y,sr=librosa.load(p,sr=22050,offset=off);k=sr;r=[]
    for i in range(0,min(len(y),12*k)-k+1,k):
        z=y[i:i+k]
        if np.sqrt((z**2).mean())<.004:r.append('--');continue
        c=librosa.feature.chroma_cqt(y=z,sr=sr).mean(1);o=np.argsort(c)[::-1][:3];r.append('/'.join(N[j] for j in o))
    return r
for p in('hip/bass','hip/other','rock_1/bass','rock_1/guitar','samba_0/bass','samba_0/guitar','samba_0/piano','eletro_1/other'):print(p.ljust(15),cro(f'm2/st/{p}.mp3'))
def aspereza(z,sr):
    S=np.abs(np.fft.rfft(z*np.hanning(len(z))));f=np.fft.rfftfreq(len(z),1/sr);m=(f>80)&(f<3000);S=S[m];f=f[m];i=[k for k in range(2,len(S)-2) if S[k]==S[k-2:k+3].max()];i=sorted(i,key=lambda k:-S[k])[:36];a=S[i]/S[i].max();f=f[i];t=0
    for x in range(len(i)):
        for y in range(x):
            lo,hi=min(f[x],f[y]),max(f[x],f[y]);s=.24/(.0207*lo+18.96);d=hi-lo;t+=min(a[x],a[y])*(np.exp(-3.51*s*d)-np.exp(-5.75*s*d))*5
    return t/(a**2).sum()
y,sr=librosa.load(sys.argv[1],sr=44100);t0=int(3.5*sr);B=2*sr
print('aspereza por tempo');[print(b,[round(aspereza(y[t0+int((b+q/4)*B):t0+int((b+(q+1)/4)*B)],sr),2) for q in range(4)]) for b in range(12)]
