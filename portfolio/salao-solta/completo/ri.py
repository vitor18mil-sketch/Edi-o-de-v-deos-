import cv2,numpy as np,onnxruntime as ort,time
so=ort.SessionOptions();so.intra_op_num_threads=4
S=ort.InferenceSession('rife.onnx',so)
def mid(a,b,u):
    h,w=a.shape[:2];H=-h%64;W=-w%64;p=lambda x:np.pad(x,((0,H),(0,W),(0,0)),'edge')[...,::-1].transpose(2,0,1)[None].astype('f4')/255
    n=[i.name for i in S.get_inputs()];r=S.run(None,{n[0]:p(a),n[1]:p(b),n[2]:np.float32([u])})[0][0];return (np.clip(r.transpose(1,2,0)[:h,:w,::-1],0,1)*255).round().astype('u1')
if __name__=='__main__':
    print([(i.name,i.shape,i.type) for i in S.get_inputs()]);o=[]
    for i in(50,54,58,62):
        a,b=[cv2.imread(f'C/{k:03d}.jpg')[:,600:2300] for k in(i,i+1)];t=time.time();m=mid(a,b,.5);print(time.time()-t);o.append(np.hstack([x[150:1350,200:1500] for x in(a,m,b)]))
    cv2.imwrite('it.jpg',cv2.resize(np.vstack(o),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
