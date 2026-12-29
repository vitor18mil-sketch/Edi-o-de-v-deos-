# tela: media dos subquadros em luz linear + brilho de tela + grao igual ao do filme; emenda com o filme
import cv2,numpy as np,glob,sys,os
from concurrent.futures import ProcessPoolExecutor as P
os.makedirs('v/fi',exist_ok=True);LT=((np.arange(256)/255.)**2.2).astype('f4');yy,xx=np.mgrid[0:1920,0:1080].astype('f4');V=1-.30*((xx/1080-.5)**2+(yy/1920-.5)**2)*2
def um(n):
    F=sorted(glob.glob(f'v/pu/{n:04d}_*.jpg'));a=np.mean([LT[cv2.imread(f)] for f in F],0)
    t=n/30;m=np.clip((t-8.35)/.42,0,1)          # some o tratamento da tela no mergulho
    s=cv2.resize(a,(270,480),interpolation=3);b=cv2.GaussianBlur(np.maximum(s-.10,0),(0,0),5)*.32+cv2.GaussianBlur(s,(0,0),22)*.10;b=cv2.resize(b,(1080,1920),interpolation=1)
    g=a*mix(1.65,1,m)+b*(1-m)+np.array([.003,.001,.002])*(1-m)
    g=np.clip(g,0,None);g=np.where(g>.8,.8+(1-np.exp(-(g-.8)/.35))*.2,g);o=np.clip(g,0,1)**(1/2.2)*mix(V,np.ones_like(V),m)[...,None]
    o+=(np.random.default_rng(n).random((1920,1080,1))-.5)*.02;cv2.imwrite(f'v/fi/{n:04d}.jpg',np.clip(o*255,0,255).astype('u1'),[1,97])
def mix(a,b,t):return a+(b-a)*t
if __name__=='__main__':
    L=[int(x) for x in sys.argv[1:]] or range(264)
    L=[n for n in L if os.path.exists(f'v/pu/{n:04d}_0.jpg')]
    with P(2) as x:list(x.map(um,L));print(len(L))
