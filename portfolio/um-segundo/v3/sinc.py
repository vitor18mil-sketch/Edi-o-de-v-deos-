# para cada golpe da musica: quando o som ataca e quando a imagem da o salto, no arquivo final
import cv2,numpy as np,librosa,sys
cv2.setNumThreads(4);V=cv2.VideoCapture(sys.argv[1]);I=[]
while 1:
    ok,i=V.read()
    if not ok:break
    I.append(cv2.resize(i,(216,384),interpolation=3).astype('f4'))
I=np.stack(I);d=np.r_[0,np.abs(np.diff(I,axis=0)).mean((1,2,3))];y,sr=librosa.load('sf.wav',sr=22050)
o=librosa.onset.onset_strength(y=y,sr=sr,hop_length=64);o=o/o.max();P=lambda c,s=0:int(round((c*16+s)*1800/95/4));dd=np.maximum(0,d-np.array([np.median(d[max(0,k-7):k+8]) for k in range(len(d))]))
print(len(I),'quadros');E=[]
for c in(0,1,2,7,8,9,10):
    r=[]
    for s in(0,4,8,10,12,14 if c in(1,2) else 15):
        f=P(c,s);t=f/30*sr/64;a=int(max(0,t-6));w=o[a:int(t+14)];au=(a+w.argmax())*64/sr*30-.5
        lo=max(1,f-3);im=lo+int(dd[lo:f+4].argmax()) if f>0 else 0;r.append(f'{s}:{im-au:+.1f}');E.append(im-au)
    print('compasso',c,'imagem - som (quadros)',*r)
E=np.array(E);print('dentro de 1 quadro: %d de %d | dentro de 2: %d'%((abs(E)<=1.3).sum(),len(E),(abs(E)<=2.3).sum()))
