# abertura nova: separa a foto em fundo, mar e portal (madeira velha e nova)
import cv2,numpy as np
L_='../lug/';G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
c=cv2.imread(L_+'p0.png').astype('f4')/255;g=np.load(L_+'pm.npy').astype('f4');H,W=c.shape[:2];y,x=np.mgrid[:H,:W].astype('f4')
lab=cv2.cvtColor(c,cv2.COLOR_BGR2Lab);q=ss(lab[...,1]*.8+lab[...,2]*.6,3,11);q=np.where(y>2380,np.minimum(q,ss(lab[...,1],3,9)),q)
col=(q*g)[2430:2480].mean(0);col=ss(G(col[None],3)[0],.35,.7);g=np.where(y>2080,g*np.maximum(G(q,2.),ss(y,2500,2520)*(lab[...,0]<30)*col[None]),g);g=np.clip(g,0,1)
# fundo sem portal: ceu e morro completados cada um com a propria textura
gk=np.maximum(g,cv2.morphologyEx((g>.5).astype('f4'),cv2.MORPH_CLOSE,np.ones((9,9))));g=np.where(y>2440,gk,g)
P=np.array([(0,435),(30,440),(60,463),(90,448),(150,430),(200,408),(270,402),(320,418),(370,402),(430,388),(520,402),(590,400),(680,400),(720,385),(760,382),(830,395),(900,410),(980,422),(1090,412),(1160,424),(1240,440),(1330,458),(1450,480),(1560,498),(1670,508),(1700,505),(1760,520),(1800,527),(1960,545)],'f4')
X=np.arange(W);R=np.interp(X,P[:,0]+100,P[:,1]+1250);lu=G(c@np.array([.11,.59,.3],'f4'),1.5);dl=lu-np.roll(lu,-6,0)
E=lambda m,k:cv2.dilate(m.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))).astype('f4')
g1=E(g>.02,45);g2=E(g>.02,75);R0=R.copy();vis=np.zeros(W,bool)
for i in range(W):
    a=int(R0[i])-16;b=a+32
    if g[a-10:b+10,i].max()<.02:R[i]=a+int(dl[a:b,i].argmax())+3;vis[i]=1
rg=np.random.default_rng(3);z=lambda q:G(rg.normal(size=W)[None].astype('f4'),q)[0]*np.sqrt(q*3.5);hv=G((~vis).astype('f4')[None],4)[0]
R=np.where(vis,R,R0+1.3*z(2.2)+1.6*z(9)*hv)
g1[(y>1590)&(y<R[None]+4)&(x>820)&(x<890)]=1;g1[(y>1600)&(y<R[None]+1)&(x>505)&(x<560)]=1
ceu=(y<R[None]).astype('f4')
def enche(cl,gm,desl,af):
    er=lambda q,k:cv2.erode(q,np.ones((k,k)));w=(1-gm)*er(cl,af);low=None
    for s in(110,50,22,9):
        ww=G(w,s);v=G(c*w[...,None],s)/np.maximum(ww,1e-4)[...,None];k=ss(ww,.01,.16)[...,None];low=v if low is None else low*(1-k)+v*k
    we=er(w,17);hf=(c-G(c,7))*we[...,None];tx=np.zeros_like(c);ok=np.zeros((H,W),'f4')
    for d,e in desl:
        a=np.roll(hf,(e,d),(0,1));m=G(np.roll(we,(e,d),(0,1)),4)*(1-ok);tx+=a*m[...,None];ok=ok+m
    return low+tx
S1=enche(ceu,g1,[(0,-150),(0,-260),(200,-90),(-200,-60),(0,-420)],41);S2=enche(1-ceu,g2,[(40,-190),(-70,-240),(150,10),(-150,20),(260,30),(-260,10),(60,110),(-60,150)],9)
a=G(ceu,.9)[...,None];novo=S1*a+S2*(1-a);m=np.where(ceu>.5,g1,g2);rd=np.exp(-((y-R[None])/9)**2)*(~vis)[None];m=np.maximum(G(m,3),rd)[...,None];bg=c*(1-m)+novo*m
bl=G(bg,24);k=ss(y,1970,2110)[...,None];bg=bg*(1-k)+bl*k
# mar: tira o casco vermelho e os pes do portal
sea=c.copy();lb=lab.copy();k=(y<2600)*ss(y,2596,2580);k=np.where(y<2580,1,k)*((g>.02)|((x>940)&(x<1270)));k=G(k.astype('f4'),3);lb[...,1]=lb[...,1]*(1-k)+np.minimum(lb[...,1],1)*k;lb[...,2]=lb[...,2]*(1-k)+np.minimum(lb[...,2],2)*k;sea=cv2.cvtColor(lb,cv2.COLOR_Lab2BGR)
cal=ss(lab[...,1]*.8+lab[...,2]*.6,-5,2.5)[...,None]
b=lab.copy();b[...,0]=lab[...,0]*1.10+3.5*cal[...,0];b[...,1]=-.4+lab[...,1]*.02;b[...,2]=2.2+lab[...,2]*.05;va=c*(1-cal)+cv2.cvtColor(b,cv2.COLOR_Lab2BGR)*cal
d=lab.copy();d[...,0]=lab[...,0]*1.07+1;d[...,1]*=1.05;d[...,2]*=1.04;no=c*(1-cal)+cv2.cvtColor(d,cv2.COLOR_Lab2BGR)*cal
# borda do recorte: puxa a cor de dentro para fora, sem halo
mi=(g>.93).astype('f4')
def dentro(p):
    v=G(p*mi[...,None],2.6)/np.maximum(G(mi,2.6),1e-3)[...,None];k=ss(G(mi,2.6),.003,.03)[...,None]*(1-mi[...,None]);return p*(1-k)+v*k
def u(n,p):cv2.imwrite('ab_'+n+'.png',(np.clip(p,0,1)*255+.5).astype('u1'),[16,6])
u('bg',bg[:2600]);u('sea',sea[2500:]);u('va',dentro(va)[1200:2600]);u('no',dentro(no)[1200:2600]);u('g',g[1200:2600]);u('cal',(cal[...,0]*g)[1200:2600])
o=lambda p:cv2.resize(np.clip(p,0,1),(720,1280),interpolation=cv2.INTER_AREA)
cv2.imwrite('v.jpg',np.hstack([o(bg),o(no*g[...,None]+np.array([.3,.9,.3])*(1-g[...,None])),o(np.dstack([g]*3))])*255);cv2.imwrite('w.jpg',np.vstack([bg[1050:2050,100:1900],sea[2500:2800,100:1900],(no*g[...,None]+np.array([.3,.9,.3],'f4')*(1-g[...,None]))[2300:2600,100:1900]])*255)
