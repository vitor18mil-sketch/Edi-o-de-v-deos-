import cv2,numpy as np,os,sys
B=os.path.dirname(os.path.abspath(__file__))+'/r3/'
def rd(d,i):
  a=cv2.imread(f'{B}{d}/{i:03d}.png',-1);
  if a is None:return None
  a=a.astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
def go(d,n):
  D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);ex=[i for i in range(n) if os.path.exists(f'{B}{d}/{i:03d}.png') and not os.path.exists(f'{B}{d}/{i:03d}.i')]
  for a,b in zip(ex,ex[1:]):
    if b-a<2 or b-a>4:continue
    A,C=rd(d,a),rd(d,b);g=lambda x:cv2.cvtColor((x[...,:3]+110*(1-x[...,3:]/255)).clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    f=D.calc(g(A),g(C),None);r=D.calc(g(C),g(A),None);h,w=f.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    for m in range(a+1,b):
      k=(m-a)/(b-a);p=cv2.remap(A,xx-f[...,0]*k,yy-f[...,1]*k,1);q=cv2.remap(C,xx-r[...,0]*(1-k),yy-r[...,1]*(1-k),1);o=p*(1-k)+q*k;o[...,:3]/=np.maximum(o[...,3:]/255,1e-3)
      cv2.imwrite(f'{B}{d}/{m:03d}.png',o.clip(0,255).astype(np.uint8));open(f'{B}{d}/{m:03d}.i','w').close()
for d in sys.argv[1:]:go(d,dict(marg=118,pepp=100).get(d,168));print(d)
