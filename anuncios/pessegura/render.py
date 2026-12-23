import cv2,numpy as np,sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
cv2.setNumThreads(1)
PX=726;W,H,F=1080,1920,30;BAR=72;N=BAR*9
CR=(255,244,232);BR=(84,34,14);PE=(255,214,186)
def font(n,s,w=None):
    f=ImageFont.truetype(f'fonts/{n}.ttf',s)
    if w: f.set_variation_by_axes([w])
    return f
G=lambda s:font('GildaDisplay-Regular',s);S=lambda s:font('Sacramento-Regular',s);M=lambda s,w=600:font('Montserrat',s,w)
cl=lambda x:min(1.,max(0.,x))
eo=lambda x:1-(1-cl(x))**4
ei=lambda x:cl(x)**3
def ss(x): x=cl(x);return x*x*(3-2*x)
def back(x): x=cl(x)-1;return 1+2.4*x**3+1.4*x**2
@lru_cache(None)
def txt(s,fn,size,w,col,sh=130,track=0):
    f={'G':G,'S':S}[fn](size) if fn!='M' else M(size,w)
    wd=int(f.getlength(s)+track*len(s));p=70
    im=Image.new('RGBA',(wd+2*p,int(size*1.5)+2*p));
    def dr(im,c):
        d=ImageDraw.Draw(im)
        if track:
            x=p
            for ch in s: d.text((x,p),ch,font=f,fill=c);x+=f.getlength(ch)+track
        else: d.text((p,p),s,font=f,fill=c)
    if sh:
        k=im.copy();dr(k,(70,24,8,sh));im=k.filter(ImageFilter.GaussianBlur(14))
        k=Image.new('RGBA',im.size);dr(k,(70,24,8,sh));im=Image.alpha_composite(im,k.filter(ImageFilter.GaussianBlur(4)))
    k=Image.new('RGBA',im.size);dr(k,col+(255,));im=Image.alpha_composite(im,k)
    a=np.asarray(im).astype(np.float32);return a[...,[2,1,0]],a[...,3:]/255,p,wd
@lru_cache(None)
def card(w,h,r,col,sh=1):
    p=50;im=Image.new('RGBA',(w+2*p,h+2*p))
    if sh:
        ImageDraw.Draw(im).rounded_rectangle((p,p+12,p+w,p+h+12),r,fill=(70,24,8,110));im=im.filter(ImageFilter.GaussianBlur(18))
    b=Image.new('RGBA',(4*w,4*h));ImageDraw.Draw(b).rounded_rectangle((0,0,4*w-1,4*h-1),4*r,fill=col+(255,));b=b.resize((w,h),Image.LANCZOS)
    k=Image.new('RGBA',im.size);k.paste(b,(p,p));im=Image.alpha_composite(im,k)
    a=np.asarray(im).astype(np.float32);return a[...,[2,1,0]],a[...,3:]/255,p,w
def put(fr,L,x,y,al=1,sc=1,wipe=1):
    c,a,p,wd=L
    if al<=.003 or sc<=.01:return
    h,w=a.shape[:2]
    if wipe<1:
        g=np.clip((wipe*(wd+160)-(np.arange(w)-p))/160,0,1).astype(np.float32);a=a*g[None,:,None]
    # x,y = canto do conteúdo; escala em torno do centro; subpixel
    cx,cy=x+wd/2,y+(h-2*p)/2
    A=np.float32([[sc,0,cx-sc*w/2],[0,sc,cy-sc*h/2]])
    x0,y0=max(0,int(A[0,2])-1),max(0,int(A[1,2])-1);x1,y1=min(W,int(A[0,2]+sc*w)+2),min(H,int(A[1,2]+sc*h)+2)
    if x1<=x0 or y1<=y0:return
    A[0,2]-=x0;A[1,2]-=y0;sz=(x1-x0,y1-y0)
    pm=cv2.warpAffine(c*a,A,sz,flags=cv2.INTER_LINEAR);aa=cv2.warpAffine(a,A,sz,flags=cv2.INTER_LINEAR)[...,None]
    R=fr[y0:y1,x0:x1];R*=1-aa*al;R+=pm*al
def line(fr,s,fn,size,w,col,y,t,t0,x=None,out=None,sh=130,track=0,wipe=False,d=.55):
    L=txt(s,fn,size,w,col,sh,track);x=(W-L[3])/2 if x is None else x
    k=eo((t-t0)/d);al=cl((t-t0)/.25)
    if out is not None: al*=1-ss((t-out)/.2)
    if wipe: put(fr,L,x,y,al,1,ss((t-t0)/.7))
    else: put(fr,L,x,y+46*(1-k),al)
