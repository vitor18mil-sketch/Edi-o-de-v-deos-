import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/699197924864/scratchpad/bm/fo/';F1=D+'instrument-serif-400-normal.ttf';F2=D+'instrument-serif-400-italic.ttf';F3=D+'inter-tight-500-normal.ttf'
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
c=cv2.imread('p0.png').astype('f4')/255;g=np.load('pm.npy').astype('f4');H,W=c.shape[:2];y,x=np.mgrid[:H,:W].astype('f4')
lab=cv2.cvtColor(c,cv2.COLOR_BGR2Lab);q=ss(lab[...,1]*.8+lab[...,2]*.6,3,11);g=np.where(y>2080,g*np.maximum(G(q,2.),ss(y,2500,2520)*(lab[...,0]<30)),g);g=np.clip(g,0,1)
rng=np.random.default_rng(5)
def ruido(ex,ey,s):
    n=np.zeros((H//4,W//4),'f4')
    for k in range(4):n+=cv2.resize(rng.standard_normal((max(2,int(H/4/ey*2**k)),max(2,int(W/4/ex*2**k)))).astype('f4'),(W//4,H//4),interpolation=cv2.INTER_CUBIC)*.55**k
    return cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)
n=ruido(170,34,1);n2=ruido(420,60,1)
# nevoa do mar atras do portal: cobre a cidade e o barco, deixa o morro aparecer aos poucos
fundo=c.copy();cc=c*(1-g[...,None]);w=1-g;bl=G(cc,22)/np.maximum(G(w,22),.02)[...,None];lon=ss(y,1980,2130)[...,None];fundo=np.where(g[...,None]>.5,bl,c)*(1-lon)+bl*lon
nv=ss(y+n*46+n2*60,1880,2300);cor=np.array([.735,.70,.655],'f4')*(1-ss(y,1900,2560)[...,None]*.0)+np.array([.03,.035,.06],'f4')*ss(y,2150,2560)[...,None]
agua=ss(y,2546,2562)
ev=fundo*(1-(nv*.985)[...,None])+cor*(nv*.985)[...,None]*(1+(.022*n+.045*n2)[...,None]);f=ev*(1-agua[...,None])+c*agua[...,None]
bruma=np.exp(-((y-2566)/34)**2)*.42*np.clip(1+.35*n,0,1.6);f=f*(1-bruma[...,None])+cor*bruma[...,None]
cal=ss(lab[...,1]*.8+lab[...,2]*.6,-5,2.5)*g
b=lab.copy();b[...,0]=lab[...,0]*1.10+3.5*cal;b[...,1]=-.4+lab[...,1]*.02;b[...,2]=2.2+lab[...,2]*.05;velha=np.clip(cv2.cvtColor(b,cv2.COLOR_Lab2BGR),0,1)
d=lab.copy();d[...,0]=lab[...,0]*1.07+1;d[...,1]*=1.05;d[...,2]*=1.04;nova=np.clip(cv2.cvtColor(d,cv2.COLOR_Lab2BGR),0,1)
def cena(al):
    p=velha*(1-al[...,None])+nova*al[...,None];p=c*(1-cal[...,None])+p*cal[...,None]
    pe=(ss(y+n*18,2330,2570)*.20)[...,None];p=p*(1-pe)+cor*pe
    o=f*(1-g[...,None])+p*g[...,None]
    # reflexo baixo, na propria onda
    rf=np.exp(-((y-2565)/190))*(y>2560);col=G((g*cal)[2380:2540].mean(0,keepdims=True).repeat(3,0),40)[1];on=((n*16+(c@np.array([.114,.587,.299],'f4')-.35)*120)).astype('i4');col=col[np.clip(x.astype('i4')+on,0,W-1)];lu=np.clip(c@np.array([.114,.587,.299],'f4')*1.6,0,1)
    k=rf*col*al*.42*ss(lu+.10*n,.10,.75)*(1-.75*ss(lu,.62,1.));k=np.clip(k,0,.4)[...,None];return o*(1-k)+np.array([.10,.13,.62],'f4')*(.35+.65*lu[...,None])*k
def texto(im,fr,yb,tam,fic,ink,ponto=None,yf=None):
    P=Image.fromarray((np.clip(im[...,::-1],0,1)*255).astype('u1'));dr=ImageDraw.Draw(P);T=[(t,ImageFont.truetype(F,tam),k) for t,F,k in fr];X=(1080-sum(dr.textlength(t,f_) for t,f_,_ in T))/2
    for t,f_,k in T:dr.text((X,yb),t,font=f_,fill=k,anchor='ls');X+=dr.textlength(t,f_)
    ft=ImageFont.truetype(F3,34);tot=sum(46+dr.textlength(t,ft)+(36 if t else 0) for _,t in fic)-(36 if fic[-1][1] else 0);X=(1080-tot)/2;yc=yf or yb-tam*.98
    for h,t in fic:
        S=Image.new('L',(160,160));e=ImageDraw.Draw(S)
        if h:dr.ellipse((X,yc-17,X+34,yc+17),fill=h,outline=ink,width=2)
        else:
            for k in range(0,360,30):dr.arc((X,yc-17,X+34,yc+17),k,k+17,fill=ink,width=2)
        dr.text((X+46,yc),t,font=ft,fill=ink,anchor='lm');X+=46+dr.textlength(t,ft)+36
    return np.array(P)[...,::-1]
R=lambda i:cv2.resize(i,(1080,1920),interpolation=cv2.INTER_AREA)
ink='#10242d';vm='#c4281c';z=np.zeros((H,W),'f4')
A=texto(R(cena(z)),[('Falta ',F1,ink),('uma cor.',F2,ink)],400,176,[('#cfd6d8','Névoa'),('#2f5a6b','Petróleo'),(None,'')],ink,yf=214)
sub=1-ss(y+n*26+18*np.sin(x/90),1660,2010);B=texto(R(cena(1-sub)),[('Falta ',F1,ink),('uma cor.',F2,ink)],400,176,[('#cfd6d8','Névoa'),('#2f5a6b','Petróleo'),(vm,'')],ink,yf=214)
C_=cena(z+1);C=texto(R(C_),[('Agora ',F1,ink),('sim.',F2,vm)],400,176,[('#cfd6d8','Névoa'),('#2f5a6b','Petróleo'),(vm,'Vermelhão')],ink,yf=214)
# entrando: a nevoa do vao abre e o lago ja esta la
s=2.05;cx,cy=1112,2010;wd,hd=1080/s*2,1920/s*2;M=np.float32([[1080/wd,0,-(cx-wd/2)*1080/wd],[0,1080/wd,-(cy-hd*.52)*1080/wd]])
wp=lambda i:cv2.warpAffine(i,M,(1080,1920),flags=cv2.INTER_AREA if s<2 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
o=wp(C_.astype('f4'));gm=wp(g);Y,X=np.mgrid[:1920,:1080].astype('f4');nn=wp(n)
la=cv2.imread('lago_antes.png');la=la.astype('f4')/255;yl=1920*.52+(2562-cy)*1080/wd
r=np.hypot((X-540)/330,(Y-900)/520)+nn*.13;ab=(1-ss(r,.72,1.18))*(1-gm)*ss(Y,470,520)*ss(X,175,215)*(1-ss(X,880,915));dn=o*(1-ab[...,None])+la*ab[...,None]
E_=np.clip(dn,0,1);E_=(E_*255).astype('u1')
for k,i in zip('ABCE',(A,B,C,E_)):cv2.imwrite(f'n{k}.png',i)
cv2.imwrite('ver.jpg',np.hstack([cv2.resize(i,(540,960),interpolation=cv2.INTER_AREA) for i in(A,B,C,E_)]),[1,93])
