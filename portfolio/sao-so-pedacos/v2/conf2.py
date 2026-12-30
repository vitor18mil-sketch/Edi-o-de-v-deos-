# confere: quadros parados, som, e o atraso de cada peca contra o toque medido NO MP4 pronto
import cv2,numpy as np,librosa,subprocess as S,pyloudnorm as pl,soundfile as sf,re
f='entrega/sao_so_pedacos_v2.mp4';c=cv2.VideoCapture(f);p=None;D=[];L=[];n=0;G=[]
while 1:
    o,q=c.read()
    if not o:break
    k=cv2.resize(q,(270,480),interpolation=3).astype('f4');D.append(0 if p is None else float(np.abs(k-p).mean()));p=k
    if n%6==0:L.append(cv2.resize(q,(150,267),interpolation=3))
    n+=1
D=np.array(D);print('quadros',n,'parados',[i for i in range(1,n) if D[i]<.02],'tamanho',c.get(3),c.get(4),c.get(5))
S.run(f'ffmpeg -nostdin -y -v error -i {f} -ac 2 -ar 48000 t.wav',shell=True);y,s=sf.read('t.wav');print('audio',round(len(y)/s,3),'LUFS',round(pl.Meter(s).integrated_loudness(y),2),'pico',round(20*np.log10(abs(y).max()),2))
z=y.mean(1);e=np.array([np.sqrt((z[i:i+960]**2).mean()) for i in range(0,len(z)-960,960)]);print('buracos (<-60 dB) em',[round(i*.02,2) for i in np.where(e<1e-3)[0]])
m=librosa.resample(z,orig_sr=s,target_sr=22050);H=librosa.onset.onset_strength(y=m,sr=22050,hop_length=64,n_fft=512,aggregate=np.median);pk=librosa.util.peak_pick(H,pre_max=12,post_max=12,pre_avg=80,post_avg=80,delta=.04*np.percentile(H,99.5),wait=20);on=pk*64/22050
src=open('filme2.py').read();ns={'np':np,'VIRA':13.815};exec(src[src.index('EV={'):src.index('def T(b')],ns);EV=ns['EV'];PE={1:(1,2,3,4,5,14),2:(0,4,6,10),3:(0,3,6,8,10),4:(0,2,3,6,8),5:(0,1,2,3,4,5,6,7,10),6:(0,1,2,3,4,5,6,7,10),7:(0,2,4,6),8:(0,4,6,8,10),9:(0,),10:(0,),11:(0,6,10)}
R=[]
for b,us in PE.items():
    for u in us:
        t=EV[b][u];fr=int(np.ceil((t-.022)*30-1e-6));j=abs(on-t).argmin();R.append((b,u,round(t,3),round(1000*(on[j]-t)),round(1000*(fr/30-on[j])),round(D[fr],1)))
a=np.array([r[4] for r in R]);print('pecas',len(R),'| imagem menos som (ms): mediana',np.median(a),'pior',a.min(),a.max(),'| dentro de 1 quadro',np.mean(abs(a)<=34).round(2));print('fora:',[r for r in R if abs(r[4])>34]);print('pouco visivel:',[r for r in R if r[5]<.4])
L+=[L[0]*0]*(-len(L)%16);cv2.imwrite('fol2.jpg',np.vstack([np.hstack(L[i:i+16]) for i in range(0,len(L),16)]))
