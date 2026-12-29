import sys,numpy as np,os
from ex import le
for n in sys.argv[1:]:
    if n=='K':
        a=np.stack([le(f'b/k_{i:03d}.exr')[...,::-1] for i in range(45)],-1);h,w=a.shape[:2];np.save('b/K.npy',np.ascontiguousarray(a.transpose(2,0,1,3).reshape(3,h*w,45)));print(h,w)
    else:np.save(f'b/{n}.npy',np.ascontiguousarray(le(f'b/{n}.exr')[...,::-1]))
