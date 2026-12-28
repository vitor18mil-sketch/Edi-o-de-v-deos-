import cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor as P
W,H=1200,2133
cv2.setNumThreads(1)
def corta(i,x0,y0,w,h=None):
    q=cv2.imread(f'f/{i}.jpg');h=h or int(round(w*H/W));q=q[y0:y0+h,x0:x0+w];return cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_LANCZOS4)
def maior(m,k=1):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype('u1'));o=s[1:,4].argsort()[::-1][:k]+1;return np.isin(l,o)
def tapa(m):
    c,_=cv2.findContours(m.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros(m.shape,'u1');cv2.drawContours(z,c,-1,1,-1);return z>0
def macia(m,s=.9,e=0):
    m=m.astype('u1')*255
    if e:m=cv2.erode(m,np.ones((3,3)),iterations=e)
    return cv2.GaussianBlur(m,(0,0),s)
def gc(q,ini,certo=None,fora=None,it=5):
    m=np.where(ini,cv2.GC_PR_FGD,cv2.GC_BGD).astype('u1')
    if certo is not None:m[certo]=1
    if fora is not None:m[fora]=0
    b=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(q,m,None,b,f,it,cv2.GC_INIT_WITH_MASK);return(m==1)|(m==3)
def el(cx,cy,a,b,g=0):
    z=np.zeros((H,W),'u1');cv2.ellipse(z,(int(cx),int(cy)),(int(a),int(b)),g,0,360,1,-1);return z>0
def salva(n,q,**M):
    cv2.imwrite(f'l/{n}.png',q)
    for k,m in M.items():cv2.imwrite(f'l/{n}_{k}.png',m)
def serra():
    q=corta('12203933',420,0,3780);f=q.astype('f4');rb=cv2.GaussianBlur(f[...,2]-f[...,0],(0,0),2);y=cv2.GaussianBlur(f.mean(2),(0,0),2)
    print('serra rb',[int(rb[k,600]) for k in range(0,2133,150)],'y',[int(y[k,600]) for k in range(0,2133,150)],'y100',[int(y[k,100]) for k in range(0,2133,150)])
    r1=maior(rb<24);r1=tapa(r1)
    b=np.argmax(r1,0);r1=np.arange(H)[:,None]>=b[None]
    d=tapa(maior((y<47)&(np.arange(H)[:,None]>900)));b=np.argmax(d,0);b[~d.any(0)]=H;d=np.arange(H)[:,None]>=b[None]
    e=tapa(maior((y<78)&(np.arange(H)[:,None]>900)));b2=np.argmax(e,0);b2[~e.any(0)]=H;e=np.arange(H)[:,None]>=np.minimum(b,b2)[None]
    q=np.clip((q.astype('f4')-128)*1.16+134,0,255);g=q.mean(2,keepdims=True);q=np.clip(g+(q-g)*1.35,0,255).astype('u1')
    from scipy.ndimage import gaussian_filter1d,median_filter
    y1=np.minimum(b,b2).astype(float);y2=b.astype(float);pulo=np.abs(np.gradient(y1))>6;pes=np.clip(gaussian_filter1d(pulo.astype(float),22)*14,0,1);y1=np.minimum(y2,y1*(1-pes)+gaussian_filter1d(y1,38)*pes);e=np.arange(H)[:,None]>=y1[None]
    f=q.astype('f4');gg=f.mean(2,keepdims=True);q=np.where(r1[...,None],np.clip(gg*np.float32([1.07,1.0,.95])+(f-gg)*1.5,0,255),f).astype('u1')
    salva('serra',q,pico=macia(r1),meio=macia(e,1.6),frente=macia(d,1.5))
def cafe():
    x0,w=880,1725;q=corta('7440376',x0,0,w);k=W/w;hsv=cv2.cvtColor(q,cv2.COLOR_BGR2HSV)
    X=lambda p:((p-600)/1350*4600-x0)*k;Y=lambda p:p/900*3067*k;R=lambda p:p/1350*4600*k
    pires=el(X(1094),Y(166),R(167),R(164));alca=el(X(935),Y(197),R(46),R(32));cup=gc(q,cv2.dilate((pires|alca).astype('u1'),np.ones((25,25)))>0,el(X(1094),Y(166),R(150),R(148)))
    cup=tapa(maior(cup))|el(X(1093.5),Y(166),R(163.5),R(161.5));prato=el(X(1124),Y(634),R(203),R(202))
    faca=np.zeros((H,W),'u1');cv2.fillPoly(faca,[np.int32([[X(a),Y(b)] for a,b in((984,372),(1003,376),(1030,440),(1031,470),(1018,632),(1030,870),(1024,894),(1004,894),(998,870),(997,632),(990,520))])],1)
    m=gc(q,cv2.dilate((prato|(faca>0)).astype('u1'),np.ones((19,19)))>0,el(X(1124),Y(634),R(188),R(187))|(cv2.erode(faca,np.ones((9,9)))>0));prato=tapa(maior(m|(faca>0)))
    az=(q[...,0].astype(int)>q[...,2].astype(int)+2)&(q.max(2)<95);az=cv2.morphologyEx(az.astype('u1'),cv2.MORPH_CLOSE,np.ones((13,13)));az[:int(Y(318))]=0;pano=cv2.morphologyEx(((maior(az|prato|0)>0)).astype('u1'),cv2.MORPH_OPEN,np.ones((9,9)))
    pano=maior(cv2.morphologyEx(cv2.morphologyEx(((pano>0)|prato).astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(25,25))),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41))));pano=cv2.GaussianBlur(pano.astype('f4'),(0,0),5)>.5;fl=((hsv[...,0]>140)&(hsv[...,0]<172)&(hsv[...,1]>110)&(hsv[...,2]>90))|((hsv[...,0]>30)&(hsv[...,0]<85)&(hsv[...,1]>70)&(hsv[...,2]>60));fl[:int(Y(660))]=0;fl[int(Y(800)):]=0;fl[:,:int(X(1275))]=0;fl=tapa(cv2.morphologyEx(fl.astype('u1'),cv2.MORPH_CLOSE,np.ones((7,7))));fl=maior(fl,3)
    salva('cafe',q,xic=macia(cup),prato=macia(prato),pano=macia(pano>0),flor=macia(fl))
