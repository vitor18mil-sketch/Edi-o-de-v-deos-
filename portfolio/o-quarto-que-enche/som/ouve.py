# ouve.py PASTA_sfx  (rodar numa pasta que tenha clap/): usa o ouvido de ferramentas-som para escolher
import sys,os,glob,numpy as np,librosa
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../../ferramentas-som');from ouvir import temb,aemb,med
P=dict(bolhas='air bubbles in an aquarium',saida='a big splash of water',fundo='underwater ambience');B=temb(['synthetic electronic noise','cartoon sound effect','low quality distorted recording','human voice','music','explosion','rain or static noise'])
T=temb(list(P.values()))
for i,k in enumerate(P):
    for f in sorted(glob.glob(f'{sys.argv[1]}/{k}_*.mp3')):y,_=librosa.load(f,sr=48000);v=aemb(y);m=med(y,48000);print(os.path.basename(f),'parece %.2f'%(v@T[i]),'ruim %.2f'%(B@v).max(),['sint','cartoon','ruim','voz','musica','explosao','chiado'][(B@v).argmax()],'pico %.2fs toques %d fundo %.0f brilho %.0f rms %.0f'%(m[1],m[3],m[4],m[5],20*np.log10(np.sqrt((y**2).mean())+1e-6)))
