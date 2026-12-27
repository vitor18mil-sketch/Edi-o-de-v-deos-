import subprocess as S,numpy as np,pyloudnorm as pl,cv2,sys
from scipy.signal import resample_poly
V=sys.argv[1];x=np.frombuffer(S.run(['ffmpeg','-v','error','-i',V,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,'f4').reshape(-1,2)
print('LUFS %.1f pico real %.1f dB'%(pl.Meter(48000).integrated_loudness(x),20*np.log10(abs(resample_poly(x,4,1,axis=0)).max())),'clip',int((abs(x)>=.999).sum()))
n=2400;r=20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n,2)**2).mean((1,2)))+1e-7);q=np.where(r[int(132/24*20):]<-45)[0];print('buracos na musica (s):',[round((k+110)/20,2) for k in q])
c=cv2.VideoCapture(V);p=None;D=[];L=[]
while 1:
    o,i=c.read()
    if not o:break
    g=cv2.resize(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(135,240),interpolation=cv2.INTER_AREA).astype('f4');L.append(g.mean())
    if p is not None:D.append(abs(g-p).mean())
    p=g
D=np.array(D);print('quadros',len(L),'brilho min/med/max %.0f %.0f %.0f'%(min(L),np.mean(L),max(L)),'repetidos',[k+1 for k in np.where(D<.02)[0]][:20])
s=[k+1 for k in np.where(D>18)[0]];print('trocas fortes (quadro-48):',[k-48 for k in s])
