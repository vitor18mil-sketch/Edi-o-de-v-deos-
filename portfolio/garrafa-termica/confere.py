# confere.py video.mp4 pasta_jpg : quadros, travados, cor contra os quadros, som contra a trilha e contra a musica
import sys,cv2,numpy as np,subprocess as sp,soundfile as sf
v,p=sys.argv[1:3];c=cv2.VideoCapture(v);print('quadros',int(c.get(7)),'fps',c.get(5),int(c.get(3)),int(c.get(4)));ant=None;tr=[];cor=[];i=0
while 1:
    ok,a=c.read()
    if not ok:break
    s=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA).astype('f4')
    if ant is not None and np.abs(s-ant).mean()<.12:tr.append(i)
    if i%60==30:b=cv2.resize(cv2.imread(f'{p}/{i:04d}.jpg'),(270,480),interpolation=cv2.INTER_AREA).astype('f4');cor.append((s-b).mean((0,1)).round(2).tolist())
    ant=s;i+=1
print('lidos',i,'parados',tr[:20],len(tr));print('diferenca de cor B,G,R',cor)
sp.run(['ffmpeg','-v','error','-y','-i',v,'-vn','-ar','48000','mus/_f.wav']);a,_=sf.read('mus/_f.wav');b,_=sf.read('trilha.wav');n=min(len(a),len(b));a=a[:n].mean(1);b=b[:n].mean(1)
F=np.fft.irfft(np.fft.rfft(a,2*n)*np.conj(np.fft.rfft(b,2*n)));d=int(np.argmax(F));d=d-2*n if d>n else d;print('atraso do som (ms)',round(d/48,2),'igualdade por trecho',[round(float(np.corrcoef(np.roll(a,-d)[k:k+96000],b[k:k+96000])[0,1]),3) for k in range(0,n-96000,192000)])
r=sp.run(['ffmpeg','-hide_banner','-nostats','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print(r[r.rindex('Summary'):].replace('\n',' '))
