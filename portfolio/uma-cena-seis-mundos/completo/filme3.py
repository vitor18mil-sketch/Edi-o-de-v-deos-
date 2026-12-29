import cv2,numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator as PC
from functools import lru_cache
import teste as T
from teste import quadro,out,sat,rad,sm,rew,C,xx,yy,G,W,H,fr
CAM=np.load('cam2.npy');GEO=np.load('geo.npy');_mz=np.load('malha.npz');KS,MZ=_mz['KS'],_mz['M']
N=810;INI=[72*i for i in range(7)];Dw={}
D1=PC([0,8,36,58],[221,233,270,288]);D2=PC([72,80,90,108,130],[222,233,254,270,284]);D3=PC([144,150,162,169],[222,240,270,275]);D4=PC([169,180,202],[262,270,282]);D5=PC([0,12,36,60],[222,243,270,285])
Dw={0:lambda k:D1(max(k,0)),1:lambda k:D2(72+k),2:lambda k:D3(144+k) if k<25 else D4(144+k),3:PC([0,10,24,36,58],[222,238,257,270,281]),4:lambda k:D5(2*np.floor(k/2)),5:PC([0,9,36,58],[222,237,270,289]),6:PC([0,7,22,36,58],[222,240,256,270,287])}
def src(n):
    w=min(int(n//72),6) if n>=0 else 0;k=n-72*w
    return float(Dw[w](k)) if k<58 else float(rew(k,58,72,float(Dw[w](57.99)),222))
def cam(n):
    if n>=216:return camn(n)
    return cam0(n)
def cam0(n):
    z,X,Y=1.08,620,952;dy=0
    if n<72:z+=.03*sm(0,60,n)*(1-sm(58,72,n))
    if 72<=n<144:z+=.13*sm(74,134,n)*(1-sm(130,144,n))
    if 144<=n<169:
        z+=.03*sm(144,162,n);k=n-162;dy=12*np.exp(-k/2.4)*np.cos(k*1.9) if k>=0 else 0
    if 169<=n<216:
        b=1-sm(202,216,n);z+=(.24+.02*sm(169,202,n))*b;X-=20*b;Y+=44*b;k=n-180;dy=10*np.exp(-k/2.6)*np.cos(k*1.8) if k>=0 else 0
    if n>=216:
        k=n-252;dy=8*round(1.6*np.exp(-k/3)*np.cos(k*1.6)) if k>=0 else 0
    s=.75*z;return np.float64([[s,0,X-648*z],[0,s,Y-1020*z+dy]])
def camn(n):
    w=int(n//72);k=n-72*w;z,X,Y,dy=1.08,620,952,0;b=1-sm(58,72,k)
    if w==3:z+=.12*sm(0,62,k)*b
    if w==4:
        q=k-36;dy=8*round(1.6*np.exp(-q/3)*np.cos(q*1.6)) if 0<=q<20 else 0
    if w==5:z+=.05*sm(0,60,k)*b;X+=10*np.sin(k*.05)*b
    if w==6:
        e=lambda t:1-(1-np.clip(t,0,1))**3
        z+=(.13*e((k-36)/6)+.09*e((k-54)/5)*0+.02*sm(36,58,k))*b;Y+=26*e((k-36)/6)*b
    s=.75*z;return np.float64([[s,0,X-648*z],[0,s,Y-1020*z+dy]])
@lru_cache(8)
def mf(i):return cv2.imread(f'mf/{i}.png')
def masc(s,A):
    i=int(np.clip(np.floor(s),218,299));f=np.clip(s-i,0,1);B=A.copy();B[:,:2]*=4/3
    m=mf(i).astype('f4')*(1-f)+mf(i+1).astype('f4')*f if .1<f<.9 else mf(i+int(f>.5)).astype('f4')
    m=cv2.warpAffine(m,B,(W,H),flags=1,borderMode=1)/255;return m[...,0],m[...,1],m[...,2]
def camx(s):
    t=float(np.clip(s,213,300))-213;i=min(int(t),len(CAM)-2);return CAM[i]*(1-t+i)+CAM[i+1]*(t-i)
def local(tex,s,A,fl=cv2.INTER_AREA):
    """textura desenhada no espaco da xicara (720x1280, quadro 300) levada para a tela"""
    Q=np.vstack([camx(s),[0,0,1]]);M=A@np.diag([2,2,1.])@Q;return cv2.warpAffine(tex,M[:2],(W,H),flags=cv2.INTER_CUBIC)
def pt(p,s,A):
    Q=np.vstack([camx(s),[0,0,1]]);return (A@np.diag([2,2,1.])@Q@np.array([*p,1.]))[:2]
def lum(L):return (L@G)[...,None]
LB=np.zeros((H,W),'f4');LB[:]=1;_b=np.interp(xx[0],[0,300,630,1080],[985,885,1000,1130]);LB*=np.clip((_b[None]+8-yy)/14,0,1)*(1-np.clip((xx-955)/25,0,1)*np.clip((yy-890)/25,0,1))*(1-np.clip((xx-925)/40,0,1)*np.clip((yy-420)/60,0,1))
MESA=np.clip((yy-_b[None]-2)/12,0,1).astype('f4')
def tinge(L,m,cor,g,A=None,mole=0):
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),1.2)
    """troca a cor do tecido guardando dobra, luz e textura; branco e preto ficam"""
    l=lum(L);m=m*cv2.warpAffine(LB,(A@np.diag([4/3,4/3,1.]))[:2],(W,H),borderMode=1);ch=(L.max(2)-L.min(2))/(L.max(2)+.02);w=m*sm(.10,.34,ch)
    if mole:w=cv2.GaussianBlur(w,(0,0),mole*2)*np.clip(m*1.2,0,1)
    w=w[...,None];c=C(*cor);c=c/(c@G);return L*(1-w)+l*c*g*w
FT=dict(fin='../bm/fo/inter-tight-400-normal.ttf',mon='../mascote/fontes/Montserrat.ttf',ant='fo/Anton-Regular.ttf',abr='fo/AbrilFatface-Regular.ttf',par='fo/Parisienne-Regular.ttf',gre='fo/GreatVibes-Regular.ttf',mar='fo/Marcellus-Regular.ttf',shr='fo/Shrikhand-Regular.ttf',ita='../bm/fo/instrument-serif-400-italic.ttf',med='../bm/fo/inter-tight-500-normal.ttf',dms='fo/DMSerifDisplay-Italic.ttf',glo='fo/Gloock-Regular.ttf',bar='fo/BarlowCondensed-SemiBoldItalic.ttf',px='fo/PressStart2P-Regular.ttf')
@lru_cache(90)
def fonte(f,t):
    F=ImageFont.truetype(FT[f],t)
    if f=='mon':F.set_variation_by_axes([800])
    return F
@lru_cache(60)
def let(t,f,tam,x,y,an='mm',inc=0.):
    p=Image.new('L',(W,H));ImageDraw.Draw(p).text((x,y),t,font=fonte(f,tam),fill=255,anchor=an);m=np.array(p)
    if inc:m=cv2.warpAffine(m,np.float32([[1,-inc,inc*y],[0,1,0]]),(W,H),flags=2)
    return m.astype('f4')/255
def esc(m,z,x,y,dx=0,dy=0):return cv2.warpAffine(m,np.float32([[z,0,x*(1-z)+dx],[0,z,y*(1-z)+dy]]),(W,H),flags=1)
def mix(im,m,cor):return im*(1-m[...,None])+np.array(cor,'f4')*m[...,None]
def poly(p,a=1.):
    m=np.zeros((H,W),'u1');cv2.fillPoly(m,[(np.array(p)*16).astype(int)],255,cv2.LINE_AA,4);return m.astype('f4')/255*a
eo=lambda t:1-(1-np.clip(t,0,1))**3
CARM,LAR,AZ,ROX,AMA=(48,28,205),(22,112,255),(150,60,20),(255,54,122),(10,214,255)
# ---------- suspense: petroleo e carmim, lampada balancando
def suspense(L,lo,mo,xi,s,A,n):
    k=n-72;ang=np.exp(-max(k,0)/95)*np.sin(k*.115+.5);lx=560+330*ang
    pis=1+.55*np.exp(-max(k,0)/3) if k>=0 else 1
    cy=pt((432,760),s,A)[1]
    luz=rad(lx-120,cy-120,470,560,.85);cone=np.clip(1-abs(xx-lx-(yy-0)*.10*ang)/(150+yy*.42),0,1)**1.4*np.exp(-yy/1500)
    x=tinge(L,1-lo-mo,(.40,.27,.10),.50,A)
    fundo=x*(.05+.62*luz[...,None]);lou=sat(x,.6)*C(1.12,1.02,.86)*(.035+.92*luz[...,None])
    borda=lo[...,None]*rad(1010,cy,150,420,1.2)[...,None]*lum(L)*C(.04,.02,.80)*1.1      # contraluz carmim
    r=fundo*(1-lo)[...,None]+lou*lo[...,None]+borda
    # cafe escurece e fica carmim depois do toque
    caf=np.clip(local(CAFE,s,A),0,1);px,py=pt((432,690),s,A);di=np.hypot((xx-px)/1.0,(yy-py)*2.7)/360;dg=1.25*sm(107,124,n)*(1-sm(131,141,n))
    l1=lum(L)[...,0];tx=np.clip(l1/np.maximum(cv2.GaussianBlur(l1,(0,0),22),1e-3),.4,2.2)**2.6;caf=caf*np.clip((dg-di+.10*(tx-1))/.16,0,1)*(dg>0)
    vin=(tx*(.35+.85*luz))[...,None]*C(.026,.011,.205)+(np.clip(tx-1.12,0,1)*luz)[...,None]*C(.20,.22,.38);r=r*(1-caf[...,None])+vin*caf[...,None]
    r=r+cone[...,None]*C(.020,.017,.012)*1.2
    t=n-72
    if n>=66:
        f=cv2.imread(f'el/f{int(np.clip((n-60)*25/30,0,69))}.jpg',0).astype('f4')/255;f=f*np.clip(np.minimum(np.arange(810),809-np.arange(810))/230,0,1)[None]**1.3;px,py=pt((440,640),s,A);M=np.float32([[.62,0,px-.62*330],[0,.62,py-.62*1400]]);f=cv2.warpAffine(f,M,(W,H))
        fd=np.clip((py-20-yy)/140,0,1)*np.clip((yy-(py-820))/500,0,1)*rad(px,py-300,300,900,2);f=np.maximum(f-.13,0)**1.3*.62+cv2.resize(cv2.GaussianBlur(cv2.resize(f,(270,480),interpolation=3),(0,0),7),(W,H))**1.2*.55;r=r+(f*fd*(.25+luz)*.42)[...,None]*C(.95,.92,1.0)
    return r*pis,luz
def _cafe():
    cima=[(243,694),(258,674),(271,664),(315,651),(371,646),(440,644),(502,647),(552,660),(584,682),(596,702)];frente=[(596,703),(565,714),(521,725),(471,731),(421,733),(371,732),(321,728),(277,719),(240,700)]
    m=np.zeros((1280,720),'f4');cv2.fillPoly(m,[np.array(cima+[(610,800),(230,800)])],1.);m=cv2.GaussianBlur(m,(0,0),3)
    f=np.zeros((1280,720),'f4');cv2.fillPoly(f,[np.array(frente+[(200,640),(200,560),(660,560),(660,660)])],1.);return m*cv2.GaussianBlur(f,(0,0),1.3)
CAFE=_cafe()
# ---------- esporte: azul e laranja, camisa 10
EA=4;EW,EH=int(np.pi*200*EA),306*EA
def _arte():
    p=Image.new('L',(EW,EH));d=ImageDraw.Draw(p);x=int((np.pi/2+.10)*200*EA);d.text((x,140*EA),'10',font=ImageFont.truetype(FT['ant'],112*EA),fill=255,anchor='mm');n=np.array(p).astype('f4')/255
    o=np.zeros((EH,EW),'f4');o[int(22*EA):int(42*EA)]=1;az=np.zeros_like(o);az[int(49*EA):int(55*EA)]=1;return np.maximum(n,az),o
ART=_arte()
def _fora(z):
    m=(z[...,0]<-5).astype('u1');_,l=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);y,x=np.where(m==0);q=np.zeros((l.max()+1,2),'f4');q[l[y,x]]=z[y,x];return q[l],1-m.astype('f4')
