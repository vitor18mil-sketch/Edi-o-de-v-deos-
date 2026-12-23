import numpy as np,subprocess as sp,soundfile as sf
from scipy.ndimage import uniform_filter1d as uf,maximum_filter1d as mf
R=48000;D=23.7;N=int(D*R)
def ld(f,af='anull'):
  x=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2);return x.copy()
db=lambda d:10**(d/20)
def put(b,x,t,g=0,pan=0):
  i=int(t*R)
  if i<0:x=x[-i:];i=0
  x=x[:max(0,N-i)]*db(g)*np.array([1-max(0,pan),1+min(0,pan)]);b[i:i+len(x)]+=x
vo=np.zeros((N,2));put(vo,ld('vo/lB.mp3','atempo=1.1,highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.1:g=3.5,equalizer=f=9500:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=4:attack=4:release=90:makeup=5'),.05)
vo*=db(-15)/np.sqrt((vo[np.abs(vo[:,0])>.02]**2).mean())
S={k:ld(f'au/{k}.mp3') for k in('whoosh','whoosh2','pop','splat','boom','sizzle','stretch','crunch','fizz','ding','slide')}
for k in S:
  S[k]/=max(1e-4,np.abs(S[k]).max());e=np.abs(S[k]).max(1);i=int(np.argmax(e>.12)) if k not in('whoosh','whoosh2') else 0;S[k]=S[k][i:]
fx=np.zeros((N,2));pk={k:np.argmax(uf(np.abs(S[k]).max(1),600))/R for k in('whoosh','whoosh2')}
w=lambda t,g=-13,k='whoosh',p=0:put(fx,S[k],t-pk[k],g,p)      # pico do whoosh no corte
A=lambda k,t,g=-12,p=0:put(fx,S[k],t,g,p)
w(.3,-14);A('splat',.44,-9);A('boom',.44,-9);w(1.07,-17,p=.3);A('pop',1.06,-15);w(1.98,-11,'whoosh2');A('slide',2.32,-14);w(2.5,-15)
A('pop',2.74,-10,-.3);A('pop',3.04,-9,.3);w(3.4,-12);A('boom',3.34,-13);w(4.66,-16);A('splat',4.7,-14);A('pop',5.46,-9,-.3);A('splat',5.47,-15,-.3);A('pop',6.12,-9,.3);w(6.1,-17)
w(6.95,-12,'whoosh2');A('stretch',7.12,-8);A('sizzle',7.0,-15);w(7.88,-13);w(8.36,-11,'whoosh2');A('boom',8.42,-10)
w(9.54,-16);A('splat',9.6,-11);w(10.34,-13);A('crunch',10.5,-5);A('boom',10.5,-13);w(11.4,-12);A('sizzle',11.4,-14);A('pop',11.4,-13);w(12.68,-11,'whoosh2')
w(12.98,-15,p=-.4);w(13.1,-15,p=.4);A('boom',13.8,-6);A('splat',13.8,-8);w(14.88,-14);w(15.16,-15);A('pop',15.14,-13);w(16.12,-14);A('splat',16.1,-14);w(17.06,-14);A('stretch',17.1,-11);w(17.95,-15);A('boom',18.02,-11);w(18.12,-11,'whoosh2');A('slide',18.28,-14)
A('pop',18.64,-10,.3);A('fizz',18.68,-9);w(19.68,-12);A('pop',19.78,-8);A('boom',19.8,-13);w(20.42,-13);A('pop',20.56,-11);w(21.12,-11,'whoosh2')
for i in range(5):A('pop',21.11+i*.045,-17,(i-2)*.2)
A('boom',21.16,-9);A('ding',21.73,-9);A('splat',21.73,-14);A('pop',22.0,-11)
mu=np.zeros((N,2));put(mu,ld('au/m2.mp3','equalizer=f=2800:t=q:w=.9:g=-3'),-.0);mu*=db(-17)/np.sqrt((mu**2).mean());f=np.linspace(1,0,int(.5*R));mu[-len(f):]*=f[:,None]
env=uf(mf((np.abs(vo).max(1)>.03).astype(float),int(.16*R)),int(.14*R));mu*=db(1.5-6.5*env)[:,None]
m=vo+fx*.95+mu;sf.write('au/raw.wav',np.tanh(m*.9)/.95,R,subtype='FLOAT')
sp.run('ffmpeg -v error -y -i au/raw.wav -af "loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000" -ar 48000 -c:a pcm_s16le au/mix.wav && ffmpeg -i au/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"',shell=True)
sf.write('au/v16.wav',m.mean(1)[::3]*.7,16000)
r=lambda x:20*np.log10(np.sqrt((x[env>.8]**2).mean()));print('voz/musica/fx durante voz dB',r(vo).round(1),r(mu).round(1),r(fx).round(1))
