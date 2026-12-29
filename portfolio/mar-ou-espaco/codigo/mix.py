import librosa,numpy as np,soundfile as sf,pyloudnorm as pl
SR=48000;y,_=librosa.load('mus/c1.mp3',sr=SR,mono=False);B=int(2.5*SR);mo=y.mean(0)
o=librosa.onset.onset_strength(y=mo,sr=SR,hop_length=128);t=np.arange(len(o))*128/SR
for a in(0,2,5,8,10):print('compasso',a,'batida em ms',round(1000*max((o[np.searchsorted(t,a*2.5+p+np.arange(0,2.4,.625))].mean(),p) for p in np.arange(0,.12,.002))[1]))
OFF=.036
y=np.pad(y,((0,0),(4800,0)));o0=4800+int(OFF*SR)-int(.006*SR);bar=lambda k:y[:,o0+k*B-1200:o0+(k+1)*B+1200]
seq=[2,3,4,5,6,7,8,9,10,11,0,1];N=12*B;m=np.zeros((2,N));w=np.ones(B+2400);r=np.linspace(0,1,2400);w[:2400]=r;w[-2400:]=1-r
for i,k in enumerate(seq):m[:,(np.arange(B+2400)+i*B-1200)%N]+=bar(k)*w      # vizinhos naturais somam 1: sem costura
T=np.arange(N)/SR;m*=10**(np.interp(T,[0,12.4,12.7,14.7,14.95,15,25,30],[-.8,-.8,3.6,3.6,0,.8,.8,-.8])/20)
def acaba(m,al=-15.,teto=-2.6):
    import pedalboard as pb
    X=np.concatenate([m[:,-5*SR:],m,m[:,:5*SR]],1).astype('f4')
    X=pb.Pedalboard([pb.HighpassFilter(32),pb.LowShelfFilter(75,-2.5),pb.PeakFilter(420,1.5,.7),pb.PeakFilter(2400,1.5,.7),pb.HighShelfFilter(7000,1.8),pb.Compressor(-20,1.8,12,180)])(X,SR)
    for _ in range(4):
        L=pl.Meter(SR).integrated_loudness(X[:,5*SR:-5*SR].T);X=X*10**((al-L)/20);k=10**(teto/20);pk=np.maximum(np.abs(X).max(0),1e-9);g=np.minimum(1,k/pk);from_=int(.005*SR)
        from scipy.ndimage import minimum_filter1d,uniform_filter1d
        g=uniform_filter1d(minimum_filter1d(g,2*from_+1),from_);X=(X*g).astype('f4')
    X=X[:,5*SR:-5*SR];print('LUFS',round(pl.Meter(SR).integrated_loudness(X.T),2),'pico',round(20*np.log10(np.abs(X).max()),2));return X
m=acaba(m,-15.,-2.6);sf.write('mus/final.wav',m.T,SR,'PCM_24')
print([round(float(20*np.log10(np.sqrt((m[:,k*B:(k+1)*B]**2).mean()))),1) for k in range(12)],'emenda',float(abs(m[:,0]-m[:,-1]).max()))