MZ=[_fora(z) for z in MZ]
def pintura(s,A,xi=None):
    t=float(np.clip(s,218,300))-218;i=min(int(t),len(GEO)-2);cx,to,fr=GEO[i]*(1-t+i)+GEO[i+1]*(t-i);cy=(to+fr)/2;k=(fr-to)/428
    j=int(np.clip(np.searchsorted(KS,k)-1,0,5));u=float(np.clip((k-KS[j])/(KS[j+1]-KS[j]),0,1));z=MZ[j][0]*(1-u)+MZ[j+1][0]*u;v=MZ[j][1]*(1-u)+MZ[j+1][1]*u
    B=(A@np.diag([2,2,1.])@np.float64([[1,0,cx-220],[0,1,cy],[0,0,1]]))[:2];Z=cv2.warpAffine(z,B,(W,H),flags=1,borderMode=1);V=cv2.warpAffine(cv2.erode(v,np.ones((3,3))),B,(W,H),flags=1);V0=V
    if xi is not None:V=np.maximum(V,cv2.dilate(V,np.ones((1,37),'u1'),anchor=(36,0))*cv2.GaussianBlur(np.clip(cv2.dilate(xi,np.ones((1,8),'u1'),anchor=(0,0))*1.6-.6,0,1),(0,0),.8)*(Z[...,1]<70))
    mx,my=(Z[...,0]+np.pi/2)*200*EA,Z[...,1]*EA
    g=lambda m:cv2.GaussianBlur(cv2.remap(cv2.GaussianBlur(m,(0,0),1.1),mx,my,1),(0,0),.8)*np.clip(V*1.4-.2,0,1)
    return g(ART[0]),g(ART[1]),Z[...,0],V0
