# fecha3.py pasta saida [de ate] : montagem final com as correcoes (3 processos)
import sys,subprocess,cv2,numpy as np
from multiprocessing import Pool
from cor_final import *
d,o=sys.argv[1:3];AB=48;de,ate=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,FIM+AB)
def faz(g):
    cv2.setNumThreads(1);i=abert(d,g) if g<AB else compor(d,g-AB)
    i=i+np.random.default_rng(g).normal(0,.0032,(1920,1080,1)).astype('f4');return (np.clip(i,0,1)*65535).astype('<u2').tobytes()
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr48le','-s','1080x1920','-r','24','-i','-','-ss',str(de/24),'-i','final.wav','-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    with Pool(3) as P:
        for b in P.imap(faz,range(de,ate),chunksize=2):p.stdin.write(b)
    p.stdin.close();sys.exit(p.wait())
