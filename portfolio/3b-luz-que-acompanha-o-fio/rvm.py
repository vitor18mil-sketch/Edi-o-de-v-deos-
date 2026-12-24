import cv2,numpy as np,onnxruntime as o,time,os
so=o.SessionOptions();so.intra_op_num_threads=3;s=o.InferenceSession('../pa/rvm.onnx',so);r=[np.zeros((1,1,1,1),'f4')]*4;t=time.time();N=259
for i in [40]*1+list(range(12,0,-1))+list(range(1,N+1)):   # aquece a memória antes
    I=cv2.imread(f'x/h/{i:04d}.png')[...,::-1].astype('f4')/255
    f,p,*r=s.run(None,{'src':I.transpose(2,0,1)[None],'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.float32([.3])})
    cv2.imwrite(f'x/a/{i:04d}.png',np.uint8(p[0,0]*255));print(i,round(time.time()-t),flush=True)
