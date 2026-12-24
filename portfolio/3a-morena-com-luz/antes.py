import cv2,numpy as np
L=np.float32([.11,.59,.30]);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
sm=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def antes(f,mao):
    """fio claro volta ao castanho fosco: mesma textura e mesma luz. Só ficam de fora a mão e a parede branca."""
    Y=f@L;croma=G((f[...,2]-f[...,0]),3);w=(1-G(np.float32(mao),3.5))*(1-sm(Y,.60,.80)*(1-sm(croma,.10,.22)))
    n=1.22*Y**1.04/(1+1.35*Y)+.004;t=n[...,None]*np.float32([.80,.95,1.16])
    return f*(1-w[...,None])+t*w[...,None]
if __name__=='__main__':
    o=[]
    for i in(10,18,24,34,42,48):
        f=np.float32(cv2.resize(cv2.imread(f'x/c/{i:04d}.png')[:,292:900],(1080,1920),interpolation=4))/255;m=np.float32(cv2.resize(cv2.imread(f'r/m/{i:04d}.png',0),(1080,1920)))/255
        o.append(cv2.resize(np.uint8(np.clip(antes(f,m),0,1)*255),None,fx=.4,fy=.4,interpolation=3))
    cv2.imwrite('t.jpg',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]))
