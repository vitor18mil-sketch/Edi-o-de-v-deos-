s=open('lugares.py').read();i=s.index("C=[('lago'");exec(s[:i])
yy,xx=np.mgrid[0:H,0:W].astype('f4');rng=np.random.default_rng(4)
c=lambda h:np.array([int(h[k:k+2],16) for k in(5,3,1)],'f4')/255
def rampa(v,cs):
    ps=np.array([p for p,_ in cs],'f4');q=np.stack([c(h) for _,h in cs]);return np.stack([np.interp(v,ps,q[:,k]) for k in range(3)],-1).astype('f4')
mix=lambda a,b,m:a*(1-m[...,None])+b*m[...,None]
B_=lambda q,s:cv2.GaussianBlur(q.astype('f4'),(0,0),s)
def poli(ps,f,K=4):
    m=np.zeros((H*2,W*2),'u1')
    for p in ps:cv2.fillPoly(m,[np.int32(np.array([f(*a) for a in p])*2*16)],255,cv2.LINE_AA,4)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
def portal():
    q=cv2.imread('o4026905.jpg').astype('f4')/255;e=1.317;k=5979/1500;X0=228;Y0=H-1000*e
    M=np.float32([[e/k,0,-X0*e],[0,e/k,Y0]]);q=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),1),M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    l=q@np.array([.11,.59,.3],'f4');f=lambda x,y:((x/2+270-X0)*e,(y/2+330)*e+Y0);hz=int(742*e+Y0)
    T=[[(52,107),(120,132),(250,155),(450,165),(700,165),(1000,150),(1150,135),(1280,112),(1417,62),(1385,105),(1385,185),(1350,207),(1258,222),(1245,278),(1035,295),(780,303),(640,303),(200,300),(188,250),(145,240),(135,218),(98,222),(55,195),(80,150)],
    [(393,295),(482,295),(480,335),(466,340),(466,470),(402,470),(410,340),(393,335)],[(366,388),(408,364),(408,378),(378,393)],[(466,364),(508,388),(496,393),(466,378)],[(945,290),(1035,290),(1032,320),(1018,325),(1020,460),(960,460),(964,325),(947,320)],[(918,378),(965,350),(965,366),(930,385)],[(1018,350),(1066,375),(1052,381),(1018,366)],
    [(645,295),(777,295),(765,392),(748,398),(670,398),(656,390)],[(195,395),(700,398),(1250,374),(1240,443),(700,458),(205,463)],
    [(402,450),(463,450),(460,640),(455,780),(458,930),(468,1048),(360,1042),(372,940),(368,830),(385,700),(398,600)],[(960,445),(1020,445),(1026,560),(1042,680),(1060,830),(1062,920),(1075,1055),(955,1055),(960,960),(948,860),(946,700),(955,560)],
    [(205,590),(285,572),(368,592),(340,600),(340,621),(232,621),(230,600)],[(258,615),(312,615),(314,1052),(250,1052)],[(462,606),(520,590),(594,606),(570,633),(472,633)],[(490,630),(548,630),(553,1025),(489,1025)],
    [(833,580),(912,562),(992,580),(965,592),(965,609),(860,611),(858,592)],[(880,605),(942,605),(947,1058),(872,1055)],[(1037,598),(1103,582),(1177,600),(1155,626),(1060,626)],[(1083,622),(1135,622),(1139,1040),(1082,1040)],
    [(248,680),(520,680),(520,728),(248,728)],[(245,905),(500,905),(500,957),(245,958)],[(940,680),(1100,680),(1100,730),(940,730)],[(946,905),(1138,905),(1138,957),(946,957)]]
    from scipy.interpolate import PchipInterpolator as PC,CubicSpline as CS
    tp=np.array(T[0][:9],'f4');u=np.linspace(52,1417,160);T[0]=[(a,float(b)) for a,b in zip(u,CS(tp[[0,2,4,5,7,8],0],tp[[0,2,4,5,7,8],1])(u))]+T[0][9:]
    t=poli(T,f)
    R=np.array([(0,508),(60,503),(130,518),(240,493),(290,497),(380,487),(470,488),(560,490),(600,500),(700,528),(800,533),(893,522),(950,503),(1010,518),(1055,524),(1110,495),(1160,465),(1240,475),(1400,440),(1500,440)],'f4')
    xs=np.arange(W);ry=np.interp(xs/e+X0,R[:,0],R[:,1])*e+Y0;n=sum(np.convolve(rng.normal(size=W+80),np.hanning(w)/np.hanning(w).sum()**.5,'same')[40:-40]*a for w,a in((5,1.3),(17,1.8),(41,2.2)));ry=(ry+n)[None]
    mt=r(yy,ry-.8,ry+.8)*(yy<hz);agua=r(yy,hz-1,hz+1)
    g=l/(B_(l,70)+.02);sh=(B_(l,70)/(B_(l,70)[hz+10:].mean()));w=np.clip(g*.40*np.clip(sh,.25,1.25)**.45,0,1.2)*r(yy,hz-30,hz+60)*.9+.03
    def cena(terc):
        z=yy/hz;ceu=rampa(z,[(0,'#cf8c5e'),(.45,'#dda476'),(.85,'#edc79a'),(1,'#f0cda2')]) if not terc else rampa(z,[(0,'#c67a52'),(.45,'#d98a62'),(.85,'#ec9a72'),(1,'#f0a47c')])
        o=ceu.copy();cx,cy,RR=540,1140,392;d=np.hypot(xx-cx,yy-cy)
        if terc:
            o=mix(o,np.broadcast_to(c('#ff6a55'),o.shape),.35*np.exp(-np.clip(d-RR,0,None)/170)*(d>RR-2));sol=rampa((yy-cy)/RR/2+.5,[(0,'#f0203a'),(.6,'#f7303f'),(1,'#ff5148')]);o=mix(o,sol,r(-d,-RR-.8,-RR+.8))
        m1,m2=('#5b4a6e','#a7806f') if not terc else ('#54264f','#b83a55');v=np.clip((yy-ry)/(hz-ry),0,1)
        o=mix(o,rampa(v*.9+.0*xx,[(0,m1),(1,m2)]),mt)
        a=rampa(w,[(0,'#1c1b4d'),(.18,'#3d3560'),(.42,'#8f6b69'),(.75,'#e0b088'),(1.2,'#fbe2bd')])
        if terc:
            larg=330+.25*(yy-hz).clip(0);p=np.exp(-((xx-cx)/larg)**4);b=rampa(w*1.12,[(0,'#2a1650'),(.2,'#7d1d55'),(.45,'#e02a4c'),(.8,'#ff5a62'),(1.2,'#ffb7a0')]);a=mix(a,b,p*.95)
        o=mix(o,a,agua)
        # reflexo dos pilares, quebrado pelas ondas
        dx=(B_(rng.normal(size=(H,W)),2.2)*26).astype('f4') if 0 else (g-1)*16;ref=cv2.remap(t,(xx+dx).astype('f4'),(2*(f(0,1045)[1])-yy-2).astype('f4'),cv2.INTER_LINEAR);o=mix(o,np.broadcast_to(c('#191a50'),o.shape),ref*r(yy,f(0,1040)[1]-6,f(0,1040)[1]+6)*np.exp(-(yy-f(0,1045)[1]).clip(0)/230)*.78*np.clip(1.35-w*.8,0,1))
        tx=np.clip(l*2.2,0,1)*r(1500-xx-yy*.0,0,1);cor=rampa(np.clip(B_(l,1)*1.5,0,.35),[(0,'#121449'),(.35,'#23276b')]);o=mix(o,cor,t);return (o+rng.normal(size=(H,W,1)).astype('f4')*.006).clip(0,1)
    return cena(0),cena(1)
