# "Um segundo": teste de 5 s, 150 quadros, 150 bpm (12 quadros por batida)
import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
from lista import C
W,H,CX,CY,R0,CV=1080,1920,540,860,400,2720
F=dict(mont='fo/montserrat-800-normal.ttf',fina='fo/montserrat-200-normal.ttf',ital='fo/playfair-display-400-italic.ttf',italb='fo/playfair-display-900-italic.ttf',mao='fo/mrs-saint-delafield-400-normal.ttf',alta='fo/anton-400-normal.ttf',larga='fo/syne-800-normal.ttf',arq='fo/archivo-black-400-normal.ttf')
ease=lambda x:x*x*(3-2*x)
cl=lambda x:min(1,max(0,x))
# ---- rajada: (quadro inicial, clipe, giro em graus por quadro)
RJ=[(48,'eclipse',.3),(60,'lua',.35),(72,'relogio',.4),(84,'balanco',-.5),(96,'turbina',4),(102,'roda',-1.6),(108,'buraco',3),(114,'fogos',.6),(120,'gazania',-2),(123,'dente',1.2),(126,'girassol',-2.4),(129,'cafe',3),(132,'rotatoria',-1.4),(135,'praca',2.4),(138,'gota',-1),(141,'tunel',0)]
FIM=144
PAL=[(48,60,'luz','mont',430),(60,72,'céu','italb',470),(72,96,'tempo','alta',470),(96,120,'força','larga',300),(120,132,'vida','mao',760),(132,144,'tudo','mont',380)]
GR=dict(sol=(.45,1.0),dente=(.72,1.0),tunel=(.5,1.0),fogos=(1.5,1.1),praca=(1.55,1.15),buraco=(1.7,1.1),relogio=(.8,.8),cafe=(.82,1.1),rotatoria=(.82,1.0),lua=(1.05,.6),terra=(1.1,1.1),gota=(.9,.8),turbina=(1.05,1),girassol=(.98,1.05),gazania=(.9,1.05),balanco=(1.05,1.1),roda=(1.25,1.1),eclipse=(1.08,1.05))
ESC={'eclipse','lua','terra','buraco','fogos','praca'}
def tela(n):
    """cada quadro recentrado: circulo no meio, raio R0, bordas completadas"""
    p=f'q/{n}_t.npy'
    if os.path.exists(p):return
    i,t,cx,cy,rx,ry,k=C[n];Q=np.load(f'q/{n}.npy',mmap_mode='r');o=[]
    for f in Q[:14]:
        f=np.array(f);sx,sy=R0/rx,R0/ry
        g=cv2.resize(f,None,fx=sx,fy=sy,interpolation=cv2.INTER_AREA if sx<1 else cv2.INTER_CUBIC);x,y=cx*sx,cy*sy
        if False:
            v=g[:int(2*y)] ;g=g.copy();novo=int(R0*1.05-y)+40
            esp=g[int(2*y):int(2*y)+novo][::-1];g=np.vstack([esp,g]);y+=novo
        h,w=g.shape[:2];c=CV//2;l,tp=int(round(c-x)),int(round(c-y));r,b=CV-l-w,CV-tp-h
        z=g[max(0,-tp):h+min(0,b),max(0,-l):w+min(0,r)]
        L,T_,R_,B_=max(0,l),max(0,tp),max(0,r),max(0,b)
        base=np.zeros((CV,CV,3),'u1');y0,x0=max(0,tp),max(0,l);base[y0:y0+z.shape[0],x0:x0+z.shape[1]]=z
        q=8;bx0,by0,bx1,by1=x0+q,y0+q,min(CV,l+w)-q,min(CV,tp+h)-q
        yy,xx=np.mgrid[0:CV,0:CV].astype('f4');dx,dy=xx-c,yy-c
        with np.errstate(all='ignore'):
            kx=np.where(dx>0,(bx1-c)/dx,np.where(dx<0,(bx0-c)/dx,1e9));ky=np.where(dy>0,(by1-c)/dy,np.where(dy<0,(by0-c)/dy,1e9))
        kb=np.minimum(kx,ky);rr=np.hypot(dx,dy);k2=np.where(kb<1,np.maximum(kb*(1-.12*(1/np.maximum(kb,1e-3)-1)),.55*kb),1).astype('f4')
        z=cv2.remap(base,c+dx*k2,c+dy*k2,cv2.INTER_LINEAR).astype('f4');d=np.where(kb<1,rr*(1-kb),0).astype('f4')
        if n in ESC:
            fundo=np.median(np.concatenate([z[by0:by1:9,bx0+3],z[by0:by1:9,bx1-3]]),0)*(.35 if n=='praca' else 1) if n!='fogos' else np.float32([12,4,6]);a=np.clip(d/90,0,1)[...,None];z=z*(1-a)+fundo*a
        elif d.max()>10:
            for sg,q in((8,40),(24,160)):
                peq=cv2.resize(z,None,fx=.25,fy=.25,interpolation=3);bl=cv2.resize(cv2.GaussianBlur(peq,(0,0),sg/4),(CV,CV));a=np.clip(d/q,0,1)[...,None];z=z*(1-a)+bl*a
        if n=='lua':z*=np.clip((R0*1.045-rr)/14,0,1)[...,None]
        z*=1-.45*np.clip(d/700,0,1)[...,None]
        o.append(np.clip(z,0,255).astype('u1'))
    np.save(p,np.stack(o))
