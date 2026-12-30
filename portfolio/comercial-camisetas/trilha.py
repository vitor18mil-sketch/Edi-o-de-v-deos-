# "Cat Walk" (Arulo, Mixkit): 6 batidas de subida + 6 compassos cheios + final original da propria musica
import librosa,numpy as np,soundfile as sf,subprocess as sp
sr=48000;y,_=librosa.load('mus/cat.wav',sr=sr,mono=False);b=60/130;D=88.6304
# ajuste fino: acha o ataque real perto da grade e a melhor fase da emenda
m=y.mean(0);ini=D-6*b;c1=D+24*b;c2=240*b+.015
def seg(t,n):i=int(round(t*sr));return m[i:i+n]
n=int(1.2*sr);a=seg(c1-1.2,n);best=max(((np.dot(a,q)/np.linalg.norm(a)/np.linalg.norm(q)),k) for k in range(-900,901,2) for q in[seg(c2-1.2+k/sr,n)]);print('fase',best)
k=best[1]/sr if best[0]>.6 else 0;x=int(.012*sr);pre=int(.010*sr);T=16.9;N=int(T*sr);A=y[:,int(ini*sr):int(c1*sr)-pre];Bq=y[:,int((c2+k)*sr)-pre-x:];Bq=Bq[:,:N-A.shape[1]+x]
f=np.linspace(0,1,x);o=np.zeros((2,N));o[:,:A.shape[1]]=A;j=A.shape[1]-x;o[:,j:j+x]=A[:,-x:]*np.cos(f*np.pi/2)+Bq[:,:x]*np.sin(f*np.pi/2);o[:,j+x:]=Bq[:,x:x+N-j-x]
o[:,:int(.02*sr)]*=np.linspace(0,1,int(.02*sr));q=int(.9*sr);o[:,-q:]*=np.cos(np.linspace(0,np.pi/2,q))**1.2
# a subida entra um pouco mais presente (no celular sumia)
g=np.interp(np.arange(N)/sr,[0,6*b-.35,6*b-.02,T],[10**(5/20),10**(4/20),1,1]);o=o*g
sf.write('mus/tr0.wav',o.T,sr)
def lufs(f):
    r=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;s=r[r.rindex('Summary'):];g=lambda k:float(s.split(k)[1].split()[0]);return g('I:'),g('Peak:')
i,p=lufs('mus/tr0.wav');print('antes',i,p);ga=-14.6-i
sp.run(['ffmpeg','-v','error','-y','-i','mus/tr0.wav','-af',f'volume={ga}dB,alimiter=limit=0.74:attack=4:release=90:level=false','-ar','48000','mus/trilha.wav']);print('depois',lufs('mus/trilha.wav'))
z,_=librosa.load('mus/trilha.wav',sr=sr);r=librosa.feature.rms(y=z,frame_length=9600,hop_length=int(sr*b/2))[0];print((r*100).round(0).astype(int))
w=np.abs(np.diff(z))[int((6*b+24*b-.05)*sr):int((6*b+24*b+.05)*sr)];print('estalo na emenda',w.max().round(3),'maximo do resto',np.abs(np.diff(z)).max().round(3))
e=librosa.onset.onset_strength(y=z,sr=sr,hop_length=480)
for nn in list(range(0,25,2))+[20.5,22.5,23]:
    c=int((6*b+nn*b)*100);print(nn,(e[c-6:c+7].argmax()-6)*10,'ms',e[c-6:c+7].max().round(1),end=' | ')
