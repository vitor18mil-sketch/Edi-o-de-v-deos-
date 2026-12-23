# quadros já no enquadramento 1080x1920, recorte do objeto e limpeza do emblema
import cv2,numpy as np,os,onnxruntime as o,sys
from tempo import C
so=o.SessionOptions();so.intra_op_num_threads=2;s=o.InferenceSession('isnet.onnx',so);nm=s.get_inputs()[0].name
def mat(f):
    x=cv2.resize(f,(1024,1024),interpolation=3)[...,::-1].astype('f4');x=x/max(1,x.max())-.5
    y=s.run(None,{nm:x.transpose(2,0,1)[None]})[0][0,0];y=(y-y.min())/(y.max()-y.min()+1e-6);return cv2.resize(y,f.shape[1::-1])
X=dict(pincel=1500,pano=1200);
for n,v,_,_,m,r in (C if __name__=="__main__" else []):
    if n not in('espuma','pincel','pano','farol','final') or (len(sys.argv)>1 and n not in sys.argv[1:]):continue
    os.makedirs('pr/'+n,exist_ok=True);q=set(np.round(m).astype(int));c=cv2.VideoCapture(v+'.mp4');p0=None
    for i in range(max(q)+1):
        ok,f=c.read()
        if i not in q:continue
        if n in X:f=f[:,X[n]:X[n]+1215]
        f=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA)
        if n=='final':
            k=(i-25)/325;x,y=513-21*k,1242-78*k;w=f[int(y)-40:int(y)+40,int(x)-80:int(x)+80];cv2.imwrite(f'pr/emb_{i}.png',w) if i in(20,95,170) else 0
        cv2.imwrite(f'pr/{n}/{i:04d}.jpg',f,[1,97])
        if n in('pincel','final'):cv2.imwrite(f'pr/{n}/m{i:04d}.png',(mat(f)*255).astype('uint8'))
    print(n,len(q),flush=True)