def balao():
    q=cv2.imread('f/11942783.jpg');h,w=q.shape[:2];s=900/h
    # caixa do balao na previa (x -1950)
    x0,x1,y0,y1=[int(v/s) for v in(2070-1950,2425-1950,245,660)];q=q[y0:y1,x0:x1];h,w=q.shape[:2]
    lab=cv2.cvtColor(q,cv2.COLOR_BGR2LAB).astype('f4');yy=np.linspace(0,1,h)[:,None,None];sky=(np.median(np.concatenate([lab[:,:40],lab[:,-40:]],1),1))[:,None];d=np.linalg.norm((lab-sky)*[.8,1.2,1.2],axis=2)
    m=cv2.morphologyEx((d>17).astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)));m=maior(cv2.dilate(m,np.ones((9,9))))&(m>0);m=tapa(m)
    din=cv2.distanceTransform(m.astype('u1'),cv2.DIST_L2,5);hs=cv2.cvtColor(q,cv2.COLOR_BGR2HSV);azul=(hs[...,0]>92)&(hs[...,0]<116)&(hs[...,1]>62)&(hs[...,2]>105)&(din<w*.03);m0=m&~azul;yc=int(h*.80);m=m&~(cv2.dilate(azul.astype('u1'),np.ones((3,3)))>0);m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)));m=tapa(maior(m));m[yc:]=m0[yc:];m=maior(cv2.dilate(m.astype('u1'),np.ones((9,9))))&m
    esc=1300/h;q=cv2.resize(q,None,fx=esc,fy=esc,interpolation=3);m=cv2.resize(macia(m,1.2,1),(q.shape[1],q.shape[0]),interpolation=3)
    # apaga o registro pintado no tecido
    r=(int(q.shape[1]*(2307-2070)/355),int(q.shape[0]*(330-245)/415));z=np.zeros(m.shape,'u1');cv2.ellipse(z,r,(int(q.shape[1]*.042),int(q.shape[0]*.018)),8,0,360,255,-1);q=cv2.inpaint(q,z,5,cv2.INPAINT_TELEA)
    cv2.imwrite('l/balao.png',q);cv2.imwrite('l/balao_a.png',m);print('balao',q.shape)
