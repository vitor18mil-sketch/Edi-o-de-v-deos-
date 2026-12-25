import librosa,numpy as np
from scipy.signal import butter,sosfiltfilt
SR=22050;H=32;BT=60/95
y=librosa.load('opcoes/opcao_3_epica.wav',sr=SR)[0];m=librosa.load('mus/pronta_trap_0.wav',sr=SR)[0]
B=dict(grave=(35,110),medio=(180,900),caixa=(1200,4500),brilho=(6000,10500));E={}
for k,(a,b) in B.items():
    z=sosfiltfilt(butter(4,[a,b],'band',fs=SR,output='sos'),m);e=np.sqrt(np.convolve(z**2,np.ones(256)/256,'same'))[::H];E[k]=e
fr=SR/H
def forca(e,t):   # quanto a energia sobe em volta de t (linear, relativo ao maximo da faixa)
    i=int(t*fr);a=e[max(0,i-int(.05*fr)):max(1,i-int(.012*fr))];b=e[max(0,i-int(.012*fr)):i+int(.05*fr)];return (b.max()-(a.mean() if len(a) else 0))
R={k:np.percentile(e,99.5) for k,e in E.items()}
print('passo (16 avos) x compasso; valor 0-9 = subida de energia');
for k in B:
    print(k)
    for c in range(11):
        print('  %2d '%c,' '.join(''.join('.' if (v:=int(9*max(0,forca(E[k],(c*16+s)*BT/4))/R[k]))<2 else str(min(9,v)) for s in range(i,i+4)) for i in range(0,16,4)))
# golpes achados livremente na mistura, com hora exata
S_=librosa.feature.melspectrogram(y=m,sr=SR,n_fft=1024,hop_length=H*2,n_mels=48);o=np.maximum(0,np.diff(np.sqrt(S_),axis=1)).sum(0);o=np.convolve(o,np.ones(5)/5,'same');T=np.arange(len(o))*H*2/SR
p=librosa.util.peak_pick(o,pre_max=25,post_max=25,pre_avg=60,post_avg=60,delta=.0,wait=25)
print('queda:');
q=[(round(T[i],2),round(T[i]/BT*4-48-64*0,1),round(float(o[i]/o.max()*100))) for i in p if 7.3<T[i]<17.9]
print([(t,'c%d p%.1f'%(int(t/BT/4+.02),(t/BT*4)%16),f) for t,_,f in q if f>=4])
