import numpy as np
from numba import njit,prange
_p=np.random.default_rng(5).permutation(256).astype(np.int32);PM=np.concatenate([_p,_p])
@njit(fastmath=True,cache=True,inline='always')
def _g(h,x,y,z):
    h&=15;u=x if h<8 else y;v=y if h<4 else(x if h==12 or h==14 else z)
    return (u if h&1==0 else -u)+(v if h&2==0 else -v)
@njit(fastmath=True,cache=True)
def pn(x,y,z):
    X=int(np.floor(x));Y=int(np.floor(y));Z=int(np.floor(z));x-=X;y-=Y;z-=Z;X&=255;Y&=255;Z&=255
    u=x*x*x*(x*(x*6-15)+10);v=y*y*y*(y*(y*6-15)+10);w=z*z*z*(z*(z*6-15)+10)
    A=PM[X]+Y;AA=PM[A&255]+Z;AB=PM[(A+1)&255]+Z;B=PM[(X+1)&255]+Y;BA=PM[B&255]+Z;BB=PM[(B+1)&255]+Z
    a=_g(PM[AA&255],x,y,z);b=_g(PM[BA&255],x-1,y,z);c=_g(PM[AB&255],x,y-1,z);d=_g(PM[BB&255],x-1,y-1,z)
    e=_g(PM[(AA+1)&255],x,y,z-1);f=_g(PM[(BA+1)&255],x-1,y,z-1);g=_g(PM[(AB+1)&255],x,y-1,z-1);h=_g(PM[(BB+1)&255],x-1,y-1,z-1)
    a+=u*(b-a);c+=u*(d-c);e+=u*(f-e);g+=u*(h-g);a+=v*(c-a);e+=v*(g-e);return a+w*(e-a)
@njit(fastmath=True,cache=True)
def fbm(x,y,z,o):
    s=0.;a=.5
    for i in range(o):
        s+=a*pn(x,y,z);x=x*2.03+7.1;y=y*2.03+3.7;z=z*2.03+1.3;a*=.5
    return s
@njit(fastmath=True,cache=True)
def rid(x,y,z,o):
    s=0.;a=.5;w=1.
    for i in range(o):
        n=1-abs(pn(x,y,z))*1.9;n=n*n if n>0 else 0.;s+=a*n*w;w=min(1.,max(0.,n*1.6));x=x*2.07+5.1;y=y*2.07+9.7;z=z*2.07+2.3;a*=.5
    return s