def esporte(L,lo,mo,xi,s,A,n):
    x=tinge(L,1-lo-mo,(.80,.17,.03),.40,A);x=np.maximum(sat(x,1.16),1e-6)**1.12*1.42
    sh=np.clip(lum(L)/.74,0,1.2);az,la,th,_=pintura(s,A,xi);cp=np.clip(lo*1.6-.6,0,1);bri=.055*np.exp(-((th+.62)/.20)**2)+.02*np.exp(-((th-.95)/.12)**2)
    for t,c in((az,(.165,.020,.003)),(la,(.006,.105,.82))):m=(t*cp)[...,None]*.97;x=x*(1-m)+(sh**1.15*C(*c)+(bri[...,None]+.003)*sh)*m
    cy=pt((432,760),s,A)[1];foco=.40+.75*rad(600,cy,560,640,1.1);x=x*np.maximum(foco,lo*.92+mo*.8)[...,None]
    ac=.8+.5*np.exp(-max(n-144,0)/5)+.25*np.exp(-max(n-162,0)/4)*(n>=162)+.25*np.exp(-max(n-180,0)/4)*(n>=180)
    for px,py in((90,60),(990,40)):x=x+(rad(px,py,230,230,.55)[...,None]*C(1.,.93,.86)*.42+rad(px,py,900,26,.6)[...,None]*C(1.,.6,.3)*.10)*ac*(1-lo*.9)[...,None]
    return x
ALCA=np.zeros((1280,720),'f4');cv2.fillPoly(ALCA,[np.array([(110,620),(236,630),(300,900),(262,880),(120,775)])],1.)
# ---------- jogo: roxo, turquesa e laranja em pixels
n8=8
BAY=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],'f4')/16-.47,(61,34))[:240,:135]
PAL=cv2.cvtColor((np.array([[(24,14,34),(52,26,66),(92,40,104),(150,58,122),(205,84,140),(255,120,170),(255,176,205),  # roxos (bgr)
 (60,34,20),(104,62,24),(150,104,30),(196,160,52),(222,208,110),                                                           # turquesas
 (26,52,150),(34,96,226),(60,150,255),(120,200,255),(176,232,255),                                                         # laranjas
 (96,84,120),(150,140,170),(205,200,214),(236,236,240),(255,255,255),(70,96,176),(112,146,220),(160,192,240)]],'f4')/255),cv2.COLOR_BGR2LAB)[0]
def jogo(L,lo,mo,xi,s,A,n):
    x=tinge(L,1-lo-mo,(.62,.06,.26),.80,A);l=lum(L);mes=(yy>pt((432,560),300,cam(0))[1]-20)[...,None]*(1-lo-mo)[...,None]*np.clip(1-l/.05,0,1)
    x=x*(1-mes)+(C(.085,.052,.014)*(.8+.9*rad(600,1500,700,420)[...,None])+l*C(3,2,.6))*mes
    pir=(np.clip(lo-xi*1.4-local(ALCA,s,A)*2,0,1)*(yy>pt((432,770),300,A)[1]-90))[...,None];x=x*(1-pir)+np.clip(l*1.15,0,1)*C(.10,.36,1.0)*pir
    return x*1.25
def pixels(im):
    q=cv2.resize(np.clip(im,0,255).astype('u1'),(135,240),interpolation=3).astype('f4')/255;lab=cv2.cvtColor(q,cv2.COLOR_BGR2LAB);lab[...,0]+=BAY*9
    d=((lab[:,:,None]-PAL[None,None])**2*np.array([1,1.15,1.15],'f4')).sum(3);q=cv2.cvtColor(PAL[d.argmin(2)][None].reshape(240,135,3),cv2.COLOR_LAB2BGR);return (q*255)
def moeda(q,x,y,f):
    w=[5,4,1,4][f%4];x,y=int(x),int(y)
    if not(6<x<128 and 8<y<230):return
    cv2.ellipse(q,(x,y),(w+1,7),0,0,360,(20,52,120),-1);cv2.ellipse(q,(x,y),(w,6),0,0,360,(40,190,255),-1)
    if w>2:cv2.ellipse(q,(x,y),(w-2,4),0,0,360,(110,232,255),-1);q[y-2:y+3,x]=(30,140,230)
def coracao(q,x,y,c):
    for j,l in enumerate(['0110110','1111111','1111111','0111110','0011100','0001000']):
        for i,v in enumerate(l):
            if v=='1':q[y+j,x+i]=c
    q[y+1,x+1]=(255,255,255)
# ---------- romance: rosa seco, sol baixo e petalas
ROS=(128,112,226);MUS=(120,190,120);MEN=(188,226,160)
def brilho(x,t,s,g):
    b=np.maximum(x-t,0);b=cv2.GaussianBlur(cv2.resize(b,(270,480),interpolation=3),(0,0),s/4);return x+cv2.resize(b,(W,H))*g
def romance(L,lo,mo,xi,s,A,n):
    k=n-216;cy=pt((432,760),s,A)[1];x=tinge(L,1-lo-mo,(.34,.22,.60),.62,A);sol=rad(1010-90*sm(0,60,k),150,880,1000,.8)[...,None]
    x=x*(C(.66,.88,1.16)*(1-lo[...,None])+C(.80,.93,1.06)*lo[...,None])*(.42+.85*sol);x=x+(lo[...,None]*lum(L)*rad(930,cy-60,330,420,1.2)[...,None])*C(.12,.40,.85)*.8
    return brilho(x,.42,60,.55)+C(.045,.14,.30)*sol*.42*(1-lo*.8)[...,None]
@lru_cache(20)
def peca(f):return cv2.imread(f'pc/{f}.png',-1).astype('f4')
def solta(im,lay,f,x,y,tam,ang,tomb,mask=None,ganho=1.):
    '''uma peca real (foto recortada) girando no ar'''
    q=peca(f);h,w=q.shape[:2];c=np.cos(tomb);sx=(abs(c)*.86+.14)*(1 if c>=0 else -1);K=tam/max(h,w);R=np.float32([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])@np.float32([[sx*K,0],[0,K]]);T=np.c_[R,np.float32([x,y])-R@np.float32([w/2,h/2])]
    r=int(tam*.75)+3;x0,y0,x1,y1=max(0,int(x-r)),max(0,int(y-r)),min(W,int(x+r)),min(H,int(y+r))
    if x1<=x0 or y1<=y0:return im
    T[:,2]-=(x0,y0);u=(np.arange(w)/w-.5)[None,:,None];q2=q.copy();q2[...,:3]*=(1+u*np.sin(tomb)*.9)*(.80+.30*abs(c))*ganho;z=cv2.warpAffine(cv2.GaussianBlur(q2,(0,0),max(.01,.35/K)) if K<.7 else q2,T,(x1-x0,y1-y0),flags=1)
    a=z[...,3:]/255
    if mask is not None:a=a*mask[y0:y1,x0:x1,None]
    p=im[y0:y1,x0:x1];im[y0:y1,x0:x1]=p*(1-a)+np.clip(z[...,:3],0,255)*a;return im
