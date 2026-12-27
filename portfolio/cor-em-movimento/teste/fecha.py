import sys,subprocess,cv2,numpy as np
from multiprocessing import Pool
from letras import camada
from rot import FIM
d,o=sys.argv[1:3]
def faz(f):
    cv2.setNumThreads(1);i=cv2.imread(f'{d}/{f:04d}.jp2',-1)[...,:3].astype('f4')/65535.
    if i.shape[0]!=1920:i=cv2.resize(i,(1080,1920),interpolation=cv2.INTER_LINEAR)
    A,c=camada(f);i=i*(1-A[...,None])+c*A[...,None];i=i+np.random.default_rng(f).normal(0,.0035,(1920,1080,1)).astype('f4');return (np.clip(i,0,1)*65535).astype('<u2').tobytes()
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s','1080x1920','-r','24','-i','-','-i','final.wav','-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    with Pool(3) as P:
        for b in P.imap(faz,range(FIM),chunksize=2):p.stdin.write(b)
    p.stdin.close();sys.exit(p.wait())
