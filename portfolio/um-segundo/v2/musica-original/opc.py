import sys,numpy as np;from scipy.io import wavfile
s=open('som.py').read();i=s.index("def ef(");k=s.index("wavfile.write('som.wav'")
import librosa,pyloudnorm as pl;from scipy.signal import butter,sosfilt
SR=48000;N=int(834/30*SR);n,o=sys.argv[1:];x=wavfile.read(f'mus/pronta_{n}.wav')[1].T.astype('f8')/32768;m=x.copy();me=pl.Meter(SR);assert x.shape[1]==N
exec(s[i:k]);wavfile.write(f'opcoes/{o}.wav',SR,(x.T*32767).astype('i2'));print(o,'LUFS %.1f pico %.1f'%(me.integrated_loudness(x.T),20*np.log10(abs(x).max())))