def baloes():
    q=corta('5026229',int(538/885*2880),0,1620);y=q.astype('f4');bg=np.stack([cv2.medianBlur(cv2.resize(q,(300,533),interpolation=3)[...,c],101) for c in range(3)],2);bg=cv2.GaussianBlur(cv2.resize(bg,(W,H),interpolation=3),(0,0),12).astype('f4')
    d=np.abs(y-bg).max(2);m=cv2.morphologyEx((d>26).astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9)));n,l,s,c=cv2.connectedComponentsWithStats(m);K=[i for i in range(1,n) if s[i,4]>250]
    a=tapa(np.isin(l,K));n,l,s,c=cv2.connectedComponentsWithStats(a.astype('u1'));K=[i for i in range(1,n)];print('baloes',len(K));g=np.zeros((H,W),'u1')
    ordem=sorted(K,key=lambda i:-s[i,4])
    for j,i in enumerate(ordem):g[cv2.dilate((l==i).astype('u1'),np.ones((7,7)))>0]=j+1
    cen={i:c[i] for i in K}
    for v in((1447,740),(1255,915),(1615,1120)):
        p=((v[0]*1.294-1080-540)/.927+600,(v[1]*1.294-960)/.927+1066);i=min(K,key=lambda i:np.hypot(*(cen[i]-p)));mm=cv2.erode((l==i).astype('u1'),np.ones((9,9)))[...,None];q=np.where(mm>0,cv2.GaussianBlur(cv2.medianBlur(q,21),(0,0),2),q);print('marca',i,cen[i]-p)
    # ceu sem baloes, para surgirem um a um
    ceu=cv2.inpaint(cv2.resize(q,(W//2,H//2),interpolation=3),cv2.dilate(cv2.resize(a.astype('u1'),(W//2,H//2)),np.ones((13,13))),5,cv2.INPAINT_TELEA);ceu=cv2.GaussianBlur(cv2.resize(ceu,(W,H),interpolation=3),(0,0),6)
    salva('baloes',q,a=macia(a,1),id=g,ceu=ceu)
def predio():
    q=corta('7694705',724,0,1308,2325);v=q.max(2);m=(cv2.GaussianBlur(v,(0,0),2)>118).astype('u1');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15)));n,l,s,c=cv2.connectedComponentsWithStats(m);g=np.zeros((H,W),'u1');j=0
    for i in sorted(range(1,n),key=lambda i:-s[i,4]):
        x,y,w,h,a=s[i]
        if (y>1850 and x<480) or a<900 or w>260 or h>330 or a<w*h*.35:continue
        j+=1;g[max(0,y-3):y+h+3,max(0,x-3):x+w+3]=j
    print('janelas',j);brilho=np.clip((cv2.GaussianBlur(v.astype('f4'),(0,0),1)-45)/60,0,1);a=macia(g>0,2).astype('f4')*brilho
    salva('predio',q,id=g,a=a.astype('u1'))
def ceu():
    q=corta('27644692',330,0,3510);y=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype('f4');sm=cv2.GaussianBlur(y,(0,0),3);yy=np.arange(H)[:,None]
    e=((sm<34)&(yy>1500));e=tapa(cv2.morphologyEx(e.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9))));e[2050:]=1;e=maior(e);b=np.argmax(e,0);print('pinh',b[::120])
    e|=yy>=np.maximum(b[None],0)+260
    st=np.clip((y-cv2.GaussianBlur(y,(0,0),9)-22)/50,0,1)*np.clip((1700-yy)/420,0,1);viva=cv2.dilate(np.clip((y-cv2.GaussianBlur(y,(0,0),12)-75)/70,0,1).astype('f4'),np.ones((3,3)))*np.clip((1700-yy)/420,0,1)
    band=np.clip((cv2.GaussianBlur(y,(0,0),45)-38)/28,0,1)
    salva('ceu',q,pin=macia(e,1.2),est=(st*255).astype('u1'),viva=(viva*255).astype('u1'),faixa=(band*255).astype('u1'))
