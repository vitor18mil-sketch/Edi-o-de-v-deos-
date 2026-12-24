import cv2,numpy as np,onnxruntime as ort,sys,os
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('../pa/esr.onnx',o)
d,x0,w,a,b,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
for i in range(a+k,b+1,4):
    p=f'r/{d}/{i:04d}.png'
    if os.path.exists(p):continue
    I=cv2.imread(f'x/{d}/{i:04d}.png')[:,x0:x0+w];h=I.shape[0];q=np.zeros((h*4,w*4,3),'f4')
    for y in range(0,h,240):          # blocos com sobra de 16 px, sem emenda
        y0,y1=max(0,y-16),min(h,y+256);r=s.run(None,{'x':np.float32(I[y0:y1,:,::-1].transpose(2,0,1)[None])/255})[0][0].transpose(1,2,0)[...,::-1]*255
        e=min(h,y+240);q[y*4:e*4]=r[(y-y0)*4:(e-y0)*4]
    q=cv2.resize(np.clip(q,0,255),(1080,1920),interpolation=3);l=np.float32(cv2.resize(I,(1080,1920),interpolation=4));cv2.imwrite(p,np.uint8(np.clip(q*.5+l*.5,0,255)+.5))
