import cv2,numpy as np,json,heapq,sys,os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay
# coordenadas na prancha a.png (x0,y0,escala); ossos: nome:(pai,junta,ponta,raio,z)
G=1.0065
def J(ox,oy,k):return lambda x,y:((x*G-ox)*k,(y*G-oy)*k)
R={}
def rig(n,ox,oy,k,b,**kw):
    f=J(ox,oy,k);R[n]=dict(b={m:(v[0],f(*v[1]),f(*v[2]),v[3]*k,v[4]) for m,v in b.items()},**kw)
def corpo(pelv,peito,pesc,topo,rt=34,rh=52):return{'pelve':(None,pelv,(pelv[0],pelv[1]-12),24,5),'tronco':('pelve',(pelv[0],pelv[1]-14),peito,rt,6),'cabeca':('tronco',pesc,topo,rh,9)}
def membros(d):return d
rig('front',0,0,1820/620,{**corpo((127,385),(127,215),(127,178),(127,60),38),'bE1':('tronco',(45,215),(38,280),10,7),'bE2':('bE1',(38,285),(32,370),9,7),'mE':('bE2',(32,375),(38,415),9,7),'bD1':('tronco',(209,215),(216,280),10,7),'bD2':('bD1',(216,285),(222,370),9,7),'mD':('bD2',(222,375),(216,415),9,7),
 'cE':('pelve',(92,400),(88,475),16,3),'pE':('cE',(88,480),(84,540),14,3),'peE':('pE',(82,548),(60,585),14,4),'cD':('pelve',(162,400),(166,475),16,3),'pD':('cD',(166,480),(170,540),14,3),'peD':('pD',(172,548),(194,585),14,4)})
rig('wave',593,0,1820/620,{**corpo((740,385),(735,215),(712,182),(695,60),38),'bE1':('tronco',(650,215),(635,280),10,7),'bE2':('bE1',(634,285),(622,370),9,7),'mE':('bE2',(622,375),(628,418),9,7),'bD1':('tronco',(795,205),(850,205),10,7),'bD2':('bD1',(858,205),(880,135),9,7),'mD':('bD2',(884,125),(888,75),10,7),
 'cE':('pelve',(708,400),(706,475),16,3),'pE':('cE',(706,480),(702,540),14,3),'peE':('pE',(700,548),(680,585),14,4),'cD':('pelve',(775,400),(782,475),16,3),'pD':('cD',(782,480),(790,540),14,3),'peD':('pD',(794,548),(820,585),14,4)})
rig('point',1470,0,1820/620*1680/1820*1.0,{**corpo((1625,385),(1620,215),(1605,180),(1595,60),36),'bE1':('tronco',(1535,215),(1512,280),10,7),'bE2':('bE1',(1510,285),(1495,360),9,7),'mE':('bE2',(1495,366),(1500,405),9,7),'bD1':('tronco',(1680,200),(1730,195),10,7),'bD2':('bD1',(1738,195),(1825,178),9,7),'mD':('bD2',(1830,177),(1895,155),10,7),
 'cE':('pelve',(1590,400),(1582,475),16,3),'pE':('cE',(1582,480),(1572,540),14,3),'peE':('pE',(1570,548),(1548,588),14,4),'cD':('pelve',(1658,400),(1668,475),16,3),'pD':('cD',(1668,480),(1675,540),14,3),'peD':('pD',(1680,548),(1705,588),14,4)})
rig('walk',259,0,1820/620,{**corpo((412,378),(410,220),(420,178),(405,60),30),'bE1':('tronco',(368,215),(345,275),12,8),'bE2':('bE1',(343,285),(325,360),9,8),'mE':('bE2',(324,366),(322,405),9,8),'bD1':('tronco',(448,240),(470,290),8,2),'bD2':('bD1',(474,296),(530,330),8,2),'mD':('bD2',(532,332),(565,362),9,2),
 'cE':('pelve',(398,395),(385,470),15,3),'pE':('cE',(383,478),(325,530),12,3),'peE':('pE',(318,538),(340,585),13,3),'cD':('pelve',(432,395),(470,470),15,5),'pD':('cD',(474,478),(502,540),12,5),'peD':('pD',(506,552),(558,558),13,5)})
