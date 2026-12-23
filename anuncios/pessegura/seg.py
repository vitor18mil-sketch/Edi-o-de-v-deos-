import onnxruntime as o,cv2,numpy as np,sys,time
def load(p,t=4):
    s=o.SessionOptions();s.intra_op_num_threads=t;return o.InferenceSession(p,s,providers=['CPUExecutionProvider'])
def run(s,im,k):
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA if im.shape[0]>1024 else cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
    x=(x-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225]) if k=='bir' else x-.5
    y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[-1 if k=='bir' else 0].squeeze()
    if k=='bir' and (y.min()<-.01 or y.max()>1.01): y=1/(1+np.exp(-y))
    return cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR)
if __name__=='__main__':
    rows=[]
    for k in('bir','isn'):
        s=load(f'mod/{k}.onnx');r=[]
        for f in('B/0010','B/0110','B/0230','A/0060','A/0150','A/0230'):
            im=cv2.imread(f+'.jpg');t=time.time();a=run(s,im,k);print(k,f,round(time.time()-t,1))
            v=(im*a[...,None]+np.array([200,60,200])*(1-a[...,None])).astype(np.uint8);r.append(cv2.resize(v,(340,604)))
        rows.append(np.hstack(r))
    cv2.imwrite('seg.jpg',np.vstack(rows))