_r=np.random.default_rng(7);PET=[dict(f=f'p{[0,2,3,6,7,10,11,1][i%8]}',x=_r.uniform(-40,1100),y=_r.uniform(-1500,1250),v=_r.uniform(11,17),t=_r.uniform(62,120),a=_r.uniform(0,6.3),w=_r.uniform(-.05,.05),b=_r.uniform(0,6.3),u=_r.uniform(.07,.13)*(-1)**i,o=_r.uniform(26,60),p=_r.uniform(0,6.3)) for i in range(30)]
def petalas(im,k,frente,bg):
    kk=k if k<58 else 58-58*sm(58,72,k)*1.;q=1-sm(66,72,k)
    for i,p in enumerate(PET):
        fr=i%3==0
        if fr!=frente:continue
        x=p['x']+p['o']*np.sin(kk*.075+p['p'])+(kk*1.2);y=p['y']+p['v']*kk*(1.25 if fr else 1);t=p['t']*(1.25 if fr else .85)
        if fr:   # na frente so pelos lados e abaixo da borda da xicara
            if 230<x<860:x=x*.25 if x<540 else 1080-(1080-x)*.45
        im=solta(im,None,p['f'],x,y,t*(1 if q>.99 else q+1e-3)*float(sm(-3,6,k))+.5,p['a']+p['w']*kk,p['b']+p['u']*kk,None if fr else bg,1.02)
    return im
# ---------- documentario: musgo, sombra de folhas, ficha da especie
def documentario(L,lo,mo,xi,s,A,n):
    k=n-360;g=cv2.imread(f'el/l{int(np.clip(k+4,0,99))}.jpg',0);g=cv2.GaussianBlur(cv2.resize(g,(W,H),interpolation=3),(0,0),3).astype('f4')/255
    g=cv2.warpAffine(g,np.float32([[1.25,0,-190],[0,1.15,-20]]),(W,H),borderMode=1);x=tinge(L,1-lo-mo,(.10,.30,.17),.60,A);x=sat(x,.95)*C(.90,1.0,1.02)
    so=(.30+.95*g)[...,None];x=x*(so*(1-lo[...,None]*.35)+lo[...,None]*.33);return brilho(x,.6,40,.2)
def cantos(im,x0,y0,x1,y1,c,cor,a):
    m=np.zeros((H,W),'u1');P=lambda x,y:(int(x*16),int(y*16))
    for x,y,dx,dy in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):cv2.line(m,P(x,y),P(x+dx*c,y),255,4,cv2.LINE_AA,4);cv2.line(m,P(x,y),P(x,y+dy*c),255,4,cv2.LINE_AA,4)
    return mix(im,m.astype('f4')/255*a,cor)
# ---------- comercial: tomate, creme e graos no ar
def comercial(L,lo,mo,xi,s,A,n):
    k=n-432;x=tinge(L,1-lo-mo,(.052,.068,.56),.72,A,2.2);cy=pt((432,760),s,A)[1];l=lum(L);ac=.86+.22*sm(34,38,k)
    x=sat(x,1.08)*(.55+.62*rad(560,430,760,820,1.)[...,None]);mes=(1-lo-mo)[...,None]*cv2.warpAffine(MESA,(A@np.diag([4/3,4/3,1.]))[:2],(W,H),borderMode=1)[...,None]*(1-sm(.02,.10,l))
    x=x*(1-mes)+(C(.030,.030,.165)*(.35+1.15*rad(600,cy+330,700,330)[...,None])+l*C(1.2,1.2,2.2))*mes
    cf=np.clip(local(CAFE,s,A),0,1)[...,None]*float(sm(235,248,s));x=x*(1-cf)+x*C(.40,.76,1.12)*1.05*cf;x=x*(1+.16*lo[...,None]*(1-cf));return brilho(x*ac,.72,34,.3)
GRA=[(-410,-210,150,0),(-300,-470,96,1),(-60,-520,84,0),(170,-470,92,1),(400,-300,165,0),(395,-60,112,1),(-420,-20,120,0),(240,-640,78,0),(-180,-650,90,1),(440,-520,92,0)]
def graos(im,k,s,A,bg,frente):
    cx,cy=pt((432,650),285,camn(432+min(k,57)));d=k-36
    kk=k if k<58 else 58-58*sm(58,72,k)
    for i,(dx,dy,t,g) in enumerate(GRA):
        fr=t>=118
        if fr!=frente or kk<36:continue
        q=kk-36;e=1-np.exp(-q/4.2);x=cx+dx*e*1.06;y=cy+(dy+250)*e-250*e+.10*q*q*.5-60*np.exp(-q/3)*0;im=solta(im,None,f'g{g}',x,y,t*min(1,.25+q*.25),i*1.3+q*.035*(-1)**i,i*.9+q*.06,None if fr else bg,1.12)
    return im
def selo(im,k):
    q=k-41
    if q<0 or k>=66:return im
    t=min(q/7,1);z=(1+1.9*(t-1)**3+.9*(t-1)**2) if t<1 else 1;z*=1-sm(58,65,k);z=max(z,.01);a=np.linspace(0,2*np.pi,240,endpoint=False)+q*.012;r=(118+7*np.cos(a*14-q*.012*14))*z;c=np.array([888,1240.]);p=np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)]
    so=cv2.GaussianBlur(poly(p+[0,10]),(0,0),14);im=im*(1-.4*so)[...,None];im=mix(im,poly(p),MEN);m=let('Novo!','shr',74,888,1236);M=cv2.getRotationMatrix2D((888,1240),10-q*.1,z);return mix(im,cv2.warpAffine(m,M,(W,H)),(44,40,150))
# ---------- linha de edicao (identidade)
NOMES=['cena crua','suspense','esporte','romance','jogo','documentário','comercial'];CORES=[(150,150,150),CARM,LAR,ROS,ROX,MUS,MEN];FIM=[i+58 for i in INI]
CW,CH,GP,X0,Y0=128,86,8,68,1556
@lru_cache(9)
def thumb(i,p=''):return cv2.imread(f'el/t{i}{p}.png') if os.path.exists(f'el/t{i}{p}.png') else np.full((CH,CW,3),90,'u1')
def rr(w,h,r,S=4):
    p=Image.new('L',(w*S,h*S));ImageDraw.Draw(p).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=255);return np.array(p.resize((w,h),1)).astype('f4')/255
