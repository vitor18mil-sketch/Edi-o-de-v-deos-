import cv2,numpy as np,subprocess,sys,glob
B='/tmp/claude-0/s/699197924864/scratchpad/pd/';rng=np.random.default_rng(3);W,H=1080,1920
g=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f4'),(0,0),.8) for _ in range(6)];g=[x/x.std() for x in g]
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.20*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2,0,1)[...,None]
def q(f):
    i=cv2.imread(f'{B}f/{f:04d}.png',-1)
    if i is None:return None
    i=cv2.resize(i[...,:3].astype('f4')/65535,(W,H),interpolation=cv2.INTER_LANCZOS4);i=i+.45*(i-cv2.GaussianBlur(i,(0,0),1.3));i=np.clip(i,0,1)
    # abertura mais clara (celular de dia): levanta a luz e volta ao normal ate o quadro 52
    t=np.clip((f-30)/32,0,1);k=1-t*t*(3-2*t) if f<64 else 0
    if k>0:i=1-(1-i)**(1+3.4*k);i=i**(1-.24*k)
    b=cv2.resize(np.clip(i-.62,0,1),(W//4,H//4),interpolation=3);b=cv2.GaussianBlur(b,(0,0),5)*.5+cv2.GaussianBlur(b,(0,0),20)*.5;i=1-(1-i)*(1-.55*cv2.resize(b,(W,H)))
    L=cv2.imread(f'{B}l/{f:04d}.png',-1) if f>=112 else None
    if L is not None:
        L=L.astype('f4')/65535;m=np.clip(cv2.GaussianBlur(L[...,3],(0,0),.7)*1.25,0,1)[...,None];o=L[...,3]>.99;q0=o.sum(1);r_=np.where(q0>0)[0];cr=(L[...,:3]*o[...,None]).sum(1)[r_]/q0[r_,None];c=cr[np.abs(np.arange(H)[:,None]-r_[None]).argmin(1)][:,None,:];c=np.maximum(c,.86*c/c.max(-1,keepdims=True));i=i*(1-m)+c*m
    i=i*vg;l=i.mean(2,keepdims=True);n=g[f%6];n=np.roll(n,(f*137%H,f*71%W),(0,1))[...,None]
    return np.uint8(np.clip(i+n*(.006+.016*np.sqrt(l)*(1-l)),0,1)*255+.5)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',B+'mix.wav','-c:v','libx264','-crf',sys.argv[2],'-preset','medium','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
    u=None
    for f in range(192):
        i=q(f);u=i if i is not None else u;p.stdin.write(u.tobytes())
    p.stdin.close();p.wait()
