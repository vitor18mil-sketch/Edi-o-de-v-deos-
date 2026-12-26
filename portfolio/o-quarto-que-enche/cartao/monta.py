# monta.py PASTA_b FONTE.ttf SAIDA.mp4 [passo] : filme + brilho dela que vira o cartao (12,0 s a 15,5 s)
import cv2,numpy as np,sys,os,glob,subprocess
from PIL import Image,ImageDraw,ImageFont
B,FT,OUT=sys.argv[1:4];PS=int(sys.argv[4]) if len(sys.argv)>4 else 1;ID=os.path.dirname(os.path.abspath(__file__))+'/../../../identidade/';W,H,FPS,D=1080,1920,24,15.5;TC=12.0
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)));out=lambda x:1-(1-float(np.clip(x,0,1)))**3
def fonte(n):f=ImageFont.truetype(FT,n);f.set_variation_by_axes([800]);return f
def texto(s,n,cor):
    f=fonte(n);b=f.getbbox(s);i=Image.new('RGBA',(b[2]-b[0]+80,int(n*1.5)+80),(*cor,0));ImageDraw.Draw(i).text((40-b[0],40),s,font=f,fill=(*cor,255));return np.array(i).astype(np.float32)
BR=(245,245,240)
def linha(ps,n,y,t0,cor=BR):
    f=fonte(n);es=f.getlength(' ');L=[f.getlength(p) for p in ps];x=(W-sum(L)-es*(len(ps)-1))/2;r=[]
    for k,p in enumerate(ps):r.append((texto(p,n,cor),x-40,y-40,t0+k*.075));x+=L[k]+es
    return r
EL=linha(['Sua','ideia'],112,500,TC+.10)+linha(['não','cabe'],112,628,TC+.24)+linha(['no','aquário.'],112,756,TC+.38)
im=Image.open(ID+'logo-com-nome-fundo-escuro.png').convert('RGBA');im=im.crop(im.getbbox());k=min(560/im.width,300/im.height);im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS);LG=np.array(im).astype(np.float32);LG=np.pad(LG,((40,40),(40,40),(0,0)))
EL.append((LG,(W-LG.shape[1])/2,960,TC+.64));yb=960+LG.shape[0]
EL+=[(e,(W-e.shape[1])/2,yb-14,TC+.80) for e in [texto('@vitorantonio.edita',44,BR)]]
dm=texto('Orçamento na DM',50,BR);xd=(W-dm.shape[1])/2+20;EL.append((dm,xd,yb+78,TC+.95))
pt=Image.new('RGBA',(200,200),(255,214,10,0));ImageDraw.Draw(pt).ellipse((40,40,160,160),fill=(255,214,10,255));pt=np.pad(np.array(pt.resize((37,37),Image.LANCZOS)).astype(np.float32),((20,20),(20,20),(0,0)));EL.append((pt,xd-32,yb+78+40-3,TC+1.05))
print('fim do bloco em y',yb+78+110,flush=True)
def cola(F,e,x,y,a,bl):
    if a<=0:return
    e=e.copy();e[...,3]*=a
    if bl>.4:e=cv2.GaussianBlur(e,(0,0),sigmaX=.5,sigmaY=bl)
    h,w=e.shape[:2];M=np.float32([[1,0,x-int(x)],[0,1,y-int(y)]]);e=cv2.warpAffine(e,M,(w,h),flags=cv2.INTER_LINEAR);x,y=int(x),int(y);x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H);e=e[y0-y:y1-y,x0-x:x1-x];A=e[...,3:]/255;F[y0:y1,x0:x1]=F[y0:y1,x0:x1]*(1-A)+e[...,2::-1]*A
fs=sorted(glob.glob(B+'/????.png'));N=int(D*FPS);yy,xx=np.mgrid[0:H,0:W].astype(np.float32);nome={int(os.path.basename(f)[:4]):f for f in fs};ult=max(nome)
def quadro(f):f=min(f,ult);f=max(i for i in nome if i<=f);return cv2.imread(nome[f]).astype(np.float32)
UL=quadro(ult);BG=cv2.resize(cv2.GaussianBlur(cv2.resize(UL,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),16),(W,H),interpolation=cv2.INTER_CUBIC)
rg=np.random.default_rng(4);PO=[(rg.uniform(0,W),rg.uniform(0,H),rg.uniform(1.5,5),rg.uniform(14,46),rg.uniform(0,6.3)) for _ in range(46)]
def fundo(t):
    u=t-TC;c=np.array([58,26,12],np.float32)*.22
    g=lambda x,y,r:np.exp(-(((xx-x)/r)**2+((yy-y)/(r*1.25))**2))[...,None]
    F=c+BG*.16+g(540+60*np.sin(u*.8),640-14*u,520)*np.array([120,62,14],np.float32)*.20+g(420-50*np.sin(u*.6+1),1180,480)*np.array([150,34,74],np.float32)*.17
    P=np.zeros((H,W),np.float32)
    for x,y,r,v,f in PO:cv2.circle(P,(int((x+14*np.sin(u*1.1+f))*16),int(((y-v*u)%H)*16)),int(r*16),float(.35+.3*np.sin(u*1.7+f)),-1,cv2.LINE_AA,4)
    P=cv2.GaussianBlur(P,(0,0),2.2);return F+P[...,None]*np.array([235,200,120],np.float32)*.5
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS/PS),'-i','-','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-r','24','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for f in range(0,N,PS):
    t=f/FPS;c=sm((t-11.93)/.12);F=quadro(f) if c<1 else 0
    if t>11.2:
        if c>0:F=F*(1-c)+fundo(t)*c
        g=sm((t-11.24)/.74)*(1-sm((t-12.02)/.36))           # o brilho dela enche a tela e assenta
        if g>0:
            r=260+2600*sm((t-11.24)/.80);G=np.exp(-(((xx-540)/r)**2+((yy-880)/r)**2))[...,None]*g;A=np.clip(G*1.06,0,1);L_=1-(1-F/255)*(1-A*np.array([.95,.80,.45],np.float32));F=255*(L_*(1-A**3)+A**3*np.array([1.0,.90,.70],np.float32))      # luz ciano que cobre tudo por um instante
        for e,x,y,t0 in EL:
            q=(t-t0)/.34;cola(F,e,x,y+46*(1-out(q)),out(q*1.3),9*(1-out(q*1.15)))
        F=F+np.random.default_rng(f).normal(0,1.6,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None]*c
    p.stdin.write(np.clip(F,0,255).round().astype(np.uint8).tobytes())
p.stdin.close();p.wait();print('ok',N//PS)
