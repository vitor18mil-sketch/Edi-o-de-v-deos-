import cv2,numpy as np,onnxruntime as ort,sys
from concurrent.futures import ThreadPoolExecutor
o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession('model/das.onnx',o);inp=s.get_inputs()[0].name
M=np.array([.485,.456,.406]);S=np.array([.229,.224,.225])
def run(im,h):
    w=int(round(im.shape[1]/im.shape[0]*h/14))*14;h=h//14*14
    x=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[...,::-1]/255.
    x=((x-M)/S).transpose(2,0,1)[None].astype(np.float32)
    return s.run(None,{inp:x})[0].squeeze()
for p in sys.argv[1:]:
    im=cv2.imread(p+'.jpg');W,H=2600,1734
    acc=[]
    for h in (518,812,1036):
        for f in (0,1):
            d=run(im[:,::-1] if f else im,h); d=d[:,::-1] if f else d
            d=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC)
            if acc:
                A=np.polyfit(d[::9,::9].ravel(),acc[0][::9,::9].ravel(),1);d=A[0]*d+A[1]
            acc.append(d)
    d=np.median(acc,0);d=(d-d.min())/(d.max()-d.min());np.save(p+'_d.npy',d.astype(np.float32))
    c=cv2.applyColorMap((d*255).astype(np.uint8),cv2.COLORMAP_INFERNO)
    cv2.imwrite(p+'_d.jpg',cv2.resize(c,(1100,734)))
