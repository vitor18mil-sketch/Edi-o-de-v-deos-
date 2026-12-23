import cv2,numpy as np,runpy
from texs import polar
polar('hi/20115306.jpg',169*7.22,134*7.22,82*7.22,82*7.22,60,295,.25,'tex/cheese.png')
im=cv2.imread('hi/19260826.jpg');q=7.22
c=im[int((79-58)*q):int((79+58)*q),int((231-72)*q):int((231+72)*q)];c=cv2.resize(c,(700,700),interpolation=cv2.INTER_AREA)
h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);g=((h[...,0]>14)&(h[...,0]<120)|(h[...,2]<95)|(c[...,1].astype(int)>c[...,2]*.62)).astype(np.uint8)
g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5)));g=cv2.dilate(g,np.ones((25,25)))
# preenche com pedaços do próprio molho (clone espelhado) e suaviza
o=c.copy();g0=g.copy()
for f in(lambda a:a[::-1],lambda a:a[:,::-1],lambda a:np.rot90(a),lambda a:np.roll(a,170,1),lambda a:np.roll(a,-190,0)):
  s=f(c);sg=f(g0);fill=(g>0)&(sg==0);m=cv2.GaussianBlur(fill.astype(np.float32),(0,0),3)[...,None];o=np.where(fill[...,None],s,o);g=np.where(fill,0,g).astype(np.uint8)
if g.any(): o=cv2.inpaint(o,g,7,cv2.INPAINT_TELEA)
cv2.imwrite('tex/sauce.png',cv2.resize(o,(1400,1400),interpolation=cv2.INTER_CUBIC))
for j,(ax,L,W,cx,cy) in {1:(-52,1.18,.60,.5,.47),2:(-55,1.2,.68,.46,.5),3:(12,1.08,.62,.5,.5)}.items():
  b=cv2.imread(f'tex/bas{j}.png',-1);H,Wd=b.shape[:2];D=max(H,Wd);m=np.zeros((H,Wd),np.uint8)
  t=np.linspace(-1,1,60);w=(1-np.abs(t)**2.2)**.8;P=np.concatenate([np.c_[t,w],np.c_[t[::-1],-w[::-1]]])*[L*D/2,W*D/2]
  a=np.radians(ax);P=P@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+[cx*Wd,cy*H];cv2.fillPoly(m,[P.astype(np.int32)],255)
  b[...,3]=np.minimum(b[...,3],cv2.GaussianBlur(m,(0,0),2));cv2.imwrite(f'tex/leaf{j}.png',b)
t=cv2.imread('hi/7223301.jpg');k=t.shape[0]/230.;cv2.imwrite('tex/tom.png',cv2.resize(t[int(107*k):int(200*k),int(49*k):int(149*k)],(500,500)))

# massa: borda real da foto + miolo claro assado
N=1400;yy,xx=np.mgrid[0:N,0:N];u=(xx/N-.5)*2;v=(yy/N-.5)*2;r=np.hypot(u,v)
a=cv2.imread('tex/oliv.png')[:,:,:3].astype(np.float32);rng=np.random.default_rng(3)
def nz(s):
  z=cv2.GaussianBlur(rng.standard_normal((N//4,N//4)).astype(np.float32),(0,0),s/4);z=cv2.resize(z,(N,N),interpolation=cv2.INTER_CUBIC);return z/z.std()
base=np.array([150,205,238],np.float32)+nz(60)[...,None]*[7,6,3]+nz(12)[...,None]*[6,5,3]
sp=np.clip(nz(16)-1.55,0,1.2)[...,None]/1.2;base=base*(1-sp*.55)+np.array([45,95,160])*sp*.55
k=1/(1+np.exp(-(r+.012*nz(20)-.875)/.012))[...,None];o=base*(1-k)+(a*1.05)*k;cv2.imwrite('tex/dough.png',o.clip(0,255).astype(np.uint8))
