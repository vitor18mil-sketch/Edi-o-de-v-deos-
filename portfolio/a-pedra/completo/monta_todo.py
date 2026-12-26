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
def q(f):
    i=leva(f)
    if i is None:return None
    t=np.clip((f-14)/26,0,1);k=1-t*t*(3-2*t) if f<64 else 0
    if k>0:i=1-(1-i)**(1+1.5*k);i=i**(1-.16*k)
    i=i+.20*i*(1-i)**2*np.clip(i.max(2,keepdims=True)/.03,0,1)                # meios-tons um pouco mais claros, preto igual
    b=cv2.resize(np.clip(i-.62,0,1),(W//4,H//4),interpolation=3);b=cv2.GaussianBlur(b,(0,0),5)*.5+cv2.GaussianBlur(b,(0,0),20)*.5;i=1-(1-i)*(1-.40*cv2.resize(b,(W,H)))
    i=i*vg
    L=cv2.imread(f'{B}{LT}/{f:04d}.png',-1)
    if L is not None:
        L=L.astype('f4')/65535;L=cv2.resize(L,(W,H),interpolation=cv2.INTER_CUBIC) if L.shape[1]!=W else L;L=np.clip(L,0,1);a=L[...,3:];rgb=L[...,:3];n_=np.clip(rgb.max(2,keepdims=True),0,1);pm=rgb*a
        halo=cv2.GaussianBlur(cv2.resize(pm,(W//4,H//4),interpolation=3),(0,0),9);i=1-(1-i)*(1-.07*np.clip(cv2.resize(halo,(W,H)),0,1));i=i*(1-a*n_)+pm
    i=np.clip(i,0,1)
    l=i.mean(2,keepdims=True);n=g[f%6];n=np.roll(n,(f*137%H,f*71%W),(0,1))[...,None];i=i+n*(.004+.010*np.sqrt(l)*(1-l))
    if PREV:cv2.putText(i,'PREVIA - baixa qualidade',(40,1560),0,1.0,(.6,.6,.6),2,cv2.LINE_AA)
    return np.uint8(np.clip(i,0,1)*255+.5)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',B+'mix_todo.wav','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf',sys.argv[2],'-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
    u=None
    for f in range(528):
        i=q(f);u=i if i is not None else u;p.stdin.write(u.tobytes())
    p.stdin.close();p.wait()
