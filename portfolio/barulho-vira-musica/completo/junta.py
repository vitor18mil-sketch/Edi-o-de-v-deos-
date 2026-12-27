# junta.py pasta quadro -> imagem do quadro com as faixas no lugar
import cv2,numpy as np
from roteiro import *
def quadro(d,f,fl=-1):
    r=None
    for a,b,e in faixas(f):
        i=cv2.imread(f'{d}/{e}/{f:04d}.png',fl)[...,:3];h,w=i.shape[:2]
        if r is None:r=np.zeros((h,w,3),'f4');mx_=65535. if i.dtype==np.uint16 else 255.
        x=np.arange(w);m=np.clip(x+1-a*w,0,1)*np.clip(b*w-x,0,1);r+=i.astype('f4')/mx_*m[None,:,None]
    return r
