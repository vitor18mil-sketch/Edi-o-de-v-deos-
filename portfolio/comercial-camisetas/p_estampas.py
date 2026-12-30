import sys
from limpa import *
from scipy.interpolate import RBFInterpolator
def warp(R,re,ai,box,sm=20):   # re: coords no recorte real x4; ai: coords na peca (px 1x)
    x0,y0,x1,y1=box;f=RBFInterpolator(np.float32(ai)*K,np.float32(re),kernel='thin_plate_spline',smoothing=sm);g=np.mgrid[y0*K:y1*K+16:16,x0*K:x1*K+16:16];m=f(np.stack([g[1].ravel(),g[0].ravel()],1).astype('f4')).reshape(*g.shape[1:],2).astype('f4');yy,xx=np.mgrid[0:(y1-y0)*K,0:(x1-x0)*K].astype('f4');print('erro',np.abs(f(np.float32(ai)*K)-re).mean().round(1));return cv2.remap(R,cv2.remap(m[...,0],xx/16,yy/16,1),cv2.remap(m[...,1],xx/16,yy/16,1),2,borderMode=1)
def fundo(E,lim,s=60):   # tecido da foto real, por baixo da estampa
    d=4;e=cv2.resize(E,None,fx=1/d,fy=1/d,interpolation=cv2.INTER_AREA);med=np.median(e.reshape(-1,3),0);b=np.broadcast_to(med,e.shape).astype('f4')
    for _ in range(4):
        w=(np.abs(e-b).max(2)<lim).astype('f4');w=cv2.erode(w,np.ones((3,3)));b=(cv2.GaussianBlur(e*w[...,None],(0,0),s/d)+b*1e-3)/(cv2.GaussianBlur(w,(0,0),s/d)+1e-3)[...,None]
    return cv2.resize(b,E.shape[1::-1],interpolation=1)
q=sys.argv[1]
if q=='ad':
    P=[(80,497,988,392),(419,365,1322,272),(459,422,1358,345),(143,556,1054,463),(174,693,1092,618),(372,692,1292,622),(782,553,1645,515),(193,722,1106,650),(718,722,1580,685),(222,860,1152,802),(281,903,1215,847),(150,1015,1085,955),(768,1040,1605,1000),(377,908,1328,850),(620,1353,1515,1313),(535,1178,1460,1137),(712,1178,1555,1137),(755,1130,1592,1095),(490,1325,1437,1287),(831,888,1672,858),(848,385,1700,365),(553,335,1440,265),(718,400,1588,350),(520,325,1412,243),(342,1170,1290,1128)]
    F=L_('ad');R=cv2.imread('rad_x4.png').astype('f4');ai=[(310+a/4,280+b/4) for a,b,_,_ in P];re=[((c-920)/1400*3600,d/1400*3600) for _,_,c,d in P];bx=(318,345,534,630);E=warp(R,re,ai,bx,300);cv2.imwrite('E_ad.jpg',E)
    F=fill(F,ret(F,503,288,527,378,1.5),(28,0),20);F=fill(F,glifo(F,412,270,448,287,7),(0,62),10)
    F=fill(F,pol(F,[(320,392),(408,350),(450,346),(512,345),(533,362),(533,505),(515,560),(500,622),(425,622),(372,585),(340,560),(340,500),(322,440)],3),(0,289),60)
    b=fundo(E,14);L=E.mean(2);B=b.mean(2);w=np.clip((L-B-14)/(212-B-14),0,1);k=np.clip((B-L-7)/(B*.30-7),0,1)
    y,x=np.mgrid[0:E.shape[0],0:E.shape[1]].astype('f4');lim=((x/K+bx[0]>507)&(y/K+bx[1]<377))|(y/K+bx[1]>620.5);w[lim]=0;k[lim]=0;bd=np.minimum.reduce([x,y,E.shape[1]-1-x,E.shape[0]-1-y]);k*=np.clip(bd/40,0,1);w*=np.clip(bd/12,0,1)
    k=np.where(cv2.GaussianBlur(k,(0,0),6)>.30,k,0)   # so o preto da estampa, nao ruga
    A=L_('ad')[bx[1]*K:bx[3]*K,bx[0]*K:bx[2]*K].mean(2);ka=np.clip((74-cv2.GaussianBlur(A,(0,0),1.2))/14,0,1);ka=np.where(cv2.GaussianBlur(ka,(0,0),5)>.35,ka,0);X=x/K+bx[0];Y=y/K+bx[1];reg=((X>344)&(X<405.5)&(Y>504)&(Y<546)).astype('f4');reg=cv2.GaussianBlur(reg,(0,0),2);k=k*(1-reg)+ka*reg   # brilho da foto comia o 'ad' preto
    f=F[bx[1]*K:bx[3]*K,bx[0]*K:bx[2]*K];br=np.float32([222,227,232])*np.clip(E/np.maximum(E.mean(2,keepdims=True),1),.93,1.05)*np.clip(L/225,.9,1.06)[...,None];pr=np.float32([31,30,30])*np.clip(L/np.maximum(B*.62,1),.7,1.9)[...,None]
    f[:]=f*(1-w-k*(1-w))[...,None]+pr*(k*(1-w))[...,None]+br*w[...,None];v=(300,190,545,640)
