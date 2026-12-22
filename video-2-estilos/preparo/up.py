import onnxruntime as ort,numpy as np,cv2,sys,time
from scipy import ndimage as nd
s=ort.InferenceSession('m/a6b.onnx',providers=['CPUExecutionProvider']);i=s.get_inputs()[0];print(i.shape,i.type,flush=True)
im=cv2.imread('pac/folha-personagem-vitor-animado.png')
B={'front':(100,0,190,455),'walk':(665,0,245,455),'wave':(1550,0,255,455),'jump':(80,455,340,398),'point':(570,455,315,420),'happy':(1480,880,390,400),'wow':(530,880,390,400),'wink':(970,880,425,400)}
fx=[d if isinstance(d,int) else None for d in i.shape[2:]]
def up(c):
    h,w=c.shape[:2];T=fx[0] or 128;P=12;o=np.zeros((h*4,w*4,3),np.float32);p=np.pad(c,((P,T),(P,T),(0,0)),'reflect' if min(h,w)>T else 'edge');st=T-2*P
    for y in range(0,h,st):
        for x in range(0,w,st):
            t=p[y:y+T,x:x+T][:,:,::-1].astype(np.float32).transpose(2,0,1)[None]/255
            r=s.run(None,{i.name:t.astype(np.float16) if '16' in i.type else t})[0][0].transpose(1,2,0)[:,:,::-1]
            r=r[P*4:(P+st)*4,P*4:(P+st)*4];e=o[y*4:(y+st)*4,x*4:(x+st)*4];e[:]=r[:e.shape[0],:e.shape[1]]
    return np.clip(o*255,0,255).astype(np.uint8)
for n in sys.argv[1:]:
    x,y,w,h=B[n];t=time.time();u=up(im[y:y+h,x:x+w]);cv2.imwrite(f'art/{n}-u.png',u);print(n,u.shape,round(time.time()-t),flush=True)
