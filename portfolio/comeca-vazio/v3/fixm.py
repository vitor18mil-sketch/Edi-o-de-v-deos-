import cv2,numpy as np,glob,os,shutil
def poli(sh,P,b):
    m=np.zeros(sh[:2],'u1');cv2.fillPoly(m,[np.array(P,'i4')],255,lineType=cv2.LINE_AA);return cv2.GaussianBlur(m,(0,0),b).astype('f4')/255
# tigre: dorso inteiro
f='cl/f/m_tigre.jpg';o=f.replace('.jpg','_o.png')
if not os.path.exists(o):cv2.imwrite(o,cv2.imread(f,0))
m=cv2.imread(o,0).astype('f4')/255;p=poli(m.shape,[(1900,560),(2290,500),(2560,690),(2790,870),(2790,1850),(2400,1930),(1700,1960),(1250,1900),(1250,1600),(1900,1400)],7);p[:,2740:]=np.maximum(p[:,2740:],p[:,2739:2740]);m=np.maximum(np.clip(m*1.1,0,1),p);cv2.imwrite(f,(m*255).astype('u1'),[1,97])
# leao: topo da juba em fios, no lugar do corte reto da foto
f='cl/f/m_leao.jpg';o=f.replace('.jpg','_o.png')
if not os.path.exists(o):cv2.imwrite(o,cv2.imread(f,0))
m=cv2.imread(o,0).astype('f4')/255;H,W=m.shape;yy,xx=np.mgrid[0:H,0:W].astype('f4');cx,cy=1500,1160;th=np.arctan2(xx-cx,cy-yy);r=np.hypot(xx-cx,yy-cy);rng=np.random.default_rng(3)
def ru(n,s):
    a=rng.random(n);x=(th+np.pi)/(2*np.pi)*n+r*.0009*s;i=np.floor(x).astype(int);u=x-i;u=u*u*(3-2*u);return a[i%n]*(1-u)+a[(i+1)%n]*u
n=ru(90,1)*.45+ru(420,2)*.35+ru(1100,3)*.35;R=1010+(n-.55)*210+60*np.abs(th)+420*np.clip((np.abs(th)-.62)/.45,0,1)**2;a=np.clip((R-r)/46,0,1);a=a*a*(3-2*a);a=np.where(np.abs(th)<1.25,a,1);tr=np.clip((np.abs(th)-.95)/.3,0,1);a=a*(1-tr)+tr;cv2.imwrite(f,(np.minimum(m,a)*255).astype('u1'),[1,97])
# pavao: sem o poleiro de madeira
for f in sorted(glob.glob('cl/pavao/m[0-9]*.jpg')):
    o=f.replace('.jpg','_o.png')
    if not os.path.exists(o):cv2.imwrite(o,cv2.imread(f,0))
    m=cv2.imread(o,0).astype('f4')/255;I=cv2.imread(f.replace('/m','/')).astype('f4');q=cv2.GaussianBlur(np.clip((I[...,2]-I[...,0]*1.25-14)/30,0,1),(0,0),9);z=poli(m.shape,[(-50,1660),(480,1660),(520,1860),(200,2200),(-50,2200)],25);k=np.clip(q*2.2,0,1)*z;k=cv2.dilate(k,np.ones((15,15)));cv2.imwrite(f,(m*(1-k)*255).astype('u1'),[1,96])
I=[cv2.imread('cl/f/tigre.jpg')*(cv2.imread('cl/f/m_tigre.jpg')/255.)+60*(1-cv2.imread('cl/f/m_tigre.jpg')/255.)*[1.8,1.6,0],cv2.imread('cl/f/leao.jpg')*(cv2.imread('cl/f/m_leao.jpg')/255.)+110*(1-cv2.imread('cl/f/m_leao.jpg')/255.),cv2.imread('cl/pavao/024.jpg')*(cv2.imread('cl/pavao/m024.jpg')/255.)+110*(1-cv2.imread('cl/pavao/m024.jpg')/255.)]
cv2.imwrite('f.jpg',np.hstack([cv2.resize(i,(int(i.shape[1]*720/i.shape[0]),720),interpolation=3) for i in I]))