# ---- letras
_f={}
def letra(txt,fonte,tam,esp=0,cont=0):
    k=(txt,fonte,tam,esp,cont)
    if k in _f:return _f[k]
    fo=ImageFont.truetype(F[fonte],tam);im=Image.new('L',(int(max(tam*5.2,fo.getlength(txt)))+600,int(tam*2.4)));d=ImageDraw.Draw(im);x0=300;ws=[fo.getlength(c) for c in txt]
    if esp:
        tot=sum(ws)+esp*(len(txt)-1);x=(im.width-tot)/2
        for c,w in zip(txt,ws):d.text((x,tam*1.55),c,255 if not cont else 0,fo,anchor='ls',stroke_width=cont,stroke_fill=255);x+=w+esp
        if cont:
            x=(im.width-tot)/2
            for c,w in zip(txt,ws):d.text((x,tam*1.55),c,0,fo,anchor='ls');x+=w+esp
    else:
        d.text((im.width/2,tam*1.55),txt,255,fo,anchor='ms',stroke_width=cont,stroke_fill=255)
        if cont:d.text((im.width/2,tam*1.55),txt,0,fo,anchor='ms')
    b=im.getbbox();a=np.array(im.crop((b[0]-8,b[1]-8,b[2]+8,b[3]+8)),'f4')/255;_f[k]=a;return a
def poe(m,cx,cy,s=1,rot=0,sub=None):
    h,w=m.shape;c,sn=s*math.cos(math.radians(rot)),s*math.sin(math.radians(rot))
    M=np.float32([[c,-sn,cx-c*w/2+sn*h/2],[sn,c,cy-sn*w/2-c*h/2]]);return cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR if s>.6 else cv2.INTER_AREA)
