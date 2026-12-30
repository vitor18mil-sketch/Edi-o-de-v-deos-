import cv2,numpy as np,onnxruntime as ort,sys
n=ort.InferenceSession('../pa/isnet.onnx',providers=['CPUExecutionProvider']);nm=n.get_inputs()[0].name
for k in sys.argv[1:]:
    F=cv2.imread(k+'_l.png');O=cv2.imread(k+'_x4.png');x=cv2.resize(O,(1024,1024),interpolation=3)[...,::-1].astype('f4')/255-.5;o=n.run(None,{nm:x.transpose(2,0,1)[None]})[0].squeeze();o=(o-o.min())/(o.max()-o.min())
    h,w=O.shape[:2];I=cv2.resize(O,(w//2,h//2),interpolation=3).astype('f4')/255;a=cv2.resize(o,(w//2,h//2),interpolation=1)
    # fronteira pela cor: distancia ao tecido perto x fundo perto
    d=cv2.dilate((a>.02).astype('u1'),np.ones((21,21)));e=cv2.erode((a>.97).astype('u1'),np.ones((21,21)));f=lambda q:cv2.GaussianBlur(q,(0,0),14)
    b=(1-d).astype('f4');t=e.astype('f4');bg=f(I*b[...,None])/np.maximum(f(b),1e-4)[...,None];fg=f(I*t[...,None])/np.maximum(f(t),1e-4)[...,None];v=fg-bg;c=((I-bg)*v).sum(2)/np.maximum((v*v).sum(2),1e-4);bd=(d>0)&(e<1)
    r=a.copy();c=np.clip((c-.35)/.45,0,1);claro=k=='ve';r[bd]=(a*(.6 if claro else .15)+c*(.4 if claro else .85))[bd] if not claro else a[bd]
    r=np.where(e>0,1,np.where(d<1,0,r));r=np.clip((cv2.GaussianBlur(r.astype('f4'),(0,0),1.6)-.30)/.55,0,1)
    q,l,st,_=cv2.connectedComponentsWithStats((r>.05).astype('u1'));r=r*(l==1+st[1:,4].argmax());inv=(r<.95).astype('u1');q,l,st,_=cv2.connectedComponentsWithStats(inv)
    for j in range(1,q):
        if st[j,4]<20000:r[l==j]=1
    cv2.imwrite(k+'_a.png',(cv2.resize(r.astype('f4'),(w,h),interpolation=1)*255).astype('u1'))
    A=cv2.imread(k+'_a.png',0).astype('f4')[...,None]/255;cv2.imwrite('m_'+k+'.jpg',cv2.resize(F*A+np.float32([40,90,235])*(1-A),(864,1152),interpolation=3)[180:980])
