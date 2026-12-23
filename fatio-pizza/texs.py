import cv2,numpy as np
S=1400
def norm(i,box=None,rect=None):
  a=cv2.imread(f'cut/{i}.png',-1)
  if box: x0,y0,x1,y1=[int(v) for v in box];a=a[y0:y1,x0:x1]
  m=(a[...,3]>128).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(m);k=1+np.argmax(st[1:,4]);m=(l==k).astype(np.uint8)
  a[...,3]=np.where(cv2.dilate(m,np.ones((9,9)))>0,a[...,3],0)
  x,y,w,h=st[k][:4];a=a[y:y+h,x:x+w];return cv2.resize(a,(S,S),interpolation=cv2.INTER_AREA)
def bleed(a): # puxa a cor da borda para fora do recorte (sem franja do fundo)
  m=cv2.erode((a[...,3]>250).astype(np.uint8),np.ones((9,9)));c=a[...,:3].astype(np.float32);out=c.copy();w=m.astype(np.float32);acc=c*w[...,None];W=w.copy()
  for s in(5,11,23,47): 
    b=cv2.GaussianBlur(acc,(0,0),s);ww=cv2.GaussianBlur(W,(0,0),s);f=b/np.maximum(ww,1e-4)[...,None];miss=(W<.5)&(ww>1e-3);acc[miss]=f[miss];W[miss]=1
  return np.where(m[...,None]>0,c,acc).clip(0,255).astype(np.uint8)
def save(n,a):
  cv2.imwrite(f'tex/{n}.png',np.dstack([bleed(a),a[...,3]]))
if __name__=="__main__":
 for n,i in dict(pepp=17907810,marg=16890470,burr=19260786,oliv=6493112,toma=6488932).items(): save(n,norm(i))
# --- camadas da completa: textura por sintese polar
def polar(src,cx,cy,rx,ry,a0,a1,rin,out,N=1400):
  im=cv2.imread(src);yy,xx=np.mgrid[0:N,0:N].astype(np.float32);u=(xx/N-.5)*2;v=(yy/N-.5)*2;r=np.hypot(u,v);t=np.degrees(np.arctan2(v,u))%360
  L=a1-a0;k=t/360*2*L;k=np.where(k>L,2*L-k,k);th=np.radians(a0+k);rr=np.where(r<rin,rin+(rin-r)*.9,r)
  mx=cx+rx*rr*np.cos(th);my=cy+ry*rr*np.sin(th);o=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);cv2.imwrite(out,o)
if __name__=='__main__':
  k=2600/365.
  im=cv2.imread('hi/20115306.jpg');print(im.shape)
  polar('hi/20115306.jpg',169*7.22,134*7.22,96*7.22,96*7.22,30,310,.18,'tex/cheese.png')
  polar('hi/19260826.jpg',231*7.22,79*7.22,84*7.22,69*7.22,100,350,.55,'tex/sauce.png')
  # pepperoni soltos
  p=cv2.imread('hi/11176612.jpg');s=2600/268.
  for j,(x,y,r) in enumerate([(113,140,22),(158,180,22),(155,273,24),(114,103,22),(205,277,22),(178,229,22)]):
    c=p[int((y-r)*s):int((y+r)*s),int((x-r)*s):int((x+r)*s)];cv2.imwrite(f'tex/pp{j}.png',cv2.resize(c,(400,400),interpolation=cv2.INTER_AREA))
  b=cv2.imread('cut/1087902.png',-1);q=7.22
  for j,(x0,y0,x1,y1) in enumerate([(28,20,106,138),(104,48,176,122),(28,136,118,228),(128,112,238,192)]):
    c=b[int(y0*q):int(y1*q),int(x0*q):int(x1*q)].copy();cv2.imwrite(f'tex/bas{j}.png',c)
  t=cv2.imread('hi/7223301.jpg');cv2.imwrite('tomate.jpg',cv2.resize(t,None,fx=.3,fy=.3))
  def th(f,w=230):
    a=cv2.imread(f,-1)
    if a.shape[2]==4: m=a[...,3:]/255.;a=(a[...,:3]*m+np.array([200,60,200])*(1-m)).astype(np.uint8)
    h=np.zeros((w,w,3),np.uint8);kk=w/max(a.shape[:2]);a=cv2.resize(a,None,fx=kk,fy=kk,interpolation=3);h[:a.shape[0],:a.shape[1]]=a[:w,:w];return h
  F=['pepp','marg','burr','oliv','toma','cheese','sauce']+[f'pp{j}' for j in range(6)]+[f'bas{j}' for j in range(4)]
  c=[th(f'tex/{f}.png') for f in F]+[th('tomate.jpg')]
  while len(c)%6:c.append(c[0]*0)
  cv2.imwrite('tex.jpg',np.vstack([np.hstack(c[i:i+6]) for i in range(0,len(c),6)]))
  