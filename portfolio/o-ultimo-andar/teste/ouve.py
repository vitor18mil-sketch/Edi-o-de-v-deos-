import sys,os,glob,numpy as np,librosa
D=os.getcwd();os.chdir('../sfx');sys.path.insert(0,'.');from ouvir import temb,aemb;os.chdir(D)
Q=dict(botao='a metal button click',ding='a single elevator bell ding',porta='elevator doors sliding open',fecha='elevator doors closing with a thud',lava='a volcano erupting with roaring lava',neve='strong winter wind',nuvem='wind in open sky',motor='humming inside an elevator')
r=temb(['noisy distorted low quality recording'])[0]
for n,t in Q.items():
    e=temb([t])[0]
    for f in sorted(glob.glob(f's/{n}_*.mp3')):
        y,sr=librosa.load(f,sr=48000);v=aemb(y);k=int(abs(y).argmax());en=librosa.onset.onset_strength(y=y,sr=sr,hop_length=480);print(f[2:-4],f'{v@e:.2f} ruim {v@r:.2f} pico {abs(y).max():.2f} em {k/sr:.2f} ataque {en.argmax()/100:.2f} brilho {librosa.feature.spectral_centroid(y=y,sr=sr).mean():.0f}')
q=temb(['massive epic cinematic hip hop drop','light bossa nova elevator music','cheap distorted music'])
for f in sorted(glob.glob('m/*.mp3')):
    y,sr=librosa.load(f,sr=48000);a=q@aemb(y[:4*sr]);b=q@aemb(y[4*sr:]);rm=librosa.feature.rms(y=y,frame_length=24000,hop_length=24000,center=False)[0]
    on=librosa.onset.onset_detect(y=y[int(3.7*sr):int(4.6*sr)],sr=sr,units='time',hop_length=128)+3.7
    bt=librosa.beat.beat_track(y=y,sr=sr,start_bpm=120)[0];print(f,'intro',a.round(2),'drop',b.round(2),'bpm',np.round(bt,1),'ataques',on.round(3),'\n  ',np.round(20*np.log10(rm+1e-5)).astype(int))