YY,XX=np.mgrid[0:H,0:W].astype('f4')
DC=np.hypot(XX-CX,YY-CY)
VIN=1-.42*np.clip((np.hypot((XX-CX)/760,(YY-940)/1220)-.35)/.95,0,1)**1.6
def acaba(im,k,ca=0.,tom=1.):
    """tratamento unico: preto violeta, brilho que vaza, grao"""
    x=np.clip(im/255,0,1.4);l=x@np.float32([.114,.587,.299])
    p=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);hl=np.clip(p-.62,0,1);x=x+.55*cv2.resize(cv2.GaussianBlur(hl,(0,0),9)+.8*cv2.GaussianBlur(hl,(0,0),30),(W,H))*np.float32([.85,.8,1.05])
    x=x/(1+.18*np.maximum(x-.6,0));x=np.clip(x,0,1);x=x*x*(3-2*x)*.45+x*.55
    x=x*VIN[...,None];x=x*(1-np.float32([.062,.039,.043]))+np.float32([.062,.039,.043])*(1-x)
    if ca>0:
        for c,s in((0,1-ca),(2,1+ca)):
            M=np.float32([[s,0,CX*(1-s)],[0,s,CY*(1-s)]]);x[...,c]=cv2.warpAffine(np.ascontiguousarray(x[...,c]),M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    g=np.random.default_rng(k).normal(0,1,(H,W)).astype('f4');g=cv2.GaussianBlur(g,(0,0),.8);x=x+g[...,None]*.030*(1-.5*l[...,None])
    return x
def raio(f):
    """raio do circulo ao longo da rajada: cresce sem parar e bate na batida"""
    u=(f-48)/(FIM-48);b=(f-48)%12;return (352+58*u)*(1+.055*math.exp(-b/1.7))
def rajada(f,n=9):
    if f in[z[0] for z in RJ]:n=28
    j=max(i for i,r in enumerate(RJ) if r[0]<=f+1e-6);t0,nm,gi=RJ[j];fim=RJ[j+1][0] if j+1<len(RJ) else FIM
    Q=np.load(f'q/{nm}_t.npy',mmap_mode='r');k=f-t0;im=np.array(Q[min(len(Q)-1,k)]);ac=np.zeros((H,W,3),'f4')
    for s in range(n):
        u=k+(s/(n-1)-.5)*.9;R=raio(t0+max(u,0));R*=1+.14*math.exp(-max(u,-.3)/.7)
        if nm=='tunel':R*=1+.9*(max(u,0)/3)**2.2
        a=math.radians((u-(fim-t0)/2)*gi);c,sn=R/R0*math.cos(a),R/R0*math.sin(a);o=CV/2
        ac+=cv2.warpAffine(im,np.float32([[c,-sn,CX-c*o+sn*o],[sn,c,CY-sn*o-c*o]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ac/=n;e,sat=GR[nm];ac=ac*e if e>=1 else 255*np.clip(ac/255,0,1)**(1+(1-e)*2.4);l=ac@np.float32([.114,.587,.299]);ac=l[...,None]*(1-sat)+ac*sat
    return np.clip(ac,0,330),raio(f),k
def anel(R,f,al=1.):
    """mostrador fino em volta do circulo; o ponto amarelo da uma volta por segundo"""
    s=2;im=Image.new('L',(W*s,H*s));d=ImageDraw.Draw(im);r=R+34
    for i in range(60):
        a=math.radians(i*6-90);l=26 if i%5==0 else 11;c,q=math.cos(a),math.sin(a);d.line([(CX+c*r)*s,(CY+q*r)*s,(CX+c*(r+l))*s,(CY+q*(r+l))*s],255 if i%5==0 else 150,5 if i%5==0 else 3)
    m=np.array(im.resize((W,H),Image.BOX),'f4')/255*al
    a=math.radians((f-48)/30*360-90);x,y=CX+math.cos(a)*(r+12),CY+math.sin(a)*(r+12);p=np.clip(13.5-np.hypot(XX-x,YY-y),0,1)*al
    return m,p
def palavra(im,f,R):
    nm=[r[1] for r in RJ if r[0]<=f][-1]
    a,b,t,fo,tm=next(p for p in PAL if p[0]<=f<p[1]);k=f-a
    fs=[fo]*24
    if t=='tempo':fs=['alta']*12+['ital']*6+['larga']*6
    if t=='tudo':fs=['mont']*3+['italb']*3+['alta']*3+['mont']*3
    g=fs[k];alvo=dict(luz=880,céu=860,tempo=930,força=960,vida=1000,tudo=960)[t]
    cheio=letra(t,g,tm);
    if t=='vida':cheio=cv2.dilate(cheio,cv2.getStructuringElement(2,(7,7)));
    esc=alvo/cheio.shape[1]
    if cheio.shape[0]*esc>400:esc=(520 if t=='vida' else 400)/cheio.shape[0]
    s=min(esc*(1+.22*math.exp(-(k%12)/1.1))*(1+.004*(k%12)),1036/cheio.shape[1]);y=CY+R*.80
    m=poe(cheio,CX,y,s);
    d=np.clip(R-DC+.5,0,1)          # dentro do circulo
    # fora: letra cheia branca; dentro: a imagem invertida em luz, com contorno
    l=(im@np.float32([.114,.587,.299]))/255;u=nm in('sol','lua','terra','balanco','turbina','gazania','dente','cafe','gota','tunel')
    br=np.float32([236,242,246]);som=cv2.GaussianBlur(m,(0,0),22)*.5
    im=im*(1-som[...,None]*(1-m[...,None]))
    fora=m*(1-d);im=im*(1-fora[...,None])+br*fora[...,None]
    dentro=m*d;inv=im*.08+np.float32([12,8,9]) if u>.5 else np.minimum(im*.22+215,250);im=im*(1-dentro[...,None])+inv*dentro[...,None]
    return im
