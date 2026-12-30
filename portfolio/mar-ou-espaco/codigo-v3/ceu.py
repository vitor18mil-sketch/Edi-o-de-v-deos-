# céu inteiro (nebulosa calculada), 8192x4096, luz linear
import numpy as np,cv2,time
from numba import njit,prange
from nz import *
def hx(h):return (np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.)**2.2
CO=np.array([hx(c) for c in('04161d','0b5563','1c9fb0','243f9e','6a2aa8','c43a78','ff7a2e','ffd08a')])
@njit(fastmath=True,cache=True,inline='always')
def ss(a,b,x):
    x=(x-a)/(b-a);x=0. if x<0 else(1. if x>1 else x);return x*x*(3-2*x)
@njit(parallel=True,fastmath=True,cache=True)
def ceu(W,H,CO):
    o=np.zeros((H,W,3),np.float32)
    for j in prange(H):
        el=np.pi*(.5-(j+.5)/H);ce=np.cos(el);z=np.sin(el)
        for i in range(W):
            az=2*np.pi*(i+.5)/W;x=ce*np.cos(az);y=ce*np.sin(az)
            q1=fbm(x*1.6+3,y*1.6,z*1.6,5);q2=fbm(x*1.6-9,y*1.6+5,z*1.6,5);q3=fbm(x*1.6,y*1.6-7,z*1.6+4,5)
            X=x*1.5+q1*1.7;Y=y*1.5+q2*1.7;Z=z*1.5+q3*1.7
            d=fbm(X,Y,Z,9)*1.25+.30               # corpo da nuvem
            f=rid(X*1.5+4,Y*1.5,Z*1.5,9)            # filamentos
            f2=rid(X*5+q2*3,Y*5+q3*3,Z*5+1,7);p=fbm(X*2.2-3,Y*2.2+8,Z*2.2,8)*1.4+.5       # poeira escura
            b=ss(.12,.85,d);fl=ss(.45,.95,f)
            h=fbm(x*.9+q2*.8+11,y*.9+q3*.8,z*.9+q1*.8,4)*2.1+.42+.10*z      # matiz: frio -> violeta -> quente
            h=min(.999,max(0.,h));k=h*5;n=int(k);u=k-n
            lum=b*(.22+1.25*fl*fl+1.15*f2*f2*(.3+fl))*(.12+.88*ss(.2,.62,p))
            br=ss(.5,.95,d)*fl*(.4+1.4*f2)*ss(.25,.7,p)
            for c in range(3):
                a=CO[1+n,c]*(1-u)+CO[2+n,c]*u
                o[j,i,c]=CO[0,c]*(.28+.5*b)+a*lum*.95+br*(CO[2,c]*.35 if h<.45 else CO[7,c]*.75)*1.15
    return o
if __name__=='__main__':
    t=time.time();c=ceu(8192,4096,CO).astype('f2');np.save('ceu32.npy',c.astype('f4'));print(time.time()-t,c.mean((0,1)))
    v=cv2.resize(c.astype('f4'),(2048,1024),interpolation=3);v=1-np.exp(-v*2.2);cv2.imwrite('ceu.jpg',np.clip(v[...,::-1],0,1)**(1/2.2)*255)
    v=c[1700:2700,3000:4600].astype('f4');v=1-np.exp(-v*2.2);cv2.imwrite('ceuz.jpg',np.clip(v[...,::-1],0,1)**(1/2.2)*255)