def templo():
    q=cv2.imread('o38931866.jpg').astype('f4')/255;e=1.2;k=3840/1500;X0=301;Y0=708.;NH=int(937.5*e)
    M=np.float32([[e/k,0,-X0*e],[0,e/k,0]]);q=cv2.warpAffine(cv2.GaussianBlur(q,(0,0),.8),M,(W,NH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    y0=int(Y0);A=np.zeros((H,W,3),'f4');A[y0:y0+NH]=q;A[:y0]=q[:y0][::-1];A[y0+NH:]=q[-(H-y0-NH):][::-1]
    P=lambda x,y:((x-X0)*e,y*e+Y0)
    # lanternas: apaga as letras (nomes de empresas) e refaz o papel com as nervuras
    lan=np.zeros((H,W),'f4');s1=540/1480.
    for cx,hw in((237,49),(347,46),(450,46),(565,47),(683,47),(797,48),(917,47),(1031,47),(1149,47),(1255,47)):
        X,Y=P(480+cx*s1,410+163*s1);u=(xx-X)/(hw*s1*e);v=(yy-Y)/(101*s1*e);D=(np.abs(u)**2.6+np.abs(v)**3.4);m=r(-D,-1.08,-.92);ner=.93+.07*np.sin((yy-Y)*2*np.pi/4.6)
        pap=np.stack([.52*np.ones_like(u),.80*np.ones_like(u),.985*np.ones_like(u)],-1)*(1-.30*np.abs(u).clip(0,1)**2.2-.10*np.abs(v).clip(0,1)**3)[...,None]*ner[...,None];A=mix(A,pap,m);lan=np.maximum(lan,m)
    for cx,sx in((114,1),(1370,-1)):    # laterais: tira o leque e o emblema
        X,Y=P(480+cx*s1,410+183*s1);m=r(-(np.abs((xx-X)/(33*s1*e))**3+np.abs((yy-Y)/(62*s1*e))**3),-1.2,-.7);z=cv2.morphologyEx(A,cv2.MORPH_CLOSE,np.ones((15,15)));A=mix(A,B_(z,3),m)
    # placas de papel na frente: somem na sombra
    for x0,yt,x1,yb in((902,668,988,806),(928,626,966,674),(727,732,773,794),(1345,744,1405,784)):
        (a,b),(d,f)=P(x0,yt),P(x1,yb);m=B_(((xx>a-3)&(xx<d+3)&(yy>b-3)&(yy<f+3)),2.);w=int(d-a)+16;src=np.roll(A,w if x0<800 else w,1);src[...]=src;A=mix(A,src,m)
    m=B_(((xx>455)&(xx<665)&(yy>1785)&(yy<1880)),9);A=mix(A,np.roll(A,215,1),m)
    l=A@np.array([.11,.59,.3],'f4');quente=np.clip(((A[...,2]-A[...,0])-.10)/.30,0,1)*r(yy,Y0+400*e,Y0+440*e)*(yy<Y0+640*e)*(xx>P(488,0)[0])*(xx<P(1012,0)[0]);quente=np.maximum(quente,lan)
    casa=poli([[(746,165),(930,305),(1190,365),(1050,545),(965,560),(965,800),(538,800),(540,560),(450,545),(312,365),(560,305)]],P);casa=B_(casa,1.5)
    nev=np.clip((l-.30)/.25,0,1);frio=np.clip(l*(1-.0*quente),0,1)
    longe=np.clip(1-(yy-420)/560,0,1)**1.1                                 # bruma: a mata some no alto
    fundo=rampa(np.clip(l*1.25,0,1),[(0,'#02191d'),(.22,'#06434a'),(.5,'#0d8480'),(.8,'#6fd4c8'),(1,'#d8fbf2')])
    bru=rampa(yy/H,[(0,'#021418'),(.18,'#04292e'),(.36,'#0a5a5c'),(.5,'#0f8783')]);hl=np.exp(-((xx-540)/520)**2-((yy-1090)/330)**2)
    o=mix(fundo,bru,np.clip(longe*1.12,0,1));o=o+hl[...,None]*c('#0c8f8a')*.34*(1-nev)[...,None]
    azul=rampa(np.clip(l*1.15,0,1),[(0,'#060b2a'),(.25,'#132058'),(.5,'#24468a'),(.75,'#7fcfcf'),(1,'#d8fbf2')]);o=mix(o,azul,casa)
    chao=r(yy,Y0+800*e,Y0+850*e);o=o*(1-.28*chao*r(yy,1650,1920))[...,None]
    ap=rampa(np.clip(np.minimum(l,.72)*.62,0,1),[(0,'#081038'),(.4,'#1a3a72'),(.7,'#2f6f94')]);d=mix(o,ap,quente)
    lu=np.clip(l*1.05,0,1);ac=rampa(lu,[(0,'#2a0a14'),(.3,'#a52a0c'),(.55,'#ee5210'),(.8,'#ff7a22'),(1,'#ffb668')]);t=mix(o,ac,quente)
    br=B_(quente*lu,14)*.22+B_(quente*lu,60)*.75+B_(quente*lu,170)*1.3;br=br*(1-.75*quente)
    t=t+(br*(.25+1.1*l))[...,None]*np.array([.02,.30,1.],'f4')
    p=np.exp(-((xx-540)/(350+.5*(yy-1660).clip(0)))**2)*r(yy,Y0+795*e,Y0+835*e)*np.exp(-(yy-1680).clip(0)/95)
    t=mix(t,rampa(np.clip(.5+(l-B_(l,45))*2.6+(B_(l,45)-.5)*.5,0,1),[(0,'#2a1230'),(.3,'#9a3316'),(.55,'#ee5f1a'),(1,'#ffb884')]),p**1.15*.88)
    # neve caindo tambem na parte de cima
    n=np.zeros((H,W),'f4')
    for _ in range(520):
        x,y=rng.uniform(0,W),rng.uniform(0,900);L=rng.uniform(4,13);cv2.line(n,(int(x*8),int(y*8)),(int((x-L*.42)*8),int((y+L)*8)),float(rng.uniform(.10,.42)),int(rng.choice([1,1,2])),cv2.LINE_AA,3)
    n=B_(n,.6)*(1-r(yy,650,900));d=d+n[...,None]*c('#bfeee6');t=t+n[...,None]*c('#bfeee6');g=rng.normal(size=(H,W,1)).astype('f4')*.006;return (d+g).clip(0,1),(t+g).clip(0,1)
if __name__=='__main__':
    C=[('portal',portal(),[('#ecc79b','Areia'),('#1d2163','Índigo'),('#f0263c','Carmim')],'#e2163a','#1d2163',300),('templo',templo(),[('#0f8783','Petróleo'),('#152a72','Marinho'),('#ff6a1a','Laranja')],'#ff8a3a','#e9fbf6',300)]
    A,B=[],[]
    for n,(d,t),cs,cor,tx,yb in C:A.append(letra(d,cs,0,cor,tx,yb));B.append(letra(t,cs,1,cor,tx,yb))
    v=np.full((H,36,3),12,'u1');h=np.full((36,W*2+36,3),12,'u1');J=np.vstack([np.hstack([A[0],v,A[1]]),h,np.hstack([B[0],v,B[1]])]);cv2.imwrite('paletas.jpg',J,[1,93]);cv2.imwrite('j.jpg',cv2.resize(J,None,fx=.58,fy=.58,interpolation=cv2.INTER_AREA))

    cv2.imwrite('z.jpg',B[1][1100:])
