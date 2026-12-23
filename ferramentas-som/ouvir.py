# escuta: compara cada som com descrições (CLAP) e mede ataque, chiado de fundo e cauda
import numpy as np,librosa,onnxruntime as ort,glob,json,sys,collections
from tokenizers import Tokenizer
so=ort.SessionOptions();so.intra_op_num_threads=2
A=ort.InferenceSession('clap/audio_model_quantized.onnx',so);X=ort.InferenceSession('clap/text_model_quantized.onnx',so);tk=Tokenizer.from_file('clap/tokenizer.json')
def temb(ts):
    r=[]
    for t in ts:
        e=tk.encode(t);d={'input_ids':np.int64([e.ids]),'attention_mask':np.int64([e.attention_mask])};v=X.run(None,{i.name:d[i.name] for i in X.get_inputs()})[0][0];r.append(v/np.linalg.norm(v))
    return np.array(r)
fb=librosa.filters.mel(sr=48000,n_fft=1024,n_mels=64,fmin=50,fmax=14000,norm='slaney',htk=False)
def aemb(y):
    n=480000;y=np.tile(y,max(1,n//len(y)))[:n];y=np.pad(y,(0,n-len(y)));S=abs(librosa.stft(y,n_fft=1024,hop_length=480,window='hann'))**2;m=10*np.log10(np.maximum(1e-10,fb@S)).T.astype('f4');v=A.run(None,{A.get_inputs()[0].name:m[None,None]})[0][0];return v/np.linalg.norm(v)
def med(y,sr):
    e=librosa.feature.rms(y=y,frame_length=256,hop_length=64)[0]+1e-7;p=e.argmax();lim=e[p]*.1;a=p
    while a>0 and e[a]>lim:a-=1
    f=p
    while f<len(e)-1 and e[f:f+40].max()>lim:f+=1
    on=len(librosa.onset.onset_detect(y=y,sr=sr,delta=.25));h=lambda k:k*64/sr;fundo=20*np.log10(np.percentile(e,8)/e[p]);c=librosa.feature.spectral_centroid(y=y,sr=sr)[0].mean()
    return h(a),h(p),h(f),on,fundo,c
if __name__=='__main__':
    P=dict(giro='a wheel spinning',chiado='car brakes squealing',tranco='a heavy metallic thunk',parafusa='pneumatic impact wrench in a car workshop',porcas='metal nuts falling on the floor',tiraroda='removing a car wheel',desmonta='heavy metal mechanical parts moving',clique='a ratchet click',ar='a whoosh',ar2='a swish whoosh',cai='a piece of metal dropped on a table',nova='a metal part placed on a table',encaixa='a metal part snapping into place',pinca='a heavy metal clunk',roda='a heavy tire hitting something',torque='a metal click',pneu='a tire bouncing on the floor',toque='a soft pop interface sound')
    ks=list(P);T=temb([P[k] for k in ks]);B=temb(['synthetic electronic noise','cartoon sound effect','low quality distorted recording','human voice','music','explosion'])
    R={}
    for i,k in enumerate(ks):
        for f in sorted(glob.glob(f'b/{k}_*.mp3')):
            y,sr=librosa.load(f,sr=48000);v=aemb(y);R[f]=[float(v@T[i]),float((B@v).max()),['sint','cartoon','ruim','voz','música','explosão'][(B@v).argmax()],int((T@v>v@T[i]).sum())]+[float(z) for z in med(y,sr)]
            r=R[f];print(f'{f[2:-4]:12s} parece {r[0]:.2f} ruim {r[1]:.2f} {r[2]:8s} posto {r[3]+1:2d} | ini {r[4]:.2f} pico {r[5]:.2f} fim {r[6]:.2f} toques {int(r[7])} fundo {r[8]:.0f} brilho {r[9]:.0f}')
    json.dump(R,open('escuta.json','w'))
