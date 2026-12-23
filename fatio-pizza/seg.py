import sys,cv2,numpy as np,onnxruntime as o,glob,os
m=glob.glob(os.path.expanduser('~')+'/.cache/huggingface/hub/models--onnx-community--BiRefNet_lite-ONNX/snapshots/*/onnx/model.onnx')[0]
s=o.InferenceSession(m,providers=['CPUExecutionProvider'])
def mask(im):
  x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255
  x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
  y=s.run(None,{s.get_inputs()[0].name:x})[-1][0,0]
  if y.min()<-.01 or y.max()>1.01: y=1/(1+np.exp(-y))
  return cv2.resize(y,im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
if __name__=='__main__':
  for i in sys.argv[1:]:
    im=cv2.imread(f'hi/{i}.jpg');a=mask(im);cv2.imwrite(f'cut/{i}.png',np.dstack([im,(a*255).astype(np.uint8)]));print(i,im.shape,round(float(a.mean()),3),flush=True)