rig('jump',940,0,1592/620,{**corpo((1215,410),(1212,240),(1205,205),(1190,65),40),'bE1':('tronco',(1125,215),(1080,170),11,7),'bE2':('bE1',(1072,162),(1020,120),10,7),'mE':('bE2',(1014,114),(975,85),13,7),'bD1':('tronco',(1300,205),(1330,170),11,7),'bD2':('bD1',(1336,162),(1385,115),10,7),'mD':('bD2',(1390,108),(1415,60),13,7),
 'cE':('pelve',(1180,425),(1175,495),17,4),'pE':('cE',(1168,505),(1115,490),14,3),'peE':('pE',(1104,488),(1070,535),15,4),'cD':('pelve',(1255,415),(1325,455),17,4),'pD':('cD',(1330,465),(1275,508),14,3),'peD':('pD',(1262,515),(1262,575),15,4)})
rig('pixel-art',0,620,2.4,{**corpo((282,1025),(282,850),(275,820),(255,680),38),'bE1':('tronco',(195,835),(150,790),11,7),'bE2':('bE1',(142,782),(92,745),10,7),'mE':('bE2',(84,738),(45,710),14,7),'bD1':('tronco',(370,820),(395,790),11,7),'bD2':('bD1',(402,780),(448,735),10,7),'mD':('bD2',(454,728),(480,680),14,7),
 'cE':('pelve',(245,1045),(240,1115),17,4),'pE':('cE',(232,1125),(175,1108),14,3),'peE':('pE',(165,1105),(128,1155),15,4),'cD':('pelve',(325,1035),(390,1075),17,4),'pD':('cD',(395,1085),(345,1128),14,3),'peD':('pD',(330,1135),(328,1195),15,4)})
rig('editorial',534,620,1263/620,{**corpo((690,960),(690,820),(690,770),(690,660),28,42),'bE1':('tronco',(625,820),(600,870),10,8),'bE2':('bE1',(597,878),(582,945),8,8),'mE':('bE2',(581,952),(580,995),8,8),'bD1':('tronco',(745,790),(785,793),9,4),'bD2':('bD1',(792,793),(885,790),8,4),'mD':('bD2',(892,790),(960,775),9,4),
 'cE':('pelve',(672,975),(650,1055),14,3),'pE':('cE',(646,1063),(605,1135),11,3),'peE':('pE',(598,1145),(620,1195),12,3),'cD':('pelve',(708,975),(735,1060),14,5),'pD':('cD',(738,1070),(765,1160),11,5),'peD':('pD',(770,1172),(840,1190),12,5)})
rig('comic-pop',985,620,1207/620,{**corpo((1205,955),(1290,830),(1305,790),(1315,690),36,48),'bE1':('tronco',(1165,790),(1110,790),12,8),'bE2':('bE1',(1100,795),(1072,870),11,8),'mE':('bE2',(1069,878),(1062,915),13,8),'bD1':('tronco',(1375,810),(1420,808),12,7),'bD2':('bD1',(1428,807),(1530,795),11,7),'mD':('bD2',(1540,793),(1625,775),12,7),
 'cE':('pelve',(1185,1000),(1150,1085),19,3),'pE':('cE',(1140,1090),(1055,1050),15,3),'peE':('pE',(1042,1045),(1000,1095),17,3),'cD':('pelve',(1225,985),(1320,1040),20,5),'pD':('cD',(1325,1055),(1345,1150),15,5),'peD':('pD',(1352,1168),(1420,1165),18,5)})
I3=lambda X,Y:((180+X/3)/(1231/620)/G+1644/G,(690+Y/3)/(1231/620)/G+620/G)
rig('3d-cinema',1644,620,1231/620,{**corpo((1832,985),(1835,850),(1838,800),(1835,690),32,48),'bE1':('tronco',(1765,820),(1735,770),11,7),'bE2':('bE1',(1730,762),(1695,700),9,7),'mE':('bE2',(1691,692),(1680,645),13,7),'bD1':('tronco',(1905,850),(1920,890),10,7),'bD2':('bD1',(1924,897),(1955,955),9,7),'mD':('bD2',(1958,962),(1975,995),10,7),
 'cE':('pelve',I3(910,150),I3(650,650),14,3),'pE':('cE',I3(610,700),I3(350,1010),12,3),'peE':('pE',(1780,1142),(1790,1190),13,3),'cD':('pelve',I3(610,130),I3(790,660),16,5),'pD':('cD',I3(805,710),I3(910,1150),12,5),'peD':('pD',(1895,1162),(1925,1195),14,5)})