def cola(im,x,y,m,cor,a=1.):
    h,w=m.shape;x,y=int(round(x)),int(round(y));im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-m[...,None]*a)+np.array(cor,'f4')*(m[...,None]*a)
KMAX=None;PXC=None;ROT=None;SOME=0.
def linha(im,n):
    k=sum(n>=i for i in INI)-1 if KMAX is None else KMAX;ent=eo((n+6)/10) if n<4 else 1
    cola(im,X0-22,Y0-74,rr(7*CW+6*GP+44,CH+100,26),(14,10,11),.82)
    for j in range(7):
        x=X0+j*(CW+GP)
        if j>k:
            m=rr(CW,CH,12)-np.pad(rr(CW-4,CH-4,10),2);cola(im,x,Y0,np.clip(m,0,1),(255,255,255),.26);continue
        t=(n-INI[j])/7 if j else 1;e=eo(t);w=max(8,int(CW*(.35+.65*e)));h=max(8,int(CH*(.35+.65*e)));xx0=x+(CW-w)//2;y0=Y0+(CH-h)//2-int(26*(1-e))
        cola(im,xx0,y0,rr(w,h,12),CORES[j] if j<k or j==0 else (255,54,122));q=cv2.resize(thumb(j,'p' if j and n<INI[j]+38 else ''),(w-8,h-8),interpolation=3);cola(im,xx0+4,y0+4,rr(w-8,h-8,9),q)
    # cursor amarelo: anda com a cena e e ele que puxa a volta
    a,b=INI[k],FIM[k];u=np.clip((n-a)/(b-a),0,1)*.92+.04
    if n>=b:u=.96-.92*sm(b,b+13,n)
    px=X0+k*(CW+GP)+u*CW
    if k and n<a+5:px=px+(X0+(k-1)*(CW+GP)+.04*CW-px)*(1-eo((n-a+1)/5))
    if PXC is not None:px=PXC
    v=np.zeros((CH+44,40),'u1');cv2.line(v,(20*8,14*8),(20*8,(CH+36)*8),255,5,cv2.LINE_AA,3);cv2.circle(v,(20*8,14*8),11*8,255,-1,cv2.LINE_AA,3)
    fx=px-20;v=cv2.warpAffine(v,np.float32([[1,0,fx-np.floor(fx)],[0,1,0]]),(41,CH+44));cola(im,np.floor(fx),Y0-24,v.astype('f4')/255,AMA)
    a=eo((n-INI[k])/6) if k else 1
    if ROT:
        im[:]=mix(im,let(ROT,'mon',34,X0+6,Y0-44,'lm'),(245,245,245));return im
    tx=let(NOMES[k],'mon',34,X0+52,Y0-44,'lm');im[:]=mix(im,tx*a,(245,245,245));im[:]=mix(im,let(str(k+1),'mon',34,X0+6,Y0-44,'lm')*a,(140,200,255) if 0 else tuple(min(255,c+30) for c in CORES[k]));return im
# ---------- quadro
def confete(im,n,camada,m,sai):
    f=36+int(n-160);q=np.zeros((H,W,4),'f4');z=.56 if camada==0 else .66
    for o,ox,oy,fl in(((0,-40,-60,0),(30,500,-120,1),(44,0,900,1),(14,520,860,0)) if camada==0 else ((22,-120,120,1),(50,560,640,0),(8,150,1050,0))):
        c=cv2.imread(f'el/c{f+o if f+o<=144 else 30+(f+o)%115}.webp',-1);c=c[:,::-1] if fl else c
        c=cv2.warpAffine(c,np.float32([[z,0,ox],[0,z,oy]]),(W,H),flags=cv2.INTER_AREA).astype('f4');w=c[...,3:]/255;q[...,:3]=q[...,:3]*(1-w)+c[...,:3]*w;q[...,3:]=np.maximum(q[...,3:],c[...,3:])
    al=q[...,3]/255
    if camada:   # na frente, nenhuma peca passa sobre placar e titulo
        k,l,st,ce=cv2.connectedComponentsWithStats((al>.05).astype('u1'));y=ce[:,1];g=(np.clip((y-820)/90,0,1)+np.clip((170-y)/60,0,1))*np.clip((np.hypot((ce[:,0]-660)/1.15,y-1255)-170)/60,0,1);al=al*np.clip(g,0,1).astype('f4')[l]
    w=al[...,None]*sai*sm(160,165,n)*m;return im*(1-w)+q[...,:3]*w
def pesos(n):
    w=[0.]*7;e=[0]+[sm(INI[i]-8,INI[i],n) for i in range(1,7)];e[4]=float(n>=286);e[5]=float(n>=358)
    for i in range(7):w[i]=e[i] if i==0 else e[i]
    r=[(1 if i==0 else e[i])*(1-(e[i+1] if i<6 else 0)) for i in range(7)];return r
def cores(L,lo,mo,xi,s,A,n):
    x=0;luz=None;p=pesos(n);F=[lambda *a:sat(a[0],.86)*1.04,None,esporte,romance,lambda *a:jogo(*a),documentario,comercial]
    for i,q in enumerate(p):
        if q<=0:continue
        if i==1:y,luz=suspense(L,lo,mo,xi,s,A,n)
        else:y=F[i](L,lo,mo,xi,s,A,n)
        x=x+y*q
    return x,luz
