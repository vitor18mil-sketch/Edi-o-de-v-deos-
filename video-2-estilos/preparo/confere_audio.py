import sys,subprocess,numpy as np
A=sys.argv[1];src=sys.argv[2]
def L(f,sr=16000):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
m=L(src);v=L(A+'/voz.wav');o=L(A+'/t1.mp3');n=160
r=20*np.log10(np.sqrt((m[:len(m)//n*n].reshape(-1,n)**2).mean(1))+1e-7);print('dur',len(m)/16000,'buracos <-50dB antes do fim:',[(i/100) for i in np.where(r[:3950]<-50)[0]][:10])
FR=[(0,2.66,.2),(2.66,7.04,4.1),(7.04,11.5,10.45),(11.5,15.95,16.28),(15.95,19.26,22.25),(19.26,23.7,28.19),(23.7,27.9,34.2)]
from scipy.signal import correlate
for a,b,t in FR:
    x=o[int(a*16e3):int(b*16e3)];y=v[int((t-.2)*16e3):int((t+b-a+.2)*16e3)];c=correlate(y,x,'valid',method='fft');k=int(np.argmax(c));z=y[k:k+len(x)];q=(x*z).sum()/np.sqrt((x*x).sum()*(z*z).sum());print('trecho %.2f-%.2f toca em %.3f igual ao original: %.3f'%(a,b,t-.2+k/16e3,q))
x=L(src,48000);d=np.abs(np.diff(x,2));e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'))[1:-1]+.01;print('estalos suspeitos:',[round(i/48e3,2) for i in np.where(d>9*e)[0]][:20],'clip:',int((abs(x)>.999).sum()))
