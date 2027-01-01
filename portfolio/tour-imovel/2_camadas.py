"""Separa a foto em camadas com distância própria e pinta o que fica escondido atrás de cada objeto.
Uso: python3 2_camadas.py fachada|sala   (rodar na pasta com as fotos, *_d.npy e model/)"""
import cv2,numpy as np,onnxruntime as ort,sys
W,H=2600,1734
o=ort.SessionOptions();o.intra_op_num_threads=2
lama=ort.InferenceSession('model/lama.onnx',o)
def poly(ps,ox=0,k=1.,soft=0):
    m=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(m,[np.round((np.array(p,float)*k+[ox,0])*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return cv2.GaussianBlur(m,(0,0),soft) if soft else m
def inpaint(im,mask,x0,x1):
    """LaMa em ladrilhos, na metade da resolução; só troca os pixels da máscara."""
    s=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA);m=(cv2.resize(mask,(W//2,H//2))>20).astype(np.uint8)
    out=s.copy();todo=m.copy();T=512
    xs=list(range(x0//2,max(x1//2-T,x0//2)+1,(x1//2-x0//2-T)//2 or 1));ys=[0,(H//2-T),]
    ys=[0,H//4-T//2,H//2-T]
    for y in ys:
        for x in xs:
            x=min(x,W//2-T);mm=todo[y:y+T,x:x+T]
            if not mm.any(): continue
            a=out[y:y+T,x:x+T][...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
            r=lama.run(None,{lama.get_inputs()[0].name:a,lama.get_inputs()[1].name:mm[None,None].astype(np.float32)})[0][0].transpose(1,2,0)[...,::-1]
            r=np.clip(r if r.max()>2 else r*255,0,255)
            c=np.zeros((T,T),np.uint8);b=24;c[(b if y else 0):(T-b if y+T<H//2 else T),b:T-b]=1
            k=(mm*c)>0;out[y:y+T,x:x+T][k]=r[k];todo[y:y+T,x:x+T][k]=0
    big=cv2.resize(out,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a=(cv2.GaussianBlur((cv2.dilate(mask,np.ones((5,5)))>20).astype(np.float32),(0,0),1.5))[...,None]
    return np.clip(im*(1-a)+big*a,0,255).astype(np.uint8)
def rim(d,R):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*R+1,2*R+1));e=cv2.erode(d,k)
    return ((d>1.3*e+.02)).astype(np.uint8)*255,e
def crisp(d):
    """Troca a rampa borrada das bordas por um degrau limpo."""
    k=np.ones((9,9));hi=cv2.dilate(d,k);lo=cv2.erode(d,k);b=hi>1.13*lo+.013
    return np.where(b,np.where(d>lo+.35*(hi-lo),hi,lo),d).astype(np.float32)
def pushpull(im,keep):
    """Preenche o que falta só com as cores de keep (bom para céu)."""
    P=[(im.astype(np.float32)*keep[...,None],keep.astype(np.float32))]
    while min(P[-1][1].shape)>4:
        a,w=P[-1];P.append((cv2.pyrDown(a),cv2.pyrDown(w)))
    a,w=P[-1];f=a/np.maximum(w,1e-6)[...,None]
    for a,w in P[-2::-1]:
        u=cv2.resize(f,w.shape[::-1],interpolation=cv2.INTER_LINEAR);f=np.where(w[...,None]>.02,a/np.maximum(w,1e-6)[...,None],u)
    f=cv2.GaussianBlur(f,(0,0),3);k=cv2.GaussianBlur(cv2.erode(keep.astype(np.float32),np.ones((5,5))),(0,0),1)[...,None]
    return im*k+f*(1-k)
def nearest(d,ok):
    _,l=cv2.distanceTransformWithLabels((~ok).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    v=np.zeros(l.max()+1,np.float32);v[l[ok]]=d[ok];return v[l]
def auto(name,im,d,x0,x1,R=60):
    """Camada da frente (com rasgo nas bordas) + camada de trás pintada."""
    # a distância do objeto avança 5 px além da borda; o recorte acontece antes, onde ela ainda é constante
    D=lambda n:cv2.dilate(d,np.ones((n,n)))
    J=lambda h:h>1.12*d+.012
    d1=np.where(J(D(3)),D(3),d);h=D(13);df=np.where(J(h),h,d).astype(np.float32)
    af=1-(J(D(17))&~J(D(3))).astype(np.float32)
    m,e=rim(d1,R);keep=cv2.dilate(m,np.ones((9,9)))==0
    pp=pushpull(np.dstack([d*1e3]*3),keep)[...,0]/1e3
    lim=cv2.GaussianBlur(e,(0,0),5)
    bd=np.where(m>0,np.where(e>.09,np.clip(pp,e,1.3*e+.03),lim),d)
    bd=np.where(keep,d,np.where(m>0,bd,np.minimum(d,bd)))
    bg=inpaint(im,cv2.dilate(m,np.ones((7,7))),x0,x1)
    return [dict(im=bg,d=bd*.985,a=np.ones((H,W),np.float32)),dict(im=im,d=df,a=af)]
def tarde(im,y,fora,nv=None):
    """Luz de fim de tarde. Só muda cor e exposição, nunca forma."""
    x=im.astype(np.float32)/255;L=(x@np.array([.114,.587,.299],np.float32))[...,None]
    if fora is not None:
        t=np.clip(y/HZ,0,1);P_=np.array([0,.35,.65,.88,1.]);cor=np.array([[.70,.52,.38],[.74,.60,.50],[.72,.67,.70],[.62,.73,.92],[.56,.76,.98]])  # BGR do alto ao horizonte
        g=np.stack([np.interp(t,P_,cor[:,i]) for i in range(3)],-1)[:,None,:].astype(np.float32)
        alto=(y<HZ)[:,None,None];azul=np.clip((x[...,:1]-x[...,2:])*4+.1,0,1);claro=np.clip((L-.6)*3,0,1)
        Ls=cv2.GaussianBlur(L[...,0],(0,0),4);lg=lambda q:cv2.resize(cv2.GaussianBlur(cv2.resize(q,None,fx=.1,fy=.1,interpolation=cv2.INTER_AREA),(0,0),11),q.shape[::-1])
        med=lg(Ls*nv[...,0])/np.maximum(lg(nv[...,0]),.02)                       # média só do céu de verdade
        nuv=(np.clip((Ls-med)*.9,-.08,.2))[...,None]*nv
        ceu=g*(.97+nuv)+np.maximum(nuv,0)*np.array([.25,.35,.55])
        perto=np.clip(1-(y-HZ)/260,0,1)[:,None,None]
        nevoa=np.exp(-np.maximum(y-HZ,0)/16)[:,None,None];mar=(x*np.array([.60,.62,.70])+perto*np.array([.10,.14,.22])*azul)*(1-.6*nevoa)+np.array([.56,.72,.92])*.6*nevoa
        k=np.where(alto,fora,azul*fora);q=np.clip((L-.6)*2.2,0,1);x=np.where(alto,ceu,mar)*k+x*np.array([.72,.86,.97])*(.88-.14*q)*(1-k)
    else:
        q=np.clip((L-.5)*2,0,1)
        x=x*(np.array([.90,.96,1.02])*(1-q)+np.array([.72,.84,.95])*q);x=np.clip(x,0,1)**1.12
    return np.clip(x*255,0,255).astype(np.uint8)
HZ=870
def save(n,L,x0,x1,foto=None,base=None,luz=None,nuvem=None):
    """Onde a camada é a própria foto, usa a foto em 5200 px; o que foi pintado vem ampliado."""
    src=cv2.resize(cv2.imread(foto),(2*W,2*H),interpolation=cv2.INTER_AREA)[:,2*x0:2*x1]
    y=(np.arange(2*H)+.5)/2
    for i,l in enumerate(L):
        im=l['im'][:,x0:x1];h,w=im.shape[:2]
        ig=cv2.erode((np.abs(im.astype(int)-base[:,x0:x1]).max(-1)<2).astype(np.uint8),np.ones((5,5)))
        ig=cv2.GaussianBlur(cv2.resize(ig.astype(np.float32),(2*w,2*h)),(0,0),2)[...,None]
        g=src*ig+cv2.resize(im,(2*w,2*h),interpolation=cv2.INTER_CUBIC)*(1-ig);g=np.clip(g,0,255).astype(np.uint8)
        if luz: g=tarde(g,y,None if luz[i] is None else cv2.resize(luz[i][:,x0:x1],(2*w,2*h))[...,None],None if nuvem is None else cv2.resize(nuvem[:,x0:x1],(2*w,2*h))[...,None])
        a=cv2.resize((np.clip(l['a'],0,1)*255).astype(np.uint8)[:,x0:x1],(2*w,2*h),interpolation=cv2.INTER_LINEAR)
        np.savez(f'{n}_{i}.npz',d=l['d'].astype(np.float32)[:,x0:x1],x0=x0);cv2.imwrite(f'{n}_{i}.png',np.dstack([g,a]),[cv2.IMWRITE_PNG_COMPRESSION,1])
    print(n,len(L),'camadas')
def peca(im,d,mask,base_d=None,soft=1.0):
    """Objeto recortado com distância lisa própria."""
    de=nearest(d,cv2.erode(mask,np.ones((7,7)))>0) if base_d is None else base_d
    return dict(im=im,d=cv2.GaussianBlur(de.astype(np.float32),(0,0),4),a=cv2.GaussianBlur((mask>0).astype(np.float32),(0,0),soft))
if sys.argv[1]=='fachada':
    im=cv2.resize(cv2.imread('31817157.jpg'),(W,H),interpolation=cv2.INTER_AREA);d=np.load('31817157_d.npy')
    im0=im.copy();g_=cv2.circle(np.zeros((H,W),np.uint8),(1187,173),30,1,-1);im=np.where(cv2.dilate(g_,np.ones((9,9)))[...,None]>0,cv2.inpaint(im,g_,15,cv2.INPAINT_TELEA),im)
    d=np.maximum(d,.004);x0,x1=400,1900
    casa=poly([[(0,900),(412,896),(901,900),(901,840),(822,839),(822,765),(905,736),(904,673),(821,661),(821,632),(897,581),(864,572),(861,531),
      (1063.5,341.5),(1156.5,381),(1160,377),(1600,50),(1781,254),(1900,200),(2600,-150),(2600,1734),(0,1734)]])
    furo=poly([[(1099,479),(1275,525),(1275,548),(1172.5,581.5),(1099,564)],[(1050,519),(1017.5,541),(1050,548)]])
    casa=np.minimum(casa,255-furo)
    longe=pushpull(im,(cv2.dilate(casa,np.ones((9,9)))==0));dl=np.where(casa==0,np.minimum(d,.05),0.);dl=pushpull(np.dstack([dl]*3)*1e3,cv2.dilate(casa,np.ones((15,15)))==0)[...,0]/1e3
    col=[([(905,552),(947.5,552),(944.5,1028),(901,1027)],.147),([(1049,444),(1100.5,444),(1097.5,1044),(1072,1054),(1065,1064),(1044,1064)],.179)]
    C=[poly([p]) for p,_ in col];Cm=cv2.dilate(np.maximum(*C),np.ones((11,11)))
    # espreguiçadeiras: tudo que está mais perto que o plano da piscina
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    zona=poly([[(440,745),(560,705),(600,688),(720,692),(812,706),(800,735),(775,770),(700,792),(655,800),(655,835),(540,868),(500,820)]],k=W/1500)>0
    anel=(poly([[(330,650),(860,705),(640,812),(330,900)]],k=W/1500)>0)&~(cv2.dilate(zona.astype(np.uint8),np.ones((25,25)))>0)
    A=np.c_[xx[anel],yy[anel],np.ones(anel.sum())][::15];z=d[anel][::15];w=np.ones(len(z))
    for _ in range(15):
        q=np.linalg.lstsq(A*w[:,None],z*w,rcond=None)[0];w=1/np.sqrt(np.abs(A@q-z)+.003)
    piso=q[0]*xx+q[1]*yy+q[2];esp=((d-piso>.022)&zona).astype(np.uint8)
    esp=cv2.morphologyEx(esp,cv2.MORPH_OPEN,np.ones((3,3)))
    esp=(cv2.GaussianBlur(esp.astype(np.float32),(0,0),2)>.5).astype(np.uint8)
    de=(piso*np.median((d/piso)[cv2.erode(esp,np.ones((9,9)))>0])).astype(np.float32)
    Em=cv2.dilate(esp,np.ones((15,15)))*255
    zb=poly([[(606,632),(608,612),(640,606),(690,582),(740,584),(762,588),(779,592),(779,632),(690,650),(645,648)]],k=W/1500)>0
    luma=im.mean(-1);tras=((luma<92)&zb).astype(np.uint8);tras=cv2.morphologyEx(tras,cv2.MORPH_CLOSE,np.ones((5,5)))
    tras[:,int(761*W/1500):][:int(590*W/1500)]=0
    dt=q[0]*xx+q[1]*np.float32(622*W/1500)+q[2]                   # em pé, na distância do próprio pé
    Em2=cv2.dilate(tras,np.ones((11,11)))*255
    semcol=inpaint(im,np.maximum.reduce([Cm,Em,Em2]),x0,x1)
    print('espreguicadeira',esp.sum(),'erro do plano',np.median(np.abs(A@q-z)))
    ok=(cv2.erode(casa,np.ones((15,15)))>0)&(d>.05)&(cv2.dilate(Cm,np.ones((9,9)))==0)
    ok[1100:]=True
    pe=cv2.GaussianBlur(cv2.dilate(Em,np.ones((41,41))).astype(np.float32)/255,(0,0),9);pe=np.clip(pe*1.6,0,1)
    chao=poly([[(240,596),(470,584),(555,583),(660,584),(764,606),(951,642),(990,656),(1060,668),(1500,700),(1500,1003),(240,1003)]],k=W/1500,soft=2)/255.
    pe=np.maximum(pe,chao*np.clip((xx-560)/60,0,1))   # piscina e piso: um plano só
    d=(piso*pe+d*(1-pe)).astype(np.float32)
    dc=crisp(nearest(d,ok))
    L=auto('f',semcol,dc,x0,x1,64)
    for l in L: l['a']=l['a']*np.minimum(casa/255.,1)
    L=[dict(im=longe.clip(0,255).astype(np.uint8),d=np.maximum(dl,.004).astype(np.float32),a=np.ones((H,W),np.float32))]+L
    for m,(p,v) in zip(C,col): L.append(dict(im=im,d=np.full((H,W),v,np.float32),a=m/255.))
    L.append(peca(im,d,tras,dt))
    L.append(dict(im=im,d=de,a=cv2.GaussianBlur(esp.astype(np.float32),(0,0),1.1)))
    save('fachada',L,x0,x1,'31817157.jpg',im0)
    k=W/1500
    pool=poly([[(275,592),(440,583),(560,612),(880,715),(600,815),(400,880),(175,990),(205,800),(320,770),(318,600)]],k=k)
    lou=poly([[(452,740),(560,722),(600,692),(700,692),(800,710),(775,762),(660,785),(642,830),(540,858)]],k=k)
    w=cv2.GaussianBlur(cv2.erode(pool,np.ones((9,9)))*(1-cv2.dilate(lou,np.ones((9,9)))/255.).astype(np.float32),(0,0),7)
    cv2.imwrite('fachada_agua.png',w[:,x0:x1].astype(np.uint8))
elif sys.argv[1]=='sala':
    im=cv2.resize(cv2.imread('31817163.jpg'),(W,H),interpolation=cv2.INTER_AREA);d=np.load('31817163_d.npy')
    X=1050;x0,x1=850,2200
    panes=[[(50,155),(190,70),(190,165),(50,250)],[(205,58),(290,0),(398,0),(398,62),(205,165)],[(412,0),(498,0),(412,45)],
     [(50,275),(192,205),(192,603),(50,632)],[(205,200),(397,100),(397,562),(205,600)],[(413,92),(590,0),(688,0),(688,505),(413,555)],
     [(712,0),(1085,0),(1090,60),(1125,95),(1125,418),(712,498)],[(50,655),(192,632),(192,1025),(50,1003)],[(203,630),(397,600),(397,1060),(203,1028)],
     [(412,597),(686,552),(686,1105),(412,1065)],[(710,548),(1118,478),(1118,1175),(710,1112)]]
    P=poly(panes,X)
    balls=[(1068,292.6,43.5,50),(1017.6,597,48.5,52),(1091.5,472.7,44,49.5),(1145.5,456,43.5,52),(1177,546.6,41,45),(1222.5,522,34,39)]
    cords=[(1069.6,1070.8,246),(1016.6,1020.4,548),(1089.2,1091.6,428),(1140.2,1141.7,408),(1177.1,1178.2,503),(1225.7,1226.2,487)]
    B=np.zeros((H,W),np.uint8);C=B.copy();bd=np.zeros((H,W),np.float32)
    for (a,b,y),(cx,cy,rx,ry) in zip(cords,balls):
        v=.27
        cv2.line(C,(int(a*16),0),(int(b*16),int(y*16)),255,3,cv2.LINE_AA,4)
        cv2.ellipse(B,(int(cx*16),int(cy*16)),(int(rx*16),int(ry*16)),-12,0,360,255,-1,cv2.LINE_AA,4)
    sofa=poly([[(1733,1322),(1752,1317),(2240,1420),(2240,1740),(1588,1740),(1488,1676)],[(560,1180),(763,1274),(901,1378),(1092,1499),(1432,1692),(1400,1740),(560,1740)]]);s2=poly([[(1135,1082),(1250,1052),(1350,1056),(1410,1080),(1480,1080),(1590,1105),(1665,1105),(1750,1125),(1810,1144),(1806,1200),(1785,1230),(1733,1300),(1672,1392),(1490,1335),(1317,1257),(1135,1196)]])
    SM=cv2.dilate(np.maximum(sofa,s2),np.ones((13,13)))
    lum=np.maximum(B,C);lumw=cv2.dilate(lum,np.ones((9,9)))
    # interior: o vidro é um plano só; caixilhos moram nele
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    s=(slice(20,430,7),slice(1260,2120,7));A=np.c_[xx[s].ravel(),yy[s].ravel(),np.ones(xx[s].size)];z=d[s].ravel();w=np.ones(len(z))
    for _ in range(20):
        p=np.linalg.lstsq(A*w[:,None],z*w,rcond=None)[0];w=1/np.sqrt(np.abs(A@p-z)+.003)
    ax=np.array([1100,1462,1760,2168.]);ay=np.array([1018,1085,1130,1192]);az=np.array([cv2.blur(d,(9,9))[y,int(x)] for x,y in zip(ax,ay)]);print('base do vidro',az)
    A2=np.r_[A[::40]*w[::40,None],np.c_[ax,ay,np.ones(4)]*60];p=np.linalg.lstsq(A2,np.r_[z[::40]*w[::40],az*60],rcond=None)[0]
    G=np.maximum(p[0]*xx+p[1]*yy+p[2],.05);print('plano do vidro',p)
    win=poly([[(36,150),(190,55),(280,-5),(1085,-5),(1090,70),(1150,95),(1150,490),(1128,1190),(706,1122),(36,1012)]],X)
    di=np.where(cv2.dilate(win,np.ones((5,5)))>0,G,d)
    # limpar o rastro das luminárias na profundidade da parede
    di=np.where((lumw>0)&(win==0),cv2.inpaint((np.clip(di,0,1)*255).astype(np.uint8),cv2.dilate(lumw,np.ones((15,15))),9,cv2.INPAINT_TELEA)/255.,di).astype(np.float32)
    clean=inpaint(im,lumw,x0,x1)
    ds2=nearest(d,cv2.erode(s2,np.ones((15,15)))>0)
    dsofa=nearest(d,cv2.erode(sofa,np.ones((15,15)))>0)
    so_chao=inpaint(clean,np.where(xx<1830,SM,0).astype(np.uint8),x0,x1)
    di=np.where((SM>0)&(xx<1830),nearest(di,SM==0),di).astype(np.float32)
    inner=auto('s',so_chao,crisp(di),x0,x1,50)
    cut=1-P/255.
    for l in inner: l['a']=np.where(win>0,cut,l['a']*1.)
    # fora: céu e mar longe; terraço, colunas e laje na distância certa
    k=.0008;hz=860
    do=np.maximum((yy-hz)*k,.004)
    roof=poly([[(165,100),(240,60),(412,240),(893,32),(890,-5),(1230,-5),(1230,100),(880,208),(385,372),(365,388),(302,352),(205,390),(150,390)]],X)
    c1=poly([[(893,120),(985,120),(980,1028),(890,1022)]],X);c2=poly([[(380,310),(434,300),(434,972),(380,968)]],X)
    wall=poly([[(0,0),(215,60),(215,985),(0,1010)]],X);bal=poly([[(205,500),(302,540),(310,690),(205,695)]],X)
    for m,v in((roof,.095),(bal,.08),(c2,.0896),(c1,.105),(wall,.088)): do=np.where(m>0,np.maximum(do,v),do)
    frames=((win>0)&(P<250)).astype(np.uint8)*255;frames=cv2.dilate(frames,np.ones((17,17)))
    outimg=inpaint(im,np.maximum(frames,np.where(win>0,lumw,0).astype(np.uint8)),x0,x1)
    outer=auto('o',outimg,do.astype(np.float32),x0,x1,90)
    ceu=(do<.006)&(cv2.dilate(np.maximum.reduce([roof,c1,c2,wall,bal]),np.ones((13,13)))==0)&(win>0)&(yy<hz)
    liso=pushpull(outimg,ceu);b=outer[0]; fundo=((b['d']<.008)&~ceu&(yy<hz)).astype(np.float32)
    fundo=cv2.GaussianBlur(fundo,(0,0),2)[...,None];b['im']=np.clip(b['im']*(1-fundo)+liso*fundo,0,255).astype(np.uint8)
    nuvem=cv2.erode(ceu.astype(np.float32),np.ones((31,31)));nuvem=cv2.GaussianBlur(nuvem,(0,0),22)*np.clip(cv2.GaussianBlur(ceu.astype(np.float32),(0,0),3)*2-1,0,1)
    for l in outer: l['a']=l['a']*(cv2.dilate(win,np.ones((61,61)))>0)
    lumd=np.full((H,W),.27,np.float32)
    save('sala',outer+inner+[peca(im,d,s2,cv2.GaussianBlur(ds2,(0,0),10)),peca(im,d,sofa,dsofa),dict(im=im,d=lumd,a=lum/255.)],x0,x1,'31817163.jpg',im,[np.ones((H,W),np.float32),cv2.GaussianBlur(((do<.006)|((yy>=hz)&(yy<955)&(do<.08))).astype(np.float32),(0,0),1.2)]+[None]*7,nuvem)
elif sys.argv[1]=='quarto':
    im=cv2.resize(cv2.imread('31817153.jpg'),(W,H),interpolation=cv2.INTER_AREA);d=np.load('31817153_d.npy');X=300;x0,x1=150,2400
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    V=[[(307,422),(777,545),(779,1090),(700,1074),(600,1092),(500,1103),(400,1112),(300,1124),(200,1146),(151,1160),(135,1090),(120,1030),(108,960),(100,905),(83,885),(86,845),(112,820),(146,780),(176,735),(201,690),(223,640),(241,590),(263,530),(284,480)],
       [(797,548),(1100,626),(1103,700),(1112,760),(1120,830),(1128,900),(1125,1000),(1116,1076),(990,1043),(803,1083)]]
    cort=poly([[(-320,-5),(-250,20),(0,100),(200,190),(330,232),(352,262),(343,330)]+V[0][:1]+V[0][:10:-1]+[(140,1180),(0,1200),(-320,1215)]],X)
    banho=poly([[(-320,1265),(0,1200),(150,1163),(300,1130),(400,1113),(500,1104),(560,1100),(700,1073),(1438,1276),(1426,1745),(-320,1745)]],X)
    tec=((im[...,2].astype(int)-im[...,0])>12).astype(np.uint8);tec=cv2.morphologyEx(cv2.morphologyEx(tec,cv2.MORPH_CLOSE,np.ones((21,21))),cv2.MORPH_OPEN,np.ones((7,7)))
    cort=np.where((yy<300)|(tec>0),cort,0).astype(np.uint8)
    V[0]=[(60,357),(307,422),(777,545),(779,1180),(60,1290)];V[1][-2:]=[(990,1043),(803,1083)]
    P=poly(V,X)
    solto=cv2.dilate(np.maximum(cort,banho),np.ones((15,15)))>0;ok=(cv2.dilate(P,np.ones((13,13)))==0)&~solto
    dcort=nearest(d,cv2.erode(cort,np.ones((15,15)))>0);dbanho=nearest(d,cv2.erode(banho,np.ones((15,15)))>0)
    miolo=cv2.erode(banho,np.ones((241,241)))
    limpo=inpaint(im,np.where(miolo>0,0,cv2.dilate(np.maximum(cort,banho),np.ones((15,15)))).astype(np.uint8),x0,x1)
    di=crisp(cv2.GaussianBlur(np.where(ok,d,nearest(d,ok)).astype(np.float32),(0,0),1.));inner=auto('q',limpo,di,x0,x1,80)
    for l in inner: l['a']=l['a']*(1-P/255.)
    col=poly([[(977,618),(1046,615),(1050,1060),(985,1055)],[(878,570),(1110,629),(1110,670),(880,619)]],X)
    print('coluna',np.median(d[col>0]),'caixilho',np.median(d[700:1000,1085:1090]))
    do=np.where(col>0,.11,.004).astype(np.float32)
    fr=(((cv2.dilate(P,np.ones((181,181)))>0)&(cv2.erode(P,np.ones((9,9)))==0))|((P>0)&solto)).astype(np.uint8)*255
    fora=inpaint(im,fr,x0,x1);outer=auto('o',fora,do,x0,x1,60)
    ceu=(P>250)&(cv2.dilate(col,np.ones((13,13)))==0)&~solto&(yy<870)
    nuvem=cv2.GaussianBlur(cv2.erode(ceu.astype(np.float32),np.ones((31,31))),(0,0),22)*ceu
    save('quarto',outer+inner+[peca(im,d,cort,dcort),peca(im,d,banho,cv2.GaussianBlur(dbanho,(0,0),16))],x0,x1,'31817153.jpg',im,[np.ones((H,W),np.float32),cv2.GaussianBlur((col==0).astype(np.float32),(0,0),1.2)]+[None]*7,nuvem)
else:
    im=cv2.resize(cv2.imread('31817168.jpg'),(W,H),interpolation=cv2.INTER_AREA);d=np.load('31817168_d.npy');x0,x1=450,2150
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);hz=876.
    s_=(slice(1400,1720,8),slice(700,1900,8));k=float(np.median(d[s_]/(yy[s_]-hz)));print('chao k',k)
    c1=poly([[(604,-5),(772,-5),(776,1228),(783,1236),(783,1262),(745,1298),(690,1312),(640,1314),(605,1300)]])
    c2=poly([[(1776,-5),(1942,-5),(1944,1276),(1951,1290),(1951,1314),(1900,1324),(1850,1322),(1800,1300),(1774,1270)]])
    Cm=cv2.dilate(np.maximum(c1,c2),np.ones((13,13)));sem=inpaint(im,Cm,x0,x1)
    chao=poly([[(-5,1049.5),(W+5,1049.5),(W+5,H+5),(-5,H+5)]])
    # mar continua por baixo da borda da piscina
    longe=sem.copy();faixa=sem[985:1044];n=H-1044
    idx=1043-np.abs((np.arange(n)%116)-58)%58 if False else 1043-np.minimum(np.arange(n)*.35,120).astype(int)
    longe[1044:]=cv2.GaussianBlur(sem[idx],(0,0),2.5)
    pis=np.maximum(k*(yy-hz),.02)
    L=[dict(im=longe,d=np.maximum(k*(yy-hz),.004).astype(np.float32),a=np.ones((H,W),np.float32)),dict(im=sem,d=pis,a=chao/255.)]
    for c in(c1,c2): L.append(dict(im=im,d=np.full((H,W),k*(1290-hz),np.float32),a=c/255.))
    save('piscina',L,x0,x1,'31817168.jpg',im)
    w=poly([[(0,1056),(W,1056),(W,1194),(1557,1189),(1672,1350),(882,1346),(1010,1184),(0,1189)]],soft=5)
    cv2.imwrite('piscina_agua.png',w[:,x0:x1])

