import librosa,numpy as np,cv2
for m in 'AC':
    y,sr=librosa.load(f'mix{m}.wav',sr=44100);o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=64);on=librosa.onset.onset_detect(onset_envelope=o,sr=sr,hop_length=64,units='time',delta=.03)
    K=[48,54,60,66,72,78,84,87,90,93,96,99,102,105,108,111,114,117,120];print(m,'corte x som ms',[(k,int(1000*(on[np.abs(on-k/30).argmin()]-k/30))) for k in K])
L=np.array([(cv2.resize(cv2.imread(f'g/{f:04d}.png',0),(108,192),interpolation=3)/255.)**2.2 for f in range(168)]);A=L.mean((1,2));print('luz media',(A*100).round().astype(int).tolist())
# lampejos: pares de subida e descida >=.10 em mais de 25% da tela
n=0;d=[]
for f in range(1,168):
    x=L[f]-L[f-1];d.append(1 if (x>.1).mean()>.25 else -1 if (x<-.1).mean()>.25 else 0)
s=[(i+1,v) for i,v in enumerate(d) if v];alt=[s[0]] if s else []
for a in s[1:]:
    if a[1]!=alt[-1][1]:alt.append(a)
print('inversoes de luz',alt)
