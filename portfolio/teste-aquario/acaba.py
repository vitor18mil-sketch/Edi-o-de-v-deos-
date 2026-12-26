# acabamento: raios de luz na agua, brilho da gelatina, cor e grao.  acaba.py entrada saida [ini fim]
import cv2,numpy as np,sys,os,glob
e,s=sys.argv[1:3];os.makedirs(s,exist_ok=True);T,FPS=6,24;W,H=1080,1920;cv2.setNumThreads(1)
fs=sorted(glob.glob(e+'/????.png'));k,n=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>3 else (0,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.random.default_rng(2);ON=[(r.integers(5,46),r.integers(-3,4),r.random()*6.28) for _ in range(16)]
def bl(a,q):
    d=max(1,int(q/5));b=cv2.resize(a,(W//d,H//d),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(b,(0,0),q/d),(W,H),interpolation=cv2.INTER_LINEAR)
for a in fs[k::n]:
    f=int(os.path.basename(a)[:4]);t=f/FPS/T*2*np.pi;I=cv2.imread(a,-1)[...,:3].astype(np.float32)/65535
    if I.shape[1]!=W:
        I=np.clip(cv2.resize(I,(W,H),interpolation=cv2.INTER_LANCZOS4),0,1);I=np.clip(I+.28*(I-cv2.GaussianBlur(I,(0,0),1.6)),0,1)
    q=np.array([float(v) for v in open(a[:-4]+'.txt').read().split()]);wq=1.
    if len(q)>12:wq=q[-1]                                # dois lugares com raios: aquario e, com peso wq, o quarto cheio
    def raios(q):
        q=q.reshape(-1,2)*[W,-H]+[0,H]
        x0,x1=q[3,0],q[2,0];yt,yb=q[4,1],q[0,1];m=np.clip((xx-x0-6)/14,0,1)*np.clip((x1-6-xx)/14,0,1)*np.clip((yy-yt)/60,0,1)
        # raios: leque que sai de um ponto acima do tanque
        an=(xx-W*.52)/(yy+900);R=sum(np.sin(an*6.28*o*1.5+v*t+p)/(1+i*.05) for i,(o,v,p) in enumerate(ON))/len(ON)**.5
        R=np.clip(R*.8+.12,0,2)**1.7*m*np.clip(1-(yy-yt)/(yb-yt)*1.02,0,1)**1.15;R=cv2.GaussianBlur(R,(0,0),4)
        return R
    R=raios(q[:12])*(1. if len(q)==12 else 1-wq)
    if len(q)>12 and wq>.003:R=R+raios(q[12:24])*wq
    P=I+R[...,None]*np.array([.23,.19,.055],np.float32)*(1-I)
    # brilho so no que acende
    L=np.clip(I-.42,0,1)*np.clip((I.max(2)-I.min(2))*2.4,.15,1)[...,None];P=1-(1-P)*(1-np.clip(bl(L,9)*.55+bl(L,34)*.75+bl(L,120)*.8,0,.9))
    Y=P@np.array([.11,.59,.30],np.float32);P=Y[...,None]+(P-Y[...,None])*1.20;P=np.clip(P,0,1);P=P*P*(3-2*P)*.35+P*.65
    v=1-.22*(((xx/W-.5)/.62)**2+((yy/H-.5)/.70)**2);P*=v[...,None];g=np.random.default_rng(f).normal(0,1,(H//2,W//2)).astype(np.float32);P+=cv2.resize(g,(W,H))[...,None]*.010
    cv2.imwrite(f'{s}/{f:04d}.png',(np.clip(P,0,1)*255+np.random.default_rng(1).random((H,W,1))-.5).round().clip(0,255).astype(np.uint8))