# 3D em três camadas: perna de trás, perna da frente, tronco
_o=cv2.imread('art/3d-cinema.png',-1);_h,_w=_o.shape[:2];_p=lambda L:np.array([[(180+x/3)*16,(690+y/3)*16] for x,y in L],np.int32)
def _m(L,s=.7):
    m=np.zeros((_h,_w),np.uint8);cv2.fillPoly(m,[_p(L)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),s)/255.
def _g(n,c,a):
    r=np.dstack([c,np.clip(a,0,255)]).astype(np.uint8);cv2.imwrite(f'art/{n}.png',r)
A0=_o[:,:,3].astype(float);C0=_o[:,:,:3].astype(float)
hem=[(300,-3000),(300,20),(370,34),(500,36),(620,46),(760,80),(860,98),(985,96),(1030,70),(1100,120),(1700,500),(1700,-3000)]
esq=[(-1000,-3000),(300,-3000),(300,20),(-1000,20)]
per=[(330,-60),(345,60),(358,180),(412,262),(528,462),(575,566),(658,700),(660,745),(690,812),(700,860),(700,1700),(1700,1700),(1700,900),(1010,900),(945,680),(896,470),(822,247),(800,200),(720,110),(860,90),(860,-60)]
tr=[(-300,480),(528,462),(575,566),(658,700),(660,745),(690,812),(700,860),(700,1700),(-300,1700)]
mH=np.maximum(_m(hem,.5),_m(esq,.5));mN=_m(per);mT=_m(tr)
cz=C0[(A0>250)&(_m([(420,760),(620,680),(560,880),(380,960)])>.9)].mean(0)
_g('3d-cinema-3',C0,A0*mH)
# perna da frente sobe por baixo da camiseta
cob=_m([(368,-40),(372,60),(800,60),(990,100),(985,-40)]);aN=np.maximum(A0*mN*(1-mH*.999),0);fN=C0.copy();u=(cob>0)&(mH>.02);fN[u]=C0[(A0>250)&(_m([(480,150),(640,120),(700,250),(560,250)])>.9)].mean(0)
sup=np.maximum(A0*_m([(345,20),(990,60),(985,130),(960,250),(930,330),(896,470),(822,247),(500,240),(412,262)])*(1-mH),0)
_g('3d-cinema-2',fN,np.maximum(np.maximum(aN,cob*255*mH),0))
# perna de trás completa por trás da outra
esc=_m([(760,-20),(988,-20),(978,120),(955,260),(905,460),(840,640),(740,770),(690,812),(655,745),(560,640),(528,480),(620,330),(720,180)],1.2)
f=C0*1.;k=np.clip(esc*1.0,0,1);vis=np.clip(A0/255*np.maximum(mT,_m([(822,247),(896,470),(1000,470),(1000,95),(860,95),(800,200)])),0,1)[:,:,None]
f=f*vis+(cz*.86)*(1-vis);_g('3d-cinema-1',f,np.maximum(vis[:,:,0]*255*(1-mH*.0),esc*255))
S3={'3d-cinema-1':('pelve','cE','pE','peE'),'3d-cinema-2':('pelve','cD','pD','peD'),'3d-cinema-3':('tronco','cabeca','bE1','bE2','mE','bD1','bD2','mD')}
for k in S3:R[k]=R['3d-cinema']
del R['3d-cinema']
os.makedirs('bon',exist_ok=True);prev=[]
for n in sys.argv[1:] or R:
    o=cv2.imread(f'art/{n}.png',-1);h,w=o.shape[:2];q=max(4,round(h/230));A=cv2.dilate((o[:,:,3]>30).astype(np.uint8),np.ones((3,3)))
    m=cv2.resize(A,(w//q+1,h//q+1),interpolation=cv2.INTER_AREA)>0;id=-np.ones(m.shape,int);id[m]=np.arange(m.sum());E=[]
    for dy,dx,c in((0,1,1),(1,0,1),(1,1,1.414),(1,-1,1.414)):
        a=id[:m.shape[0]-dy,max(0,-dx):m.shape[1]-max(0,dx)];b=id[dy:,max(0,dx):m.shape[1]+min(0,dx)];k=(a>=0)&(b>=0);E.append((a[k],b[k],np.full(k.sum(),c)))
    I,Jx,C=[np.concatenate(x) for x in zip(*E)];N=m.sum();g=coo_matrix((C,(I,Jx)),(N,N)).tocsr();B=R[n]['b'];nm=list(B);ys,xs=np.where(m);D=[]
    for b in nm:
        _,p,t,r,z=B[b];s=np.array([np.array(p)*(1-u)+np.array(t)*u for u in np.linspace(0,1,24)])/q;ix=set()
        for sx,sy in s:ix.add(int(((xs-sx)**2+(ys-sy)**2).argmin()))
        d=dijkstra(g,directed=False,indices=list(ix),min_only=True);D.append(np.maximum(0,np.nan_to_num(d,posinf=1e4)*q-r))
    D=np.array(D)/h;W=1/(D+.006)**3.2
    if n in S3:W[[i for i,b in enumerate(nm) if b not in S3[n]]]=0
    W/=W.sum(0)
    # malha
    st=h/115;P=[]
    kz=int(st*1.25);dm=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*kz+1,)*2));Ap=(o[:,:,3]>8).astype(np.uint8)
    for j,y in enumerate(np.arange(0,h+st,st*.87)):
        for x in np.arange(-(j%2)*st/2,w+st,st):
            xi,yi=int(min(max(x,0),w-1)),int(min(max(y,0),h-1))
            if dm[yi,xi]:P.append((x,y))
    P=np.array(P);T=Delaunay(P).simplices;K=[]
    for t in T:
        c=P[t].mean(0);e=max(np.linalg.norm(P[t[i]]-P[t[i-1]]) for i in range(3))
        if e<st*1.6:
            # só fica o triângulo que encosta no desenho: contorno sempre coberto
            q0=np.maximum(np.floor(P[t].min(0)).astype(int)-1,0);q1=np.ceil(P[t].max(0)).astype(int)+2;sub=Ap[q0[1]:q1[1],q0[0]:q1[0]]
            if sub.size:
                mm=np.zeros(sub.shape,np.uint8);cv2.fillConvexPoly(mm,np.round(P[t]-q0).astype(np.int32),1)
                if (mm&sub).any():K.append(t)
    from scipy.spatial import cKDTree
    kd=cKDTree(np.c_[xs,ys]*q);_,ii=kd.query(P);w4=W[:,ii].T
    zt=[float((w4[t].mean(0)*np.array([B[b][4] for b in nm])).sum()) for t in K];K=[K[i] for i in np.argsort(zt,kind='stable')]
    json.dump({'w':w,'h':h,'ossos':[[b,B[b][0],*map(lambda v:round(v,1),(*B[b][1],*B[b][2]))] for b in nm],'v':[round(float(x),1) for x in P.ravel()],'t':[int(x) for t in K for x in t],'p':[round(float(x),3) for x in w4.ravel()]},open(f'bon/{n}.json','w'))
    v=np.full((h,w,3),(110,150,90),np.uint8);a=o[:,:,3:]/255.;v=(v*(1-a)+o[:,:,:3]*a).astype(np.uint8);hu=np.array([cv2.cvtColor(np.uint8([[[i*179//len(nm),255,255]]]),cv2.COLOR_HSV2BGR)[0,0] for i in range(len(nm))])
    for (x,y),ww in zip(P,w4):cv2.circle(v,(int(x),int(y)),max(2,h//250),tuple(int(c) for c in (ww@hu)),-1)
    for b in nm:cv2.line(v,tuple(int(x) for x in B[b][1]),tuple(int(x) for x in B[b][2]),(255,255,255),max(2,h//200));cv2.circle(v,tuple(int(x) for x in B[b][1]),h//110,(0,0,255),-1)
    prev.append(cv2.resize(v,(int(w*760/h),760)));print(n,len(P),len(K))
if len(prev)>5:cv2.imwrite('r.png',np.vstack([np.pad(x,((0,0),(0,3000-x.shape[1]),(0,0))) for x in (np.hstack(prev[:5]),np.hstack(prev[5:]))]))
