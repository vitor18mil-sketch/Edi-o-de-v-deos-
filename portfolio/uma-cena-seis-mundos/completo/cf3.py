import numpy as np,librosa,cv2,pyloudnorm as pl,subprocess
f='entrega/uma_cena_seis_mundos.mp4';subprocess.run(f'ffmpeg -y -v error -i {f} -ar 48000 z.wav',shell=True)
y,sr=librosa.load('z.wav',sr=48000,mono=False);e=librosa.onset.onset_strength(y=y.mean(0),sr=sr,hop_length=240)
print('desvio ms',[(t,int(e[int(t*200)-16:int(t*200)+17].argmax()-16)*5) for t in(1.2,2.4,3.6,4.8,5.4,6.0,7.2,8.4,9.6,10.8,12.0,13.2,14.4,15.6,16.8,20.4,21.6,24.0)])
print('LUFS',pl.Meter(sr).integrated_loudness(y.T),20*np.log10(abs(y).max()))
c=cv2.VideoCapture(f);S=[];p=None;par=[];n=0
while 1:
    o,q=c.read()
    if not o:break
    k=cv2.resize(q,(270,480),interpolation=3)
    if p is not None and abs(k.astype('f4')-p).mean()<.1:par.append(n)
    p=k.astype('f4')
    if n%15==0:S.append(k)
    n+=1
print('quadros',n,'parados',par);S+=[S[0]*0]*(56-len(S));cv2.imwrite('Q.jpg',np.vstack([np.hstack(S[j:j+14]) for j in(0,14,28,42)]))
