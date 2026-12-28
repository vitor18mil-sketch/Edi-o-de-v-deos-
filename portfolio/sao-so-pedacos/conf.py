import cv2,numpy as np,librosa,subprocess as S,pyloudnorm as pl,soundfile as sf
f='entrega/sao_so_pedacos.mp4';c=cv2.VideoCapture(f);p=None;n=0;D=[];L=[]
while 1:
    o,q=c.read()
    if not o:break
    k=cv2.resize(q,(270,480),interpolation=3).astype('f4');D.append(0 if p is None else float(abs(k-p).mean()));p=k
    if n%9==0:L.append(cv2.resize(q,(180,320),interpolation=3))
    n+=1
D=np.array(D);print('quadros',n,'parados',[i for i in range(1,n) if D[i]<.02])
S.run(f'ffmpeg -y -v error -i {f} -ac 2 -ar 44100 t.wav',shell=True);y,s=sf.read('t.wav');print('audio',len(y)/s,'LUFS',pl.Meter(s).integrated_loudness(y),'pico',20*np.log10(abs(y).max()))
m=librosa.resample(y.mean(1),orig_sr=s,target_sr=22050);on=librosa.onset.onset_detect(y=m,sr=22050,hop_length=128,units='time',delta=.05);T=[i/30 for i in range(2,n-1) if D[i]>4.5 and D[i]>2.2*np.median(D[max(0,i-5):i]) ];d=[1000*(t-on[abs(on-t).argmin()]) for t in T];print('trocas',len(T),'mediana desvio ms',np.median(np.abs(d)),'ate 60ms',np.mean(np.abs(d)<60).round(2))
L+=[L[0]*0]*(-len(L)%14);cv2.imwrite('fol.jpg',np.vstack([np.hstack(L[i:i+14]) for i in range(0,len(L),14)]))
