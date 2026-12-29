import cv2,numpy as np
from scipy.ndimage import gaussian_filter as G,gaussian_filter1d as G1
W,H=1296,2304;O='v2/t/'
def crop(i,cx,y0,h,W=W,H=H):
    q=cv2.imread(f'f/{i}.jpg');HH,WW=q.shape[:2];h=int(h*HH);w=int(h*W/H);x=int(np.clip(cx*WW-w/2,0,WW-w));y=int(y0*HH);return cv2.resize(q[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA if h>H else cv2.INTER_LANCZOS4)
def rgba(n,q,a):cv2.imwrite(O+n+'.png',np.dstack([q.clip(0,255),(a*255).clip(0,255)]).astype('u1'))
Y=np.arange(H)[:,None].astype('f4');k=W/1080
# GELO
q=crop('3824620',.455,0,1);g=q.astype('f4').mean(2)/255
P=np.float32([(0,485),(30,478),(60,470),(100,455),(130,442),(165,436),(200,430),(235,425),(262,416),(290,404),(312,398),(345,390),(380,384),(420,379),(506,379)])*2.134*k
e=np.interp(np.arange(W),P[:,0],P[:,1]);gy=cv2.Sobel(G(g,2.4),cv2.CV_32F,0,1,ksize=3)
e2=np.array([int(e[x])-26+np.argmin(gy[int(e[x])-26:int(e[x])+26,x]) for x in range(W)],'f4');e2=G1(cv2.medianBlur(e2[None],5)[0],6)
fr=1/(1+np.exp(np.clip((e2[None]-Y)/1.3,-50,50)));rgba('gelo_f',q,fr)
b=q.astype('f4')
for x in range(W):# teto continua atras da borda
    yy=int(e2[x])-8;b[yy:,x]=b[yy-(np.arange(H-yy)%min(yy,500)),x]
b[1100:]=cv2.GaussianBlur(b,(0,0),3)[1100:];cv2.imwrite(O+'gelo_b.jpg',b.clip(0,255).astype('u1'),[1,95])
# abertura da caverna (de fora para dentro): mascara para a pessoa
# TECIDO
q=cv2.imread('f/36457118.jpg').astype('f4');s=.42;q=cv2.resize(q,None,fx=s,fy=s,interpolation=3);h,w=q.shape[:2];print('tec',w,h)
r=q[...,2];o=(q[...,0]+q[...,1])/2;yy,xx=np.mgrid[:h,:w];ge=(xx>.482*w)&(xx<.548*w)&(yy>.63*h)&(yy<.9*h)
a=np.clip((r-o-10)/115,0,1);bg=cv2.GaussianBlur(np.where((a>.02)[...,None]|ge[...,None],np.nan,q)[...,0].astype('f4')*0+1,(0,0),3)
es=np.clip((205-q.mean(2))/60,0,1);nn,lb,st,_=cv2.connectedComponentsWithStats(((np.maximum(a,es)>.25)&ge).astype('u1'));big=lb==(1+np.argmax(st[1:,4]));big=cv2.dilate(big.astype('u1'),np.ones((5,5)))>0
a=np.where(ge&big,np.maximum(a,es),a);nn,lb,st,_=cv2.connectedComponentsWithStats((a>.06).astype('u1'));m=lb==(1+np.argmax(st[1:,4]));a=np.where(cv2.dilate(m.astype('u1'),np.ones((3,3)))>0,a,0)
# tira a arvore de tras do tecido fica (transparencia real); cor sem o branco do fundo
F=(q-(1-a[...,None])*np.float32([250,244,243]))/np.maximum(a[...,None],.06);rgba('tec',F,a)
# caminho do tecido: da pessoa ate a ponta
C=np.float32([(.525,.76),(.60,.745),(.68,.70),(.77,.63),(.86,.55),(.915,.45),(.905,.34),(.85,.25),(.77,.195),(.68,.17),(.56,.22),(.44,.31),(.32,.40),(.20,.48),(.10,.54),(.0,.585)])*[w,h]
from scipy.interpolate import splprep,splev
tck,_=splprep(C.T,s=0);u=np.linspace(0,1,500);p=np.array(splev(u,tck)).T.astype('f4');d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];d/=d[-1]
from scipy.spatial import cKDTree
sm=(xx[::4,::4].ravel(),yy[::4,::4].ravel());_,ix=cKDTree(p).query(np.c_[sm]);U=cv2.resize(d[ix].reshape(xx[::4,::4].shape).astype('f4'),(w,h));U=np.where(ge,0,U);cv2.imwrite(O+'tec_u.png',(U*255).astype('u1'))
import json;json.dump({'w':w,'h':h,'p':[[float(x/w),float(y/h)] for x,y in p[::10]]},open(O+'tec.json','w'))
# CAVALOS
q=crop('14233053',.62,0,1);f=q.astype('f4')/255;s=G(f[...,2],2);bl=G(f[...,0],2);y0=int(520*k);campo=G1(np.median(s[y0:y0+50],0),50)
mk=((s<campo*.72)|((bl/(s+1e-3)>.62)&(s>.3)))&(Y>566*k);mk=cv2.morphologyEx(mk.astype('u1'),cv2.MORPH_OPEN,np.ones((9,9)));mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(95,95)));nn,lb,st,_=cv2.connectedComponentsWithStats(mk);ok=np.isin(lb,[i for i in range(1,nn) if st[i,4]>9000]);e=np.where(ok.any(0),np.argmax(ok,0),1100).astype('f4');e=cv2.medianBlur(e[None],5)[0]
xs=np.arange(W);sp=(xs>800)&(xs<836);e[sp]=np.interp(xs[sp],[800,836],[e[796],e[840]]);e=np.where(xs>1222,np.maximum(e,np.interp(xs,[1222,1296],[e[1218]+2,812])),e);e=G1(e,1.2)
hz=int(500*k);al=1/(1+np.exp(np.clip((e[None]-Y)/1.6,-50,50)));rgba('cav_f',q,al)
c=q.astype('f4') # campo limpo: vai e volta na faixa real de capim, crescendo para perto
top=int(512*k);ba=int(546*k);cf=c.copy();n=H-ba;d=np.arange(n,dtype='f4');esc=1+d/260;pos=np.cumsum(1/esc);L_=ba-top-1;m_=np.mod(pos,2*L_);m_=np.where(m_>L_,2*L_-m_,m_);yy_=ba-m_
mx_=(np.arange(W)[None]-W*.5)/esc[:,None]+W*.5+(np.floor(pos/L_)[:,None]*173);mx_=np.mod(mx_,2*W-2);mx_=np.where(mx_>W-1,2*W-2-mx_,mx_)
cf[ba:]=cv2.remap(c,mx_.astype('f4'),np.repeat(yy_[:,None],W,1).astype('f4'),cv2.INTER_CUBIC)*(1-.35*np.clip(d/300,0,1))[:,None,None]
rgba('cav_c',cf,np.clip((Y-hz)/3,0,1)*np.clip((1010-Y)/190,0,1)**1.3*np.ones((1,W)))
L=G(f.mean(2),2);r0,r1=int(225*k),int(390*k);gy=cv2.Sobel(L,cv2.CV_32F,0,1,ksize=5);ed=np.full(W,0.);last=None
D=np.zeros((r1-r0,W));cost=gy[r0:r1]  # menor (claro->escuro) = crista
D[:,0]=cost[:,0];bk=np.zeros(D.shape,int)
for x in range(1,W):
    A=np.stack([np.r_[[9]*j if j>0 else [],D[:,x-1][:len(D)-j] if j>=0 else D[-j:,x-1],[9]*-j if j<0 else []] for j in range(-2,3)]);bk[:,x]=A.argmin(0)-2;D[:,x]=cost[:,x]+A.min(0)
