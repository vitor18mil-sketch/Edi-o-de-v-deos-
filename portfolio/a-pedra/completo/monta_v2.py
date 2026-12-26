import cv2,numpy as np,subprocess,sys,glob
B='/tmp/claude-0/s/699197924864/scratchpad/pd/';rng=np.random.default_rng(3);W,H=1080,1920
g=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f4'),(0,0),.8) for _ in range(6)];g=[x/x.std() for x in g]
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.20*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2,0,1)[...,None]
from PIL import Image,ImageDraw,ImageFont
from os import environ as E_
D=E_.get('PASTA','pv');PREV=E_.get('PREVIA')=='1';FO='/tmp/claude-0/s/699197924864/scratchpad/us/fo/'
ez=lambda x:(lambda t:t*t*(3-2*t))(float(np.clip(x,0,1)));eo=lambda x:1-(1-float(np.clip(x,0,1)))**3
LT=E_.get('LETRAS','so')
def leva(f):
    i=cv2.imread(f'{B}{D}/{f:04d}.jp2',-1)
    if i is None:i=cv2.imread(f'{B}{D}/{f:04d}.png',-1)
    if i is None:return None
    i=i[...,:3].astype('f4')/(65535 if i.dtype==np.uint16 else 255)
    if i.shape[1]!=W:i=cv2.resize(i,(W,H),interpolation=cv2.INTER_LANCZOS4)
    return np.clip(i,0,1)
# V2: tempo novo (n) -> quadro renderizado (f) e quadro das letras (l)
def mapa(n):
    if n<32:f=n+32
    elif n<48:f=64+2*(n-32)
    elif n<64:f=n+48
    elif n<400:f=n+64
    else:f=n+48                                    # a logo entra um tempo depois: usa os quadros 448 em diante
    l=None
    if 16<=n<64:l=min(112+n-16,127)
    elif 64<=n:l=f
    return f,l
DESCE=230                                          # o planeta desce para a frase caber no preto acima dele
def existe(p,f):
    import os
    return os.path.exists(f'{B}{p}/{f:04d}.jp2') or os.path.exists(f'{B}{p}/{f:04d}.png')
def q(n):
    global D
    f,lf=mapa(n);nova=324<=n<400;d0=D;D='fin_v2' if nova and existe('fin_v2',f) else d0
    i=leva(f);D=d0
    if i is None:return None
    if n<32:i=np.concatenate([np.zeros((DESCE,W,3),'f4')+i[:6].mean((0,1)),i[:-DESCE]])
    t=np.clip((f-14)/26,0,1);k=1-t*t*(3-2*t) if f<64 else 0
    if k>0:i=1-(1-i)**(1+1.5*k);i=i**(1-.16*k)
    i=i+.20*i*(1-i)**2*np.clip(i.max(2,keepdims=True)/.03,0,1)                # meios-tons um pouco mais claros, preto igual
    b=cv2.resize(np.clip(i-.62,0,1),(W//4,H//4),interpolation=3);b=cv2.GaussianBlur(b,(0,0),5)*.5+cv2.GaussianBlur(b,(0,0),20)*.5;i=1-(1-i)*(1-.40*cv2.resize(b,(W,H)))
    i=i*vg
    L=None if lf is None else cv2.imread(f'{B}{"let_v2" if nova else LT}/{lf:04d}.png',-1)
    if L is not None:
        L=L.astype('f4')/65535;L=cv2.resize(L,(W,H),interpolation=cv2.INTER_CUBIC) if L.shape[1]!=W else L;L=np.clip(L,0,1);a=L[...,3:];rgb=L[...,:3];n_=np.clip(rgb.max(2,keepdims=True),0,1);pm=rgb*a
        halo=cv2.GaussianBlur(cv2.resize(pm,(W//4,H//4),interpolation=3),(0,0),9);i=1-(1-i)*(1-.07*np.clip(cv2.resize(halo,(W,H)),0,1));i=i*(1-a*n_)+pm
    i=np.clip(i,0,1)
    l=i.mean(2,keepdims=True);gn=g[f%6];gn=np.roll(gn,(f*137%H,f*71%W),(0,1))[...,None];i=i+gn*(.004+.010*np.sqrt(l)*(1-l))
    if PREV:cv2.putText(i,'PREVIA - baixa qualidade',(40,1560),0,1.0,(.6,.6,.6),2,cv2.LINE_AA)
    return np.uint8(np.clip(i,0,1)*255+.5)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',B+'mix_v2.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf',sys.argv[2],'-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
    u=None
    for f in range(464):
        i=q(f);u=i if i is not None else u;p.stdin.write(u.tobytes())
    p.stdin.close();p.wait()
