import cv2,numpy as np,onnxruntime as o,os,sys
from tempo import C
s=o.InferenceSession('esr.onnx');
def esr(c):
    y=s.run(None,{'x':c[...,::-1].transpose(2,0,1)[None].astype('f4')/255})[0][0].transpose(1,2,0)[...,::-1]
    h,w=c.shape[:2];y=cv2.resize(np.clip(y*255,0,255).astype('uint8'),(2*w,2*h),interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(y,.72,cv2.resize(c,(2*w,2*h),interpolation=4),.28,0)
os.makedirs('pr/capo',exist_ok=True)
c=cv2.VideoCapture('6159283.mp4');c.set(1,150);_,f=c.read()
if not os.path.exists('pr/capo/150.png'): cv2.imwrite('pr/capo/150.png',np.hstack([esr(f[:,a:b])[:,(2*(p-a)):(2*(q-a))] for a,b,p,q in((0,680,0,640),(600,1320,640,1280),(1240,1920,1280,1920))]))
for n,v,_,_,m,r in C:
    if r is None or v is None: continue
    os.makedirs('pr/'+n,exist_ok=True);q=set(np.round(m).astype(int));c=cv2.VideoCapture(v+'.mp4');i=-1
    while i<max(q):
        i+=1;ok,f=c.read()
        if i in q and not os.path.exists(f'pr/{n}/{i:04d}.jpg'):
            cv2.imwrite(f'pr/{n}/{i:04d}.jpg',esr(f[:,r[0]:r[0]+r[1]]),[1,97]);print(n,i,flush=True)
open('pr/ok','w').write('ok')
