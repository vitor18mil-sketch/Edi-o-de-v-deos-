import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
def corta(i,x0,y0=0,w=None):
    q=cv2.imread(f'o{i}.jpg');h=q.shape[0];w=w or int(h*9/16);k=int(w*16/9);return cv2.resize(q[y0:y0+k,x0:x0+w],(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
def hsv(q):
    h=cv2.cvtColor(q,cv2.COLOR_BGR2HSV);return h[...,0],h[...,1],h[...,2]
r=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def lab(q):return cv2.cvtColor(q,cv2.COLOR_BGR2LAB)
def bgr(q):return cv2.cvtColor(q.astype('f4'),cv2.COLOR_LAB2BGR).clip(0,1)
suave=lambda m,s=1.2:cv2.GaussianBlur(m.astype('f4'),(0,0),s)
def lago():
    q=corta(9407826,338);h,s,v=hsv(q);yy=np.linspace(0,1,H)[:,None];m=((h<48)|(h>335))*r(s,.12,.30)*r(yy,.40,.44)*(r(1-yy,.12,.2));m=suave(m);L=lab(q);a=L.copy();a[...,1]=-9;a[...,2]=-3.5;a[...,0]=L[...,0]*.92;d=bgr(L*(1-m[...,None])+a*m[...,None])
    t=L.copy();t[...,1]=L[...,1]*(1+.75*m)+7*m;t[...,2]=L[...,2]*(1+.45*m);t[...,0]=L[...,0]*(1+.14*m);return d,bgr(t)
def rua():
    q=corta(38706786,430);h,s,v=hsv(q);m=((h>285)&(h<356))*r(s,.18,.34)*r(1-np.linspace(0,1,H)[:,None],.42,.5);L=lab(q);p=((h<34)|(h>340))*r(s,.30,.5)*(1-(m>.1));p=suave(p,2)
    m=suave(m,1.);a=L.copy();lum=L[...,0];a[...,0]=8+lum*.42;a[...,1]=-17-lum*.06;a[...,2]=14+lum*.12
    b=L.copy();b[...,1]*=.25;b[...,2]=b[...,2]*.45;base=L*(1-p[...,None])+b*p[...,None];d=base*(1-m[...,None])+a*m[...,None]
    t=base.copy();t[...,1]+=m*(L[...,1]*.35+4);t[...,2]+=m*-3;return bgr(d),bgr(t)
def predio():
    q=corta(3709351,2010);h,s,v=hsv(q);m=((h<40)|(h>345))*r(s,.35,.6)*r(v,.10,.22);m=suave(m,1.2);L=lab(q);a=L.copy();a[...,0]=5+L[...,0]*.34;a[...,1]=1;a[...,2]=-9;t=L.copy();t[...,1]*=1+.12*m;t[...,0]*=1+.08*m;return bgr(L*(1-m[...,None])+a*m[...,None]),bgr(t)
S1=ImageFont.truetype('../bm/fo/instrument-serif-400-normal.ttf',150);S2=ImageFont.truetype('../bm/fo/instrument-serif-400-italic.ttf',150);I=ImageFont.truetype('../bm/fo/inter-tight-500-normal.ttf',33)
def letra(q,cs,k,cor,tx,yb):
    im=Image.fromarray((q[...,::-1]*255+.5).astype('u1'));K=4;o=Image.new('RGBA',(W*2,700),(0,0,0,0));d=ImageDraw.Draw(o);R=46
    ls=[(c,n) for c,n in cs[:2+k]];ws=[R+16+I.getlength(n) for _,n in ls]+([R] if not k else []);w=sum(ws)+38*(len(ws)-1);x=(W-w)/2;y=0
    lay=Image.new('RGBA',(W*2,R*2+8),(0,0,0,0));dd=ImageDraw.Draw(lay)
    for (c,n),wi in zip(ls,ws):dd.ellipse((x*2,4,(x+R)*2,4+R*2),fill=c,outline=tx,width=4);x+=wi+38
    if not k:
        for j in range(14):dd.arc((x*2,4,(x+R)*2,4+R*2),j*360/14,j*360/14+14,fill=tx,width=4)
    lay=lay.resize((W,R+4),Image.LANCZOS);im.paste(lay,(0,yb),lay);d=ImageDraw.Draw(im);x=(W-w)/2
    for (c,n),wi in zip(ls,ws):d.text((x+R+16,yb+R/2+2),n,font=I,fill=tx,anchor='lm');x+=wi+38
    a,b=('Falta ','uma cor.') if not k else ('Agora ','sim.');w=S1.getlength(a)+S2.getlength(b);x=(W-w)/2;d.text((x,yb+185),a,font=S1,fill=tx,anchor='ls');d.text((x+S1.getlength(a),yb+185),b,font=S2,fill=cor if k else tx,anchor='ls')
    return np.asarray(im)[...,::-1]
C=[('lago',lago(),[('#1f3f41','Verde-lago'),('#b9b3a9','Pedra'),('#c8402a','Vermelho')],'#ff6a4d','#f3ede2',1400),('rua',rua(),[('#eadfd0','Cal'),('#1d3a2c','Folha'),('#d6377f','Magenta')],'#ff4f9e','#f7f2ea',300),('predio',predio(),[('#4aa3f5','Azul-céu'),('#14161c','Carvão'),('#ff4d12','Laranja')],'#f03c00','#0f1626',300)]
A,B=[],[]
for n,(d,t),cs,cor,tx,yb in C:
    if n=='rua':                                       # copa ja e escura: so acalma atras da letra
        yy,xx=np.mgrid[0:H,0:W];g=(np.exp(-((yy-405)/150.)**4)*np.exp(-((xx-540)/430.)**6))[...,None]*.5;g=cv2.GaussianBlur(g.astype('f4'),(0,0),40)[...,None];d=d*(1-g);t=t*(1-g)
    x=letra(d,cs,0,cor,tx,yb);y=letra(t,cs,1,cor,tx,yb);cv2.imwrite(f'p_{n}_0.png',x);cv2.imwrite(f'p_{n}_1.png',y);A.append(x);B.append(y)
v=np.full((H,36,3),12,'u1');h=np.full((36,W*3+72,3),12,'u1');J=np.vstack([np.hstack([A[0],v,A[1],v,A[2]]),h,np.hstack([B[0],v,B[1],v,B[2]])]);cv2.imwrite('lugares.jpg',J,[1,93]);cv2.imwrite('j.jpg',cv2.resize(J,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
