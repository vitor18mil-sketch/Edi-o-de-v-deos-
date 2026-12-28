import cv2,numpy as np,subprocess as S,pyloudnorm as pl
from scipy.signal import resample_poly
V='entrega/a_terceira_cor_teste_v2.mp4';c=cv2.VideoCapture(V);p=None;D=[];A=[];i=0
while 1:
    o,q=c.read()
    if not o:break
    g=cv2.resize(q,(270,480),interpolation=cv2.INTER_AREA);D+=[abs(g.astype('f4')-p).mean()] if p is not None else [];p=g.astype('f4')
    if i in(53,58,64,68,71,72,112,122,126,128,130,133,140,150,158,161,162,165):A.append(cv2.resize(q,(300,533),interpolation=cv2.INTER_AREA))
    if i==128:cv2.imwrite('w.jpg',q[:1200])
    i+=1
print('quadros',i,'repetidos',[k+1 for k,d in enumerate(D) if d<.05],'saltos',[(k+1,round(float(d))) for k,d in enumerate(D) if d>16])
cv2.imwrite('v.jpg',np.vstack([np.hstack(A[i:i+6]) for i in(0,6,12)]))
x=np.frombuffer(S.run(['ffmpeg','-v','error','-i',V,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,'f4').reshape(-1,2)
print('LUFS %.1f pico %.1f dB, estouros %d, som %.2f s'%(pl.Meter(48000).integrated_loudness(x),20*np.log10(abs(resample_poly(x,4,1,axis=0)).max()),(abs(x)>=.999).sum(),len(x)/48000))