def quadroN(n,lin=True,limpo=False):
    v=abs(src(n+.5)-src(n-.5)) if n>0 and n not in(168,169) and n%72 not in(0,71) else 1
    jg=286<=n<358
    if jg:v=1
    s=src(n) if not(jg and n>=346) else src(2*(n//2))
    A=cam(n)
    if v>2.2:
        q=int(min(12,max(6,v*2)));q=int(min(30,q*2.6)) if 134<=n<216 else q;x=0;bg=0
        for j in range(q):
            t=float(np.clip(src(n+((j+.5)/q-.5)*.55),216,299));L=((np.clip(quadro(t,A),0,255)/255)**2.2).astype('f4');lo,mo,xi=masc(t,A);y,luz=cores(L,lo,mo,xi,t,A,n);x=x+y/q;bg=bg+np.clip(1-lo-mo,0,1)/q
        lo,mo,xi=masc(s,A)
    else:
        L=((np.clip(quadro(s,A),0,255)/255)**2.2).astype('f4');lo,mo,xi=masc(s,A);bg=np.clip(1-lo-mo,0,1);x,luz=cores(L,lo,mo,xi,s,A,n)
    borda=pt((432,583),s,A)[1]
    im=out(x)
    if n<72 and lin is not None:
        a=np.clip((borda-34-yy)/50,0,1);t=let('Nada acontece','fin',104,540,330)+let('nesta cena.','fin',104,540,446);im=im*(1-np.clip(cv2.GaussianBlur(t*a,(0,0),18)*.5,0,.5))[...,None];im=mix(im,np.clip(t,0,1)*a,(255,255,255))
    if 72<=n<144:
        a=np.clip((borda-20-yy)/60,0,1) if n<108 or n>=130 else 1;b=bg*a;lz=np.clip(.88+.2*luz,0,1.05);im=im*(1-.30*bg*np.clip(1-abs(yy-485)/330,0,1)*sm(76,88,n)*(1-sm(130,142,n)))[...,None]
        im=mix(im,let('Tinha','dms',112,236,262)*b,(214,222,224))
        for t,y,tt in(('ALGUMA',384,78),('COISA',584,84)):
            e=eo((n-tt)/9);m=esc(let(t,'abr',222 if t=='ALGUMA' else 250,540,y),1.0+.04*sm(84,134,n),540,y);im=im*(1-(m*b*e)[...,None])+(np.array([66,34,246],'f4')*lz[...,None])*(m*b*e)[...,None]
        if n>=108:
            e=eo((n-108)/5);m=esc(let('no café.','dms',132,760,742),1+.25*(1-e),760,742);m=m*(1-sm(132,136,n));im=im*(1-np.clip(cv2.GaussianBlur(m,(0,0),14)*.75*e,0,.75))[...,None];im=mix(im,m*e,(236,240,242))
    if 144<=n<216:
        sai=1-sm(203,212,n)
        if n>=160:im=confete(im,n,0,bg[...,None],sai)
        ap=np.clip((borda-10-yy)/60,0,1) if n>=202 else 1
        if n>=177:
            t=(n-177)/3;z=1+.5*(1-min(t,1))**2+.03*sm(181,202,n);b=bg*ap*min(1,.4+.6*t)
            im=mix(im,esc(let('QUE','ant',168,650,428,inc=.12),z,650,428)*b,(255,255,255));im=mix(im,esc(let('POUSO!','ant',306,530,652,inc=.12),z,530,652)*b,LAR)
        if n>=169:   # desenho do replay: trajetoria e ponto do pouso
            c0=pt((436,942),300,A)
            if n>=180:
                cor_=1-np.maximum(cv2.dilate(pintura(s,A)[3],np.ones((5,5))),np.clip(xi*1.4,0,1))
                for q in range(3):
                    t=(n-180-q*4)/16
                    if 0<t<1:m=np.zeros((H,W),'u1');cv2.ellipse(m,(int(c0[0]*16),int((c0[1]-26)*16)),(int((190+330*eo(t))*16),int((58+110*eo(t))*16)),0,0,360,255,int(10-7*t)+1,cv2.LINE_AA,4);im=mix(im,m.astype('f4')/255*(1-t)*np.clip(lo,0,1)*cor_,(200,70,10) if q%2 else LAR)
        dx=-1000*(1-eo((n-144)/9))-1000*sm(203,211,n);g=poly([(a+dx,b) for a,b in((70,232),(640,232),(618,318),(48,318))]);im=mix(im,g,(70,22,10));im=mix(im,poly([(a+dx,b) for a,b in((640,232),(782,232),(760,318),(618,318))]),(255,255,255))
        k=max(0,1-(n-162)/9) if n>=162 else 0;im=mix(im,poly([(a+dx,b) for a,b in((276,232),(354,232),(332,318),(254,318))],k),LAR);T1=lambda t,px,cor,tam=62:mix(im,cv2.warpAffine(let(t,'bar',tam,px,275,'lm'),np.float32([[1,0,dx],[0,1,0]]),(W,H)),cor)
        im=T1('XÍCARA',92,(255,)*3);im=T1('1' if n>=162 else '0',296,(255,)*3);im=T1('x',362,(200,180,170));im=T1('0',420,(255,)*3);im=T1('PIRES',478,(255,)*3);im=T1("89'",668,(70,22,10))
        if n>=169:
            d2=-300*(1-eo((n-168)/6))-1000*sm(203,211,n);im=mix(im,poly([(a+d2,b) for a,b in((66,328),(262,328),(249,378),(53,378))]),LAR);im=mix(im,cv2.warpAffine(let('REPLAY','bar',40,158,354),np.float32([[1,0,d2],[0,1,0]]),(W,H)),(255,)*3)
        if n>=160:im=confete(im,n,1,1.,sai)
    if 216<=n<286:
        k=n-216;ap=np.clip((borda-20-yy)/60,0,1) if k<36 or k>=58 else 1;im=petalas(im,k,False,bg);b=bg*ap;im=im*(1-.20*bg*np.clip(1-abs(yy-470)/330,0,1)*sm(4,16,k))[...,None]
        rv=lambda a0,a1,x0,x1:np.clip((x0+(x1-x0)*eo((k-a0)/(a1-a0))-xx-(yy-450)*.25)/40,0,1)
        im=mix(im,let('Fica','gre',430,470,430)*b*rv(8,26,60,1100),(222,240,255));im=mix(im,let('mais um pouco.','gre',152,694,664)*b*rv(26,44,40,1150),(222,240,255));im=petalas(im,k,True,None)
    if 358<=n<432:
        k=n-360;ap=np.clip((borda-20-yy)/60,0,1) if k<36 or k>=58 else 1;b=bg*ap;im=im*(1-.22*bg*np.clip(1-abs(yy-440)/320,0,1)*sm(4,16,k)*(1-sm(60,70,k)))[...,None]
        im=mix(im,let('XÍCARA','mar',212,540,322)*b*eo((k-6)/8),(226,242,246));im=mix(im,let('COMUM','mar',212,540,506)*b*eo((k-12)/8),(226,242,246));im=mix(im,let('Xicara vulgaris','ita',88,560,650)*b*eo((k-22)/8),(186,240,214))
        p0=pt((190,572),s,A);p1=pt((672,985),s,A);ab=(1-eo((k-4)/12))*90;af=sm(4,10,k)*(1-sm(56,62,k));x0,y0,x1,y1=max(54,p0[0]-ab),p0[1]-ab,min(1026,p1[0]+ab),p1[1]+ab
        im=cantos(im,x0,max(y0,40),x1,y1,54,(170,226,196),af)
        if k>=29:
            e=eo((k-29)/6)*(1-sm(56,61,k));m=np.zeros((H,W),'f4');w_=int(560*max(e,.02));xl,yl=64,y1-92;cola(im,xl,yl,rr(w_,70,12),(24,30,18),.80*min(1,e*3));im=mix(im,let('hábito: voltar ao pires','med',46,xl+26,yl+34,'lm')*(xx<xl+w_-18)*min(1,e*2),(222,240,232))
    if 430<=n<504:
        k=n-432;ap=np.clip((borda-20-yy)/60,0,1) if k<36 or k>=58 else 1;b=bg*ap;im=graos(im,k,s,A,bg,False) if k<70 else im
        for t,y,tm,k0 in(('Essa pausa',318,158,4),('é sua.',524,250,14)):
            e=eo((k-k0)/9);im=mix(im,esc(let(t,'shr',tm,550,y),.80+.20*e+.03*sm(20,58,k),540,y+80,0,90*(1-e))*b*min(1,e*2.2),(226,242,255))
        im=graos(im,k,s,A,bg,True) if k<70 else im;im=selo(im,k)
    if jg:
        nn=n;n=n-72;by=borda/8;q=pixels(im);b=cv2.resize(bg,(135,240),interpolation=3)[...,None]>.5
        def tp(t,tam,x,y,cor,atras=False,an='mm'):
            p=Image.new('L',(135,240));ImageDraw.Draw(p).text((x,y),t,font=fonte('px',tam),fill=255,anchor=an);m=np.array(p)>110;s2=cv2.dilate(m.astype('u1'),np.ones((3,3)))>0;s2|=np.roll(s2,1,0)
            if n>=274:s2[int(max(0,by-3)):]=0;m[int(max(0,by-3)):]=0
            if atras:m&=b[...,0];s2&=b[...,0]
            q[s2]=(40,14,26);g=np.arange(240)[:,None]*np.ones((1,135));col=np.where((g<y)[...,None],np.array(cor[0],'f4'),np.array(cor[1],'f4'));q[m]=col[m]
        if n>=216:
            q[29:38,8:72]=(40,14,26);q[30:37,9:71]=(245,245,250);q[31:36,10:70]=(70,30,50);w=int(60*(.18+.82*(sm(254,264,n))));q[31:36,10:10+w]=(110,210,70) if n>=252 else (60,90,240);q[31:33,10:10+w]=(170,245,150) if n>=252 else (120,150,255)
            for j in range(3):coracao(q,78+j*10,30,(80,50,235) if j<2 or n>=254 else (90,50,70))
            if n>=252:
                e=min(1,(n-252)//2/3);tp('DIA',28,68,58+int(26*(1-e)),((250,250,255),(130,220,255)),True);
                cx,cy=pt((432,640),s,A)/8
                for j,(vx,vy) in enumerate(((-3.0,-5.4),(-1.2,-6.6),(1.6,-6.2),(3.2,-5.0),(.3,-4.4))):
                    t=(n-252)//2-j*.6
                    if t>=0 and n<276:moeda(q,cx+vx*t*1.5,cy+vy*t*.95+.36*t*t,int(t+j)//1)
                if n>=256:tp('SALVO!',19,68,84,((120,232,255),(40,150,255)))
                if n>=256:tp('+100',9,107,116-min(9,(n-256)//2),((255,255,255),(255,255,255)))
        im=cv2.resize(q.astype('u1'),(W,H),interpolation=0).astype('f4');n=nn
    else:
        gr=2.+2.4*pesos(n)[1];im=im+cv2.GaussianBlur(np.random.default_rng(n).normal(0,1,(H,W)).astype('f4'),(0,0),.8)[...,None]*gr
    im=im.astype('f4')
    if limpo:return np.clip(linha(im.copy(),n),0,255).astype('u1'),np.clip(im,0,255).astype('u1')
    if lin:im=linha(im,n)
    return np.clip(im,0,255).astype('u1')
# ---------- final: seis telas, frase, assinatura
SF=PC([500,634,690,735,810],[200,289,345,388,416]);MA=cv2.imread('ma.png',0) if os.path.exists('ma.png') else None;OF=np.load('of.npy') if os.path.exists('of.npy') else None
def camf(n):
    u=sm(700,760,n);z=1.08-.08*u;X=620+28*u;Y=952+68*u;q=.75*z;return np.float64([[q,0,X-648*z],[0,q,Y-1020*z]])
@lru_cache(64)
def limpo(q):return cv2.imread(f'cl/{q}.jpg')
def tela(w,n):
    '''mundo w dentro da grade'''
    if n<562:k=36+(n-504)*22/58.;ks=[k]
    elif n<576:ks=[float(rew(n+d,562,576,58,2)) for d in(-.35,-.12,.12,.35)]
    else:ks=[float(min(n-576,57))]
    r=0
    for k in ks:r=r+limpo(INI[w]+int(np.clip(round(k),0,57))).astype('f4')/len(ks)
    return r[88:728]
CEL=[(c*540,l*640) for l in range(3) for c in range(2)]
def grade(im,n):
    for w in range(1,7):
        c0,l0=CEL[w-1];n0=504+9*(w-1);e=eo((n-n0)/11)
        if n>=630:e=1-sm(630+1.2*(w-1),640+1.2*(w-1),n)
        if e<=0 or n<n0:continue
        tx,ty=X0+w*(CW+GP),Y0;m=6*e+2;x=tx+(c0+m-tx)*e;y=ty+(l0+m-ty)*e;ww=CW+(540-2*m-CW)*e;hh=CH+(640-2*m-CH)*e
        p=np.exp(-max(n-612,0)/3.)*(n>=612);g=1+.035*p;x-=ww*(g-1)/2;y-=hh*(g-1)/2;ww*=g;hh*=g
        t=tela(w,n);z=max(ww/540,hh/640);x0,y0,x1,y1=int(round(x)),int(round(y)),int(round(x+ww)),int(round(y+hh));a,h=x1-x0,y1-y0
        if a<4 or h<4:continue
        q=cv2.resize(t,(max(a,int(540*z+.5)),max(h,int(640*z+.5))),interpolation=3 if z<1 else 2);ox,oy=(q.shape[1]-a)//2,(q.shape[0]-h)//2;q=q[oy:oy+h,ox:ox+a]*(1+.22*p);M=rr(a,h,int(12+10*e),2)[...,None]
        X_0,Y_0,X_1,Y_1=max(x0,0),max(y0,0),min(x1,W),min(y1,H);S=(slice(Y_0-y0,Y_1-y0),slice(X_0-x0,X_1-x0));im[Y_0:Y_1,X_0:X_1]=im[Y_0:Y_1,X_0:X_1]*(1-M[S])+q[S]*M[S]
    return im
_L=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',-1).astype('f4')[95:326,117:1868]
VOLTA=[('tudo','abr',262,(70,40,246)),('TUDO','ant',262,(22,112,255)),('tudo','gre',330,(200,206,255)),('TUDO','px',150,(110,226,255)),('TUDO','mar',250,(214,240,222)),('tudo','shr',236,(188,226,160))]
rl=lambda m,d:cv2.warpAffine(m,np.float32([[1,0,d],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def fim(n):
    global KMAX,PXC,ROT
    KMAX=6;A=camf(n);nt=sm(709,720,n)
    if n<634:base=quadroN(min(n-504,57),None)[...,:].astype('f4') if n<560 else np.full((H,W,3),(14,10,11),'f4')
    if n<560:pass
    if n>=628:
        s=float(SF(max(n,634)));L=((np.clip(quadro(s,A),0,255)/255)**2.2).astype('f4');x=sat(L,.86)*1.04
        if nt>0:
            i=int(np.clip(round(s),330,419));o=OF[i-330]-OF[70];B=(A@np.float64([[1,0,o[0]*2],[0,1,o[1]*2],[0,0,1]]))[:2];lo=cv2.warpAffine(MA,B,(W,H),flags=1).astype('f4')/255
            lz=0. if n<720 else [1.35,.5,.35,1.25,1.0][min(n-720,4)]*(1+.12*np.exp(-max(n-724,0)/8.));l=lum(x);cy=A@np.array([432*2-6,656*2-9,1.]);ro=C(1.0,.16,.42)
            glo=rad(540,430,760,430,.8)[...,None];bl=cv2.resize(cv2.GaussianBlur(cv2.resize(lo,(270,480)),(0,0),9),(W,H));bo=np.clip(lo*1.05-rl(bl,-34)*1.05,0,1)+np.clip(lo*1.05-rl(bl,34)*1.05,0,1)
            no=x*.05*(1-lo[...,None])+x*lo[...,None]*(.10+.34*rad(cy[0]-250,cy[1]+150,330,360)[...,None])
            no=no+l*ro*(glo*.50-.27*rad(540,430,470,190,1.5)[...,None])*(1-lo[...,None])*lz+l*lo[...,None]*ro*lz*(.92*rad(cy[0],cy[1]-40,420,190,.9)[...,None]+.75*bo[...,None])
            f=cv2.imread(f'el/f{int(np.clip((n-708)*25/30,0,111))}.jpg',0).astype('f4')/255;f=f*np.clip(np.minimum(np.arange(810),809-np.arange(810))/230,0,1)[None]**1.3;f=cv2.warpAffine(f,np.float32([[.62,0,cy[0]-.62*330],[0,.62,cy[1]-.62*1400]]),(W,H));f=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(540,960),interpolation=3),(0,0),7),(W,H))**1.2*1.0+np.maximum(f-.13,0)**1.3*.12
            fd=np.clip((cy[1]-10-yy)/120,0,1)*np.clip((yy-700)/120,0,1);no=no+(f*fd)[...,None]*C(1.0,.62,.78)*.5*lz
            x=x*(1-nt)+no*nt
        im=out(x)+cv2.GaussianBlur(np.random.default_rng(n).normal(0,1,(H,W)).astype('f4'),(0,0),.8)[...,None]*2.2
        so=lambda m,f=.55:im*(1-np.clip(cv2.GaussianBlur(m,(0,0),20)*f,0,.6))[...,None]
        if n<722:
            fa=1-sm(711,718,n);e=eo((n-638)/8);m=let('A cena é a mesma.','fin',104,540,322)*e*fa;im=so(m);im=mix(im,m,(255,)*3)
            if n>=656:e=eo((n-656)/8);m=let('A edição muda','fin',104,540,446)*e*fa;im=so(m);im=mix(im,m,(255,)*3)
            if n>=660:
                j=int((n-660)//5)
                if j<6:t,f,tm,c=VOLTA[j];u=(n-660)%5
                else:t,f,tm,c='tudo.','fin',250,(255,)*3;u=min(n-690,6)
                m=esc(let(t,f,tm,540,622),1+.10*(1-min(u/3,1))**2,540,622)*fa;im=so(m,.6);im=mix(im,m,c)
        if n>=720:
            br=min([1.3,.45,.3,1.2,1.0][min(n-720,4)],1.);k=800/_L.shape[1];a=cv2.resize(_L[...,3]/255,None,fx=k,fy=k,interpolation=3);c=cv2.resize(_L[...,:3]*_L[...,3:]/255,None,fx=k,fy=k,interpolation=3);h,w=a.shape;x0,y0=(W-w)//2,372-h//2
            hal=np.zeros((H,W),'f4');hal[y0:y0+h,x0:x0+w]=a;hal=cv2.resize(cv2.GaussianBlur(cv2.resize(hal,(270,480),interpolation=3),(0,0),11),(W,H));im=im+hal[...,None]*np.array([150,34,74],'f4')*br
            r=im[y0:y0+h,x0:x0+w];im[y0:y0+h,x0:x0+w]=r*(1-a[...,None]*br)+c*br
            e=eo((n-730)/9);im=mix(im,let('@vitorantonio.edita','med',50,540,536-int(0))*e,(245,)*3);e=eo((n-738)/9);im=mix(im,let('Orçamento na DM','mon',52,540,620)*e,(245,)*3)
            wd=ImageDraw.Draw(Image.new('L',(8,8))).textlength('Orçamento na DM',font=fonte('mon',52));m=np.zeros((H,W),'u1');cv2.circle(m,(int((540+wd/2+20)*16),int(638*16)),int(8*16),255,-1,cv2.LINE_AA,4);im=mix(im,m.astype('f4')/255*e,AMA)
    else:im=base
    im=im.astype('f4')
    if n<562 or n>=628:
        ps=max(sm(712,722,n),sm(541,551,n)*(n<600),(1-sm(634,642,n))*(n>600))
        if ps<1:
            if n<628:PXC=X0+6*(CW+GP)+.04*CW
            else:PXC=X0+(.3+.0*n)*CW+(np.clip((n-655)/35.,0,1)*6)*(CW+GP)+.35*CW*sm(690,712,n)
            ROT='a mesma cena, 6 mundos';z=im.copy() if ps>0 else None;im=linha(im,900)
            if ps>0:im=z*ps+im*(1-ps)
    PXC=ROT=KMAX=None
    if n<650:im=grade(im,n)
    return np.clip(im,0,255).astype('u1')
def total(n,**k):return quadroN(n,**k) if n<504 else fim(n)
if __name__=='__main__':
    if sys.argv[1]=='v':
        S=[]
        for n in map(int,sys.argv[3:]):q=cv2.resize(total(n),(360,640),interpolation=3);cv2.putText(q,str(n),(4,16),0,.5,(0,255,255),1);S.append(q)
        cv2.imwrite(f'v_{sys.argv[2]}.png',np.hstack(S))
    elif sys.argv[1]=='t':
        for j in map(int,sys.argv[2:]):
            for p,k in((('',50),) if j==0 else (('',46 if j==2 else 52),('p',12))):q=quadroN(INI[j]+k,False);q=q[560:560+726];cv2.imwrite(f'el/t{j}{p}.png',cv2.resize(q,(CW-8,CH-8),interpolation=3))
    else:
        import subprocess
        a,b=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',sys.argv[4]],stdin=subprocess.PIPE)
        for n in range(a,b):
            if n>=504:p.stdin.write(fim(n).tobytes());continue
            f,c=quadroN(n,limpo=True);p.stdin.write(f.tobytes());cv2.imwrite(f'cl/{n}.jpg',cv2.resize(c,(540,960),interpolation=cv2.INTER_AREA),[1,97])
        p.stdin.close();p.wait()
