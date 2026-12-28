# prepara: recorte do portal, serra, nuvens, medias do mar, lago em duas versoes
import cv2,numpy as np
D='/tmp/claude-0/s/699197924864/scratchpad/';W,H=1080,1920;rng=np.random.default_rng(4)
r=lambda x,a,b:np.clip((x-a)/(b-a),0,1);B_=lambda q,s:cv2.GaussianBlur(q.astype('f4'),(0,0),s)
# ---- portal (metade da foto: 1,99 px por unidade)
g=np.load('mg.npy');p=(np.load('mp.npy')>0).astype('f4');h,w=g.shape;yy,xx=np.mgrid[0:h,0:w]
fl=B_(((xx>840)&(yy<330))|(xx>1180)&(yy<440),14);m=g*(1-fl)+p*fl;m=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);m=r(B_(m,2.2),.36,.64)
n,lab,st,_=cv2.connectedComponentsWithStats((m>.4).astype('u1'));k=1+st[1:,4].argmax();m*=cv2.dilate((lab==k).astype('u1'),np.ones((5,5)))
k_=5979/1500;q=cv2.imread(D+'lug/o4026905.jpg');X0,Y0=int(260*k_),int(340*k_);q=q[Y0:Y0+m.shape[0],X0:X0+m.shape[1]].astype('f4')
L=np.log(B_(q@np.array([.11,.59,.3],'f4'),1.2)+3);mm=m+1e-3;tx=L-B_(L*mm,45)/B_(mm,45)         # so a textura da madeira, sem o clarao
np.savez('portal.npz',m=m.astype('f2'),tx=np.clip(tx,-.6,.6).astype('f2'),x0=X0/k_,y0=Y0/k_,k=k_);print('portal',m.shape)
# ---- nuvens finas de verdade (do mesmo filme do mar)
c=cv2.VideoCapture('mar.mp4');A=[]
for i in range(420):
    o,f=c.read()
    if i%20==0:A.append(f.astype('f4')@np.array([.11,.59,.3],'f4'))
md=np.mean(A,0);nu=A[0][0:330,560:1560];nu=nu-B_(nu,70);nu/=nu.std();np.save('nuvem.npy',nu.astype('f2'))
hz=[]
for a in A:
    d=np.diff(B_(a,1.5)[400:480,1300:2300].mean(1));hz.append(400+int(d.argmin()))
print('horizonte do mar por quadro',hz)
np.save('mar_med.npy',md.astype('f4'))
# ---- lago na resolucao da foto
q=cv2.imread(D+'lug/o9407826.jpg').astype('f4')/255
M=np.zeros(q.shape[:2],'u1');M[2060//2*1:,0]=0
# tronquinho que boia atras da letra
z=q[1165:1240,1080:1330];pt=(z@np.array([.11,.59,.3],'f4'));print('tronco',pt.max(),pt.mean())
M[1150:1235,930:1290]=0
lb=cv2.cvtColor(q,cv2.COLOR_BGR2LAB);l=lb[...,0];alto=(l-B_(l,25))>7;Y,X=np.mgrid[0:q.shape[0],0:q.shape[1]];M=(alto&(Y>1185)&(Y<1240)&(X>1290)&(X<1580)).astype('u1')*255;M=cv2.dilate(M,np.ones((21,21)));u8=(q*255).astype('u1');u8[1100:1300,1200:1650]=cv2.inpaint(u8[1100:1300,1200:1650],M[1100:1300,1200:1650],7,cv2.INPAINT_TELEA);q=np.where(M[...,None]>0,u8.astype('f4')/255+rng.normal(0,.006,q.shape[:2]+(1,)).astype('f4'),q)
lb=cv2.cvtColor(q.astype('f4'),cv2.COLOR_BGR2LAB);l,a,b=cv2.split(lb)
# calor = quanto o pixel sai do eixo verde-azulado do lago (continuo, sem contorno de mascara)
cal=r(a*.8+b*.6,-5,2.5)*r(Y,1395,1450)*(1-r(Y,2440,2560)*(1-r(X,1400,1500)));cal=B_(cal,1.1)
# antes: madeira envelhecida, cinza-esverdeada, com a mesma luz e a mesma fibra
t=np.clip(l/100,0,1);va=-7.5+4.*t;vb=-5.+9.*t;det=l-B_(l,5);L0=l*.97+det*.22
d=np.dstack([l*(1-cal)+L0*cal,a*(1-cal)+(va+(a-B_(a,30))*.10)*cal,b*(1-cal)+(vb+(b-B_(b,30))*.12)*cal])
# depois: a cor que ja estava na foto, so um pouco mais viva onde a luz bate
vi=cal*r(l,3,16);f=np.dstack([l*(1+.07*vi),a*(1+.24*vi)+2.*vi,b*(1+.10*vi)])
G=lambda z:cv2.cvtColor(z.astype('f4'),cv2.COLOR_LAB2BGR).clip(0,1)
cx=338+911-0;np.savez('lago.npz',a=(G(d)*65535).astype('u2'),b=(G(f)*65535).astype('u2'),cal=cal.astype('f2'))
z=lambda q:q[1400:2450,450:2160];cv2.imwrite('v.jpg',np.vstack([z(G(d)),z(G(f))])*255)
