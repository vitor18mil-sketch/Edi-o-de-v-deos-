# tira do clipe só os quadros usados, já no recorte (com folga), e amplia os de 1080p
from mapa import *
import cv2,numpy as np,os,sys,onnxruntime as o,json
cv2.setNumThreads(1);E=int(sys.argv[1]);so=o.SessionOptions();so.intra_op_num_threads=3;s=o.InferenceSession(A+'esr.onnx',so) if E else None
def esr(c):
    y=s.run(None,{'x':c[...,::-1].transpose(2,0,1)[None].astype('f4')/255})[0][0].transpose(1,2,0)[...,::-1];h,w=c.shape[:2]
    y=cv2.resize(np.clip(y*255,0,255).astype('uint8'),(2*w,2*h),interpolation=3);return cv2.addWeighted(y,.72,cv2.resize(c,(2*w,2*h),interpolation=4),.28,0)
ordem=['rua1','rua2','rua3','chave','luz','riscos','capo']
for n,p,a,b,t0,t1,(r0,r1),e in sorted(CENAS,key=lambda c:ordem.index(c[0]) if c[0] in ordem else 99):
    if e!=E:continue
    os.makedirs('ex/'+n,exist_ok=True);v=cv2.VideoCapture(p);fp=v.get(5);W0,H0=int(v.get(3)),int(v.get(4));m=16
    x0=max(0,min(r0[0],r1[0])-m);y0=max(0,min(r0[1],r1[1])-m);x1=min(W0,max(r0[0]+r0[2],r1[0]+r1[2])+m);y1=min(H0,int(max(r0[1]+r0[2]*16/9,r1[1]+r1[2]*16/9))+m)
    i0=int(t0*fp);i1=min(int(v.get(7))-1,int(t1*fp)+2);esc=2 if E else min(1.,(1500 if n=='fone' else 1140)/(r0[2]))
    json.dump(dict(fp=fp,x0=x0,y0=y0,esc=esc,i0=i0,i1=i1),open(f'ex/{n}/m.json','w'));v.set(1,i0)
    for i in range(i0,i1+1):
        ok,q=v.read()
        if not ok:print('fim',n,i);break
        o_=f'ex/{n}/{i:04d}.jpg'
        if os.path.exists(o_):continue
        q=q[y0:y1,x0:x1];q=esr(q) if E else (cv2.resize(q,None,fx=esc,fy=esc,interpolation=cv2.INTER_AREA) if esc<1 else q);cv2.imwrite(o_,q,[1,96])
    print(n,i1-i0+1,q.shape,flush=True)