# ---------- imagens
hero=cv2.imread('hero.png');mask=cv2.imread('mask.png',0).astype(np.float32)/255
hs=1.2;hero=cv2.resize(hero,(W,H),interpolation=cv2.INTER_LANCZOS4)
hero=cv2.addWeighted(hero,1.45,cv2.GaussianBlur(hero,(0,0),1.6),-.45,0).astype(np.float32)
mk=cv2.GaussianBlur(cv2.resize(mask,(W,H)),(0,0),2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
pch=((xx/hs-775)/150)**2+((yy/hs-1328)/140)**2<1
dep=cv2.GaussianBlur(np.maximum(mk,pch*1.5).astype(np.float32),(0,0),9)+.5*np.clip((yy-1200)/720,0,1)
def heroF(cx,cy,z,px,sweep=None,blur=0):
    mx=(xx-W/2)/z+cx+dep*px;my=(yy-H/2)/z+cy
    f=cv2.remap(hero,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if sweep is not None and -.3<sweep<1.3:
        d=(xx+.35*yy)/(W+.35*H);b=np.exp(-((d-sweep)/.035)**2)+.35*np.exp(-((d-sweep-.07)/.015)**2)
        m=cv2.remap(mk,mx,my,cv2.INTER_LINEAR);f+=((255-f)*(b*m*.42)[...,None])*np.float32([.72,.88,1])
    return f
def cam(cx,cy,z): # limita à imagem
    return min(max(cx,W/2/z),W-W/2/z),min(max(cy,H/2/z),H-H/2/z),z
LUTx=np.linspace(0,1,256)
def curve(pts): return np.interp(LUTx,*zip(*pts))*255
lr=curve([(0,.04),(.25,.34),(.5,.64),(.8,.91),(1,1)]);lg=curve([(0,.03),(.15,.21),(.25,.325),(.5,.562),(.8,.85),(1,.98)]);lb=curve([(0,.02),(.25,.25),(.5,.49),(.8,.79),(1,.94)])
lut=np.stack([lb,lg,lr],1).astype(np.uint8)[None]
def real(d,i,cx,cy,w):
    n={'A':359,'B':448,'L':613}[d]
    def g(j):
        im=cv2.imread(f'{d}/{min(max(j,1),n):04d}.jpg');return im
    j=int(np.floor(i));fr=i-j;im=g(j)
    if fr>.05: im=cv2.addWeighted(im,1-fr,g(j+1),fr,0)
    h0,w0=im.shape[:2];w=w*w0;h=w*16/9;cx=min(max(cx*w0,w/2),w0-w/2);cy=min(max(cy*h0,h/2),h0-h/2)
    s=W/w;f=cv2.warpAffine(im,np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if d!='L':
        f=cv2.addWeighted(f,1.6,cv2.GaussianBlur(f,(0,0),s*1.1),-.6,0);f=cv2.LUT(f,lut)
        f=f.astype(np.float32)
    else: f=f.astype(np.float32)*np.float32([1.0,1.04,1.08])
    return f
def relight(f,cx,cy,rx,ry,k=.62):
    d=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2);m=np.clip((d-.75)/.7,0,1)[...,None];m=m*m*(3-2*m)
    lum=f.mean(2,keepdims=True)
    tint=np.float32([92,130,190])*(.28+lum/255*.75)
    return f*(1-m*k)+tint*m*k
def grad(f,y0,y1,k,top=False):
    g=np.clip((yy-y0)/(y1-y0),0,1);g=(1-g if top else g);g=(g*g*(3-2*g)*k)[...,None];f*=1-g;f+=np.float32([12,30,66])*g
rng=np.random.default_rng(5)
def cloud(seed):
    r=np.random.default_rng(seed);o=np.zeros((480,480),np.float32)
    for k,a in((4,1),(8,.6),(16,.35),(40,.18)): o+=a*cv2.resize(r.random((k,k)).astype(np.float32),(480,480),interpolation=cv2.INTER_CUBIC)
    o=(o-o.min())/(o.max()-o.min());return cv2.GaussianBlur(np.clip((o-.25)/.6,0,1),(0,0),9)
CL=[cloud(1),cloud(2)]
P=rng.random((420,6)).astype(np.float32)
def mist(f,t,k,burst=0):
    """névoa + gotículas; burst=nuvem inicial"""
    if burst>0:
        q=cl(t/1.5);r=eo(q);a=(1-ss(q))*burst
        if a>.01:
            z=1+r*.9;s=480/W/z;m=cv2.warpAffine(CL[0],np.float32([[s,0,120-30*r],[0,s*.8,60+20*r]]),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
            f+=(np.float32([222,238,255])-f)*(np.clip(m*.75+.35*(1-r),0,1)*a)[...,None]
    o=np.zeros((H//2,W//2),np.float32)
    for x,y,s,v,ph,b in P[:int(420*k)]:
        X=(x+.03*np.sin(t*.8+ph*6)+t*.012*(v-.5))%1*W/2;Y=(y-t*(.012+.03*v))%1*H/2
        if burst>0: e=eo(t/1.6);X=W/4+(X-W/4)*(.35+.65*e);Y=H/4+(Y-H/4)*(.35+.65*e)
        tw=.45+.55*np.sin(t*(1.5+2*v)+ph*6.28)**2
        cv2.circle(o,(int(X*16),int(Y*16)),int((.6+1.5*s**3)*16),float(b*tw*.75),-1,cv2.LINE_AA,4)
    big=np.zeros_like(o)
    for x,y,s,v,ph,b in P[:int(14*k)+1]:
        cv2.circle(big,(int(((x+t*.01)%1)*W/2),int(((y-t*.015)%1)*H/2)),int(10+26*s),float(.16*b),-1,cv2.LINE_AA)
    o=cv2.GaussianBlur(o,(0,0),.8)+.7*cv2.GaussianBlur(o,(0,0),4)+cv2.GaussianBlur(big,(0,0),3)
    o=cv2.resize(o,(W,H))[...,None];f+=(np.float32([200,228,255])-f)*np.clip(o,0,.85)
def stockpill(f,t,t0,y):
    k=back((t-t0)/.45);a=cl((t-t0)/.15)
    if a<=0:return
    C=card(322,132,34,(104,44,20));put(f,C,722,y,a,k)
    for s,yy0,sz in(('Só 2 unidades',y+18,36),('disponíveis',y+62,36)):
        L=txt(s,'M',sz,600,CR,0);put(f,L,722+(322-L[3])/2,yy0,a*cl((t-t0-.1)/.2))
def price(f,t,t0,y,sc=1,al=1):
    L1=txt('R$','M',92,700,CR);L2=txt('95','M',250,800,CR);L3=txt(',00','M',104,700,CR)
    tot=L1[3]+16+L2[3]+6+L3[3];x=PX-tot/2;k=.72+.28*back((t-t0)/.5);a=cl((t-t0)/.12)*al
    for L,dx,dy in((L1,0,112),(L2,L1[3]+16,0),(L3,L1[3]+22+L2[3],46)):
        X=x+dx+L[3]/2;Y=dy+ (L[1].shape[0]-140)/2; put(f,L,PX+(X-PX)*k-L[3]/2,y+200+(Y-200)*k-(L[1].shape[0]-140)/2,a,k)
def scene(k,t):
    u=t/2.4
    if k==0:
        f=real('B',18+t*42,.545+.01*u,.62,.82-.08*ss(u));f=relight(f,540,860,500,1150,.82)
        grad(f,1080,1600,.74);mist(f,t+3,.35)
        line(f,'“Que cheiro bom','G',116,0,CR,1290,t,-.9,out=2.2)
        line(f,'é esse?”','G',116,0,CR,1420,t,-.6,out=2.2)
    elif k==1:
        f=heroF(*cam(W/2,H/2+20*(1-u),1.10-.055*eo(u*1.1)),-9+16*u,sweep=-.1+1.0*ss((t-.5)/1.6))
        mist(f,t,.8,1)
        L='O BOTICÁRIO';line(f,L,'M',30,600,CR,128,t,.25,track=9,sh=90)
        line(f,'Cuide-se Bem','G',124,0,CR,168,t,.4,sh=110)
        line(f,'Pessegura','S',168,0,CR,268,t,.75,x=470,wipe=True,sh=120)
    elif k==2:
        if t<1.2:
            f=real('L',160+t*75,.5,.5,.92-.06*u)
        else:
            z=2.25+.18*(t-1.2);f=heroF(*cam(880,1590,z),-6+8*(t-1.2))
        grad(f,300,1000,.42,True);mist(f,t+7,.45)
        line(f,'Pêssego maduro,','G',118,0,CR,330,t,.0)
        line(f,'suculento','S',190,0,CR,440,t,.5,wipe=True)
    elif k==3:
        f=real('B',262-172*ss(t/2.15),.56,.62,.86-.05*u);f=relight(f,560,860,480,1150,.82)
        grad(f,1080,1600,.76);mist(f,t+11,.3)
        line(f,'Floral frutado com','G',100,0,CR,1300,t,.1)
        line(f,'toque aveludado','S',160,0,CR,1395,t,.5,wipe=True)
    elif k==4:
        q=ss(t/1.5);f=real('B',78+t*14,.555,.27+.47*q,.60);f=relight(f,560,960,560,1200,.7)
        grad(f,200,760,.8*ss((t-.6)/.5),True);mist(f,t+15,.5)
        line(f,'200 ml','G',150,0,CR,290,t,.95)
        line(f,'perfeito para depois do banho','M',46,600,CR,475,t,1.1)
    elif k==5:
        f=real('A',122+t*48,.47,.60,.93-.03*u);f=relight(f,500,900,540,1150,.92)
        grad(f,1080,1600,.80);mist(f,t+19,.3)
        line(f,'E tem só','G',100,0,CR,1335,t,.05)
        line(f,'2 unidades','G',150,0,PE,1430,t,.3)
    else:
        T=t; f=heroF(*cam(W/2,H/2,1.045+.03*ss(T/7.2)),7-14*T/7.2,sweep=(-.1+1.0*ss((T-.3)/1.7)) if T<3 else -.1+1.0*ss((T-4.9)/1.7))
        grad(f,150,620,.34,True);mist(f,T+23,.7,.55)
        o=4.65
        line(f,'POR APENAS','M',40,600,CR,138,T,.05,x=PX-txt('POR APENAS','M',40,600,CR,110,8)[3]/2,track=8,out=o,sh=110)
        if T<o+.3: price(f,T,.1,165,al=1-ss((T-o)/.2))
        stockpill(f,T,1.2,640 if T<o else 640)
        if T>o:
            line(f,'Garanta o seu','G',98,0,CR,150,T,4.8,x=PX-txt('Garanta o seu','G',98,0,CR)[3]/2)
            k=.8+.2*back((T-5.1)/.45);a=cl((T-5.1)/.15);pu=1+.022*max(0,np.sin((T-5.4)*2*np.pi/1.2))if T>5.4 else 1
            C=card(540,116,58,CR);put(f,C,PX-270,300,a,k*pu)
            L=txt('Me chame agora','M',50,700,BR,0);put(f,L,PX-L[3]/2,320,a,k*pu)
            # cartão do preço
            k=back((T-5.0)/.45);a=cl((T-5.0)/.15);C=card(322,150,34,CR);put(f,C,722,800,a,k)
            A=txt('R$','M',36,700,BR,0);B=txt('95,00','M',72,800,BR,0);tw=A[3]+10+B[3];x=722+(322-tw)/2
            put(f,A,x,860,a);put(f,B,x+A[3]+10,823,a)
    return f
vig=(1-.20*np.clip(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2,0,1))[...,None]
def frame(n):
    k=min(n//BAR,6);j=n-k*BAR;t=j/F;f=scene(k,t)
    # entrada: assentamento de zoom no corte
    e=0
    if k not in(0,1,6) and j<7: e=(1-eo(j/7))*.12
    last=BAR-j if k<6 else 99
    if last<=4: e=ei((5-last)/4)*.16
    if e>.004:
        for i in range(1,7): # borrão de zoom contínuo (64 amostras)
            z=1+e/2**i;f=(f+cv2.warpAffine(f,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT))*.5
    if k==0 and last<=6: f+=(np.float32([215,234,255])-f)*(.75*ss((7-last)/6))
    f=f*vig
    if n>N-10: pass
    g=np.random.default_rng(n).normal(0,2.0,(H//2,W//2)).astype(np.float32);f+=cv2.resize(g,(W,H))[...,None]
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':
        r=[cv2.resize(frame(int(n)),(432,768),interpolation=cv2.INTER_AREA) for n in sys.argv[3:]]
        while len(r)%5: r.append(r[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(r[i:i+5]) for i in range(0,len(r),5)]))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2])
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 fr/{a:04d}.mp4',shell=True,stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
