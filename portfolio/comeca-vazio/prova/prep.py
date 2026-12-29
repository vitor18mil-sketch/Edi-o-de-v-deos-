import cv2,numpy as np,onnxruntime as o
W,H=1080,1920
def crop(i,cx,y0,h):
    q=cv2.imread(f'f/{i}.jpg');HH,WW=q.shape[:2];h=int(h*HH);w=int(h*9/16);x=int(cx*WW-w/2);x=max(0,min(WW-w,x));y=int(y0*HH);return cv2.resize(q[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA if h>H else cv2.INTER_LANCZOS4)
cv2.imwrite('gelo.png',crop('3824620',.455,0,1))
cv2.imwrite('cav.png',crop('14233053',.62,0,1))
cv2.imwrite('nasa.png',crop('nasa',.54,.0,.72))
# tecido: neve cresce para cima e para baixo
q=cv2.imread('f/36457118.jpg');q=q[:, 900:6300];k=W/q.shape[1];q=cv2.resize(q,None,fx=k*1.12,fy=k*1.12,interpolation=3);x=int((q.shape[1]-W)*.75);q=q[:,x:x+W];print(q.shape);cv2.imwrite('tec0.png',q)
s=o.InferenceSession('../matte/birefnet.onnx',providers=['CPUExecutionProvider']);n=s.get_inputs()[0]
for f in ['cav']:
    a=cv2.imread(f+'.png')[700:1780];x=cv2.resize(a,(1024,1024))[...,::-1].astype('f4')/255;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    y=s.run(None,{n.name:x})[-1][0,0];y=1/(1+np.exp(-y)) if y.min()<0 or y.max()>1 else y;m=np.zeros((H,W),'f4');m[700:1780]=cv2.resize(y,(1080,1080));cv2.imwrite(f+'_m.png',(m*255).astype('u1'))
def g(p):
    q=cv2.imread(p);k=900/q.shape[0];return cv2.resize(q,None,fx=k,fy=k,interpolation=3)
cv2.imwrite('c.jpg',np.hstack([g(p) for p in ['gelo.png','cav.png','cav_m.png','nasa.png']]))