def seq(n,t0,k,rot,w0):
    c=cv2.VideoCapture(f'c/{n}.mp4');f=c.get(5);c.set(1,int(t0*f));o,q=c.read();pos=0
    for j in range(k):
        while pos<round(j/30*f*{'sea':1.5,'road':2.2,'fim':1}[n]):
            o2,q2=c.read();pos+=1
            if o2:q=q2
        z=cv2.rotate(q,cv2.ROTATE_90_CLOCKWISE) if rot else q
        z=cv2.resize(z,(W,H),interpolation=cv2.INTER_AREA);
        if n=='fim':
            r=z[620:1000,380:660].astype(int);e=cv2.GaussianBlur((r[...,1]-(r[...,0]+r[...,2])/2).astype('f4'),(0,0),4);y,x=np.unravel_index(e.argmax(),e.shape)
            if e.max()>8:
                k=np.zeros((H,W),'u1');cv2.circle(k,(380+x,620+y),24,255,-1);s=slice(560,1060);z[s]=cv2.inpaint(z[s],k[s],5,cv2.INPAINT_TELEA)
        cv2.imwrite(f'l/{n}/{j:03d}.jpg',z,[1,96])
def road():
    seq('road',3,84,1,0);q=np.median(np.stack([cv2.imread(f'l/road/{j:03d}.jpg') for j in range(0,84,12)]),0).astype('u1');h=cv2.cvtColor(q,cv2.COLOR_BGR2HSV);b=cv2.GaussianBlur(q,(0,0),2).astype(int)
    from scipy.interpolate import splprep,splev
    pt=np.float32([(197,-6),(165,35),(125,65),(100,105),(93,145),(108,195),(145,240),(170,285),(182,330),(172,375),(150,415),(110,445),(46,486)])*W/270
    tk,_=splprep(pt.T,s=0);C=np.int32(np.stack(splev(np.linspace(0,1,300),tk),1))
    from scipy.ndimage import median_filter,gaussian_filter1d
    cla=(cv2.GaussianBlur(h[...,1],(0,0),1.5)<92)&(b.max(2)>92)
    for volta in range(2):
        D=np.gradient(C.astype(float),axis=0);D/=np.linalg.norm(D,axis=1)[:,None]+1e-6;N=np.stack([-D[:,1],D[:,0]],1);E=[]
        for s in(-1,1):
            r=[]
            for p,n in zip(C,N):
                k=0;ruim=0
                while k<62:
                    x,y=(p+n*s*k).round().astype(int);ok=0<=x<W and 0<=y<H and cla[y,x]
                    if k>10:ruim=0 if ok else ruim+1
                    if ruim>=5:k-=4;break
                    k+=1
                r.append(k)
            r=np.array(r,float);r=median_filter(r,35);E.append(gaussian_filter1d(r,6))
        larg=np.median(E[0]+E[1]);print('largura',larg);meio=(E[1]-E[0])/2;C=C+N*meio[:,None];C=np.stack([gaussian_filter1d(C[:,0],4),gaussian_filter1d(C[:,1],4)],1)
    raio=np.minimum((E[0]+E[1])/2,larg/2*1.25)
    Z=np.zeros((H*2,W*2),'u1');pol=np.vstack([C+N*raio[:,None],(C-N*raio[:,None])[::-1]]);cv2.fillPoly(Z,[np.int32(pol*2)],255);cv2.imwrite('l/road.png',q);cv2.imwrite('l/road_a.png',cv2.GaussianBlur(cv2.resize(Z,(W,H),interpolation=3),(0,0),1.2));C=np.int32(C)
    # lado esquerdo e direito da estrada
    L=np.zeros((H,W),'u1');P2=np.vstack([C,[[-9,H+9],[-9,-9]]]);cv2.fillPoly(L,[P2],255);cv2.imwrite('l/road_esq.png',L)
def sea():seq('sea',4,90,0,0)
def fim():seq('fim',1.2,175,0,0)
if __name__=='__main__':
    F=sys.argv[1:] or 'road sea fim cafe serra balao baloes predio ceu'.split()
    with P(4) as x:
        for r in [x.submit(globals()[f]) for f in F]:r.result()