i=D[:,-1].argmin();
for x in range(W-1,-1,-1):ed[x]=i+r0;i=np.clip(i-bk[i,x],0,len(D)-1)
ed=G1(ed,3);rgba('cav_m',q,1/(1+np.exp(np.clip((ed[None]-Y)/1.5,-50,50)))*(Y<hz+30))
sk=q.astype('f4');
for x in range(W):y=int(ed[x])-14;sk[y:,x]=sk[y,x]
mr=np.array([sk[max(0,yy0-40):yy0+1].mean((0,1)) for yy0 in range(H)]);mr[int(300*k):]=mr[int(300*k)]
kk=np.broadcast_to(mr[:,None],sk.shape);z=np.clip((Y-ed[None]+140)/130,0,1)[...,None];rgba('cav_s',sk*(1-z)+kk*z,np.clip((900-Y)/300,0,1)**1.2*np.ones((1,W)))
# ESPACO
q=crop('nasa',.54,.0,.72);g=G(q.astype('f4').mean(2)/255,2);lim=G1(np.argmax(g[1080:1560]>.24,0)+1080.,24);al=1/(1+np.exp(np.clip((lim[None]-Y)/5,-50,50)));rgba('esp_f',q,al)
gl=q.astype('f4').copy();gl[:int(1000*k)]=0;gl*=np.clip((Y-1000*k)/(120*k),0,1)[...,None];cv2.imwrite(O+'esp_b.jpg',(gl*(1-al[...,None])).astype('u1'),[1,95])
n=crop('nasa',.54,.0,.72)[int(480*k):int(672*k),int(468*k):int(622*k)];n=cv2.resize(n,None,fx=2.2,fy=2.2,interpolation=2);aa=np.clip(n.max(2)/255.*5-.35,0,1);mm=cv2.morphologyEx((aa>.4).astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)));cc,_=cv2.findContours(mm,0,2);zz=np.zeros_like(mm);cv2.drawContours(zz,cc,-1,1,-1);zz=cv2.GaussianBlur(cv2.erode(zz,np.ones((5,5))).astype('f4'),(0,0),1.5);vz=np.zeros_like(aa);vz[70:330]=1;aa=np.maximum(aa,zz*vz);rgba('ast',n.astype('f4')/np.maximum(aa[...,None],.3),aa)
np.save('v2/t/lim.npy',lim)
print('lim',lim.min(),lim.max(),'ast',n.shape)
T=[]
for n in ['gelo_b.jpg','gelo_f.png','tec.png','tec_u.png','cav_s.png','cav_m.png','cav_c.png','cav_f.png','esp_b.jpg','esp_f.png','ast.png']:
    z=cv2.imread(O+n,-1);z=z if z.ndim==3 else cv2.merge([z]*3)
    if z.shape[2]==4:a=z[...,3:]/255;z=z[...,:3]*a+np.float32([60,160,60])*(1-a)
    z=z.astype('f4');kk=min(380/z.shape[1],560/z.shape[0]);z=cv2.resize(z,None,fx=kk,fy=kk,interpolation=3);t=np.zeros((560,380,3),'f4');t[:z.shape[0],:z.shape[1]]=z;T.append(t)
T.append(T[0]*0);cv2.imwrite('v2/c.jpg',np.vstack([np.hstack(T[:6]),np.hstack(T[6:])]))