if q=='hb':
    P=[(120,110,101,560),(220,212,173,641),(210,101,172,560),(133,224,103,641),(310,90,247,556),(385,92,320,556),(355,198,284,640),(450,150,391,595),(478,101,432,552),(500,213,435,638),(592,126,581,550),(600,238,581,639),(555,180,539,595),(629,185,623,595),(765,167,762,556),(755,268,762,638),(820,172,828,565),(820,270,830,635),(946,193,943,555),(944,301,943,642),(899,245,902,598),(990,250,985,598),(1108,224,1093,560),(1112,328,1092,647),(1075,280,1058,600),(1140,280,1127,600),(1240,265,1237,564),(1243,367,1237,650),(1207,315,1201,605),(1261,315,1271,605)]
    F=cv2.imread('hb_l.png').astype('f4');bx=(330,378,536,414);C=F[bx[1]*K:bx[3]*K,bx[0]*K:bx[2]*K].copy();w0=np.clip((C.mean(2)-75)/130,0,1);w=np.zeros_like(w0);cen=np.array([137,284,431,581,796,943,1092,1237])
    for c in cen:   # cada letra: 10% mais larga e 20% mais alta, traco mais cheio, como na foto real
        cx=(325+c/6.512-bx[0])*K;cy=(375+142/6.512-bx[1])*K;m=np.zeros_like(w0);h=int(70/6.512*K);m[:,int(cx-h):int(cx+h)]=w0[:,int(cx-h):int(cx+h)];w=np.maximum(w,cv2.warpAffine(m,np.float32([[1.10,0,cx-1.10*cx],[0,1.20,cy-1.2*cy]]),w.shape[::-1],flags=2))
    w=np.clip((cv2.GaussianBlur(w,(0,0),2.2)-.24)/.30,0,1)
    F=fill(F,ret(F,333,383,529,411,2),(0,60),16);f=F[bx[1]*K:bx[3]*K,bx[0]*K:bx[2]*K];gr=np.random.RandomState(2).normal(0,1,w.shape).astype('f4');f[:]=f*(1-w[...,None])+(np.float32([218,223,224])+cv2.GaussianBlur(gr,(0,0),2)[...,None]*8)*w[...,None];v=(300,190,570,450)
if q=='di':
    P=[(475,145,1467,223),(580,145,1520,222),(508,785,1533,711),(628,783,1577,703),(357,220,1410,280),(357,300,1410,332),(755,300,1605,328),(725,222,1590,283),(192,345,1313,382),(192,410,1313,430),(928,357,1667,372),(928,412,1667,415),(265,475,1370,475),(265,540,1370,520),(232,562,1357,545),(232,628,1357,590),(398,650,1460,605),(398,708,1460,648),(687,597,1583,560),(945,597,1683,560),(817,468,1632,462),(815,727,1645,653)]
    F=L_('di');R=cv2.imread('rdi_x4.png').astype('f4');ai=[(500+a/13.846,415+b/13.846) for a,b,_,_ in P];re=[((c-1108)/900*840,d/900*840) for _,_,c,d in P];bx=(506,418,576,478);E=warp(R,re,ai,bx,30);cv2.imwrite('E_di.jpg',E)
    F=espelha(F,455,236,560,372,431,[(484,240),(495,238),(503,250),(521,254),(530,290),(546,350),(540,356),(494,370),(486,368),(478,325),(466,276),(462,268)])
    F=fill(F,pol(F,[(474,314),(486,309),(524,290),(548,350),(540,360),(494,374),(484,370)],2.5),(-72,22),30);F=fill(F,pol(F,[(450,287),(470,277),(471,281),(452,290)],1),(0,62),6)
    F=fill(F,glifo(F,410,260,452,292,8),(0,62),10);F=fill(F,pol(F,[(386,259),(472,257),(462,273),(442,285),(420,285),(398,273)],2.5),(0,62),14);F=fill(F,ret(F,508,421,573,474,2),(0,75),24)
    F*=np.float32([.95,.985,1.06]);b=fundo(E,14,70);w=np.clip((E.min(2)-b.min(2)-12)/(150-b.min(2)-12),0,1);r=np.clip((E[...,2]-E[...,1]-22)/45,0,1)*(1-w);f=F[bx[1]*K:bx[3]*K,bx[0]*K:bx[2]*K];f[:]=f*(1-w-r)[...,None]+np.float32([225,226,228])*w[...,None]+np.float32([52,48,196])*r[...,None];v=(300,190,590,490)
    print('cor real da peca (bgr) e parede',cv2.imread('fotos/real_cinza_azul-image.jpg')[1000:1100,500:700].mean((0,1)),cv2.imread('fotos/real_cinza_azul-image.jpg')[380:460,20:140].mean((0,1)),'ia',F[2200:2400,1600:1800].mean((0,1)))
cv2.imwrite(q+'_l.png',F.clip(0,255).astype('u1'));c=F[v[1]*K:v[3]*K,v[0]*K:v[2]*K]*(1.5 if q=='hb' else 1.15 if q=='ad' else 1);cv2.imwrite('v_'+q+'.jpg',cv2.resize(c.clip(0,255).astype('u1'),None,fx=1000/c.shape[1],fy=1000/c.shape[1],interpolation=3))
