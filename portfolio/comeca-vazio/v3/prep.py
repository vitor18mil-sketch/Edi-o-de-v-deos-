# quadros + recorte: nome id  inicio(s) fim(s) fps  x0,x1 (fracao do 4K)
import sys,cv2,numpy as np,onnxruntime as o,os
n,i,a,b,x0,x1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
op=o.SessionOptions();op.intra_op_num_threads=2;s=o.InferenceSession('../pa/isnet.onnx',op);q=s.get_inputs()[0].name
os.makedirs(f'cl/{n}',exist_ok=True);c=cv2.VideoCapture(f'seq/{i}.mp4');f=c.get(5);c.set(1,round(a*f));P=None
def G(I,p,r,e):
    b=lambda z:cv2.boxFilter(z,-1,(2*r+1,)*2);mi,mp=b(I),b(p);a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e);return b(a)*I+b(mp-a*mi)
for k in range(int((b-a)*f)):
    ok,I=c.read()
    if not ok:break
    x=cv2.resize(I,(1024,1024),interpolation=3)[:,:,::-1].astype('f4')/255-.5
    r=s.run(None,{q:x.transpose(2,0,1)[None]})[0].squeeze();r=np.clip((r-.02)/.96,0,1);P=r if P is None else P*.35+r*.65
    H,W=I.shape[:2];X0,X1=int(x0*W),int(x1*W);C=I[:,X0:X1]
    m=cv2.resize(P,(W,H),interpolation=2)[:,X0:X1]
    g=cv2.cvtColor(C,6).astype('f4')/255;m=np.clip(G(g,m.astype('f4'),6,2e-4)*1.06-.03,0,1)
    cv2.imwrite(f'cl/{n}/{k:03d}.jpg',C,[1,93]);cv2.imwrite(f'cl/{n}/m{k:03d}.jpg',(m*255).astype('u1'),[1,92])
print(n,k+1,C.shape)
