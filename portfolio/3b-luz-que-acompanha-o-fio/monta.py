# 3B salão: interpola o 3D, põe o pincel, faíscas douradas e textos (Playfair, movimento lento, sem repique)
import sys,os;from base import *;import base;from lista import A,B,B2,C,D
hx=lambda h:np.float32([int(h[i:i+2],16) for i in(5,3,1)])/255
CRE,OUR,VIN=map(hx,('#FBF3E8','#F0BE82','#210C0E'));SEG=[(0,72,A),(72,140,B),(140,208,B2),(208,310,C),(310,450,D)];N=450
Yg,Xg=np.mgrid[:H,:W].astype('f4');Xg/=W;Yg/=H
sv=lambda q:float(np.clip(q,0,1)**2*(3-2*np.clip(q,0,1)))
@functools.lru_cache(8)
def le(p,f):
    """quadro 3D em float; com transparência vira pré-multiplicado, com a borda limpa do granulado"""
    a=np.float32(cv2.imread(f'{p}/{f:04d}.png',-1))
    if a.shape[2]==3 or p!='rf':return a[...,:3].copy()
    k=cv2.medianBlur(np.uint8(a[...,3]),3).astype('f4');k=np.clip((G(k,.9)-10)*255/238,0,255);c=np.uint8(a[...,3]>200)[...,None]*a[...,:3];w=np.float32(a[...,3]>200)
    ch=G(c,2.2)/(G(w,2.2)[...,None]+1e-4);ok=np.clip((a[...,3:]-120)/110,0,1);cor=a[...,:3]*ok+ch*(1-ok);return np.dstack([cor*k[...,None]/255,k])
cz=lambda a:cv2.GaussianBlur(cv2.convertScaleAbs(cv2.cvtColor(a[...,:3],6)*1.5+(a[...,3]*.22 if a.shape[2]==4 else 0)),(0,0),.8)
DI=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);DI.setFinestScale(0)
@functools.lru_cache(4)
def fl(d,a,b):
    """movimento entre dois quadros 3D; onde ida e volta não batem, usa o movimento confiável dos vizinhos"""
    p,q=cz(le(d,a)),cz(le(d,b));F,R=DI.calc(p,q,None),DI.calc(q,p,None);h,w=p.shape;y,x=np.mgrid[:h,:w].astype('f4')
    def limpa(F,R,p,q):
        e=np.linalg.norm(F+cv2.remap(R,x+F[...,0],y+F[...,1],1,borderMode=1),axis=2);dd=abs(np.float32(p)-cv2.remap(np.float32(q),x+F[...,0],y+F[...,1],1,borderMode=1));tx_=G(abs(cv2.Laplacian(np.float32(p),cv2.CV_32F)),5)
        c=np.float32(np.exp(-(e/1.5)**2)*np.exp(-(dd/22)**2)*(.004+np.clip(tx_/3,0,1)))   # parede lisa não opina
        N_=lambda s,k:(G(F*c[...,None],s)*k,G(c,s)*k);T_=[N_(3,1.),N_(14,.04),N_(50,.004)];o=sum(t[0] for t in T_)/(sum(t[1] for t in T_)+1e-7)[...,None];k=np.clip(c*1.6,0,1)[...,None];return F*k+o*(1-k)
    F,R=limpa(F,R,p,q),limpa(R,F,q,p)
    if d!='rc':return F,R
    def rig(F,p):
        gx=abs(cv2.Sobel(np.float32(p),5,1,0))+abs(cv2.Sobel(np.float32(p),5,0,1));m=np.argwhere(gx[8:-8,8:-8]>np.percentile(gx,93))[::23]+8;A=np.float32(m[:,::-1]);B_=A+F[m[:,0],m[:,1]];M,_=cv2.findHomography(A,B_,cv2.RANSAC,1.);D=M[2,0]*x+M[2,1]*y+M[2,2]
        return np.float32(np.dstack([(M[0,0]*x+M[0,1]*y+M[0,2])/D-x,(M[1,0]*x+M[1,1]*y+M[1,2])/D-y]))
    return rig(F,p),rig(R,q)
def meio(d,K,f):
    a=max(k for k in K if k<=f)
    if a==f:return le(d,a)
    b=min(k for k in K if k>f);t=(f-a)/(b-a);F,R=fl(d,a,b);h,w=F.shape[:2];y,x=np.mgrid[:h,:w].astype('f4');w_=lambda i,o:cv2.remap(i,x+o[...,0],y+o[...,1],cv2.INTER_CUBIC,borderMode=1)
    f0=-(1-t)*t*F+t*t*R;f1=(1-t)**2*F-t*(1-t)*R;A,B_=le(d,a),le(d,b);um=np.clip(np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))/48,0,1);v_=lambda o,k:cv2.remap(um,x+o[...,0],y+o[...,1],1,borderMode=0)**1.5*k+1e-4*k   # fora da borda não existe imagem: vale o outro quadro
    va,vb=v_(f0,1-t)[...,None],v_(f1,t)[...,None];im=(w_(A,f0)*va+w_(B_,f1)*vb)/(va+vb);n=int(np.clip(np.percentile(abs(F),99)*1.3,5,45))|1;K_=np.ones((n,n),'u1');return np.clip(im,cv2.erode(np.minimum(A,B_),K_)-3,cv2.dilate(np.maximum(A,B_),K_)+3)
from lista import FU
gr=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)/255
def mel(c):
    # laranja -> mel/bege, como mecha matizada (só o excesso de vermelho sobre o verde)
    e=np.clip(c[...,2]-c[...,1]*1.42,0,1)[...,None];return np.dstack([c[...,:1]*1.06+e*.42,c[...,1:2]+e*.22,c[...,2:3]-e*.10])
def luzc(a,g):
    c=mel(a[...,:3]);Y=c.max(2,keepdims=True)/np.maximum(a[...,3:],.02);return c*(1+(g-1)*np.clip(Y*5,0,1)*np.clip(1.25-Y,0,1))
def tresd(f):
    i,j,K=next(s for s in SEG if s[0]<=f<s[1])
    if f<140:im=gr(meio('r',K,f));im=im if f<72 else mel(im)
    else:
        im=gr(meio('rc',[k for k in FU if i<=k<j],f));a=np.clip(gr(meio('rf',K,f)),0,1);im=im*(1-a[...,3:])+luzc(a,1+.30*sv((f-140)/20)*(1-sv((f-200)/8)) if f<208 else 1. if f<310 else 1.32)
    im=im+(im-G(im,1.6))*.5;return np.clip(im,0,1)
# ---------- texto Playfair ----------
@functools.lru_cache(None)
def pf(t,s,c,it=0,wg=700,arq=None,esp=0):
    ft=ImageFont.truetype(arq or('pfi.ttf' if it else 'pf.ttf'),int(s*2));ft.set_variation_by_axes([wg]);L=sum(ft.getlength(ch)+esp*2 for ch in t) if esp else ft.getlength(t);h=int(s*2*1.6)
    p=Image.new('L',(int(L)+120,h),0);d=ImageDraw.Draw(p)
    if esp:
        x=60
        for ch in t:d.text((x,int(s*2*1.15)),ch,255,font=ft,anchor='ls');x+=ft.getlength(ch)+esp*2
    else:d.text((60,int(s*2*1.15)),t,255,font=ft,anchor='ls')
    a=np.float32(p)/255;k=hx(c);sh=G(np.pad(a,0),14)[...,None];return np.dstack([a*k[0],a*k[1],a*k[2],a]),L/2
@functools.lru_cache(None)
def som_(t,s,it,wg,arq,esp):
    a=pf(t,s,'#000000',it,wg,arq,esp)[0][...,3];a=np.pad(a,60);a=np.clip(G(a,20)*1.25,0,1)*.62;return np.dstack([a*0+a*VIN[i]*.4 for i in range(3)]+[a])
def pal(im,t,s,x,y,k,fim=None,c='#FBF3E8',it=0,wg=700,arq=None,esp=0,dur=20,al='e'):
    """palavra: surge de baixo, devagar, sem repique; sai subindo suave"""
    if k<=0 or (fim is not None and k>=fim+9):return im
    q=1-(1-cl(k/dur))**3;a=sv(k/(dur*.6));dy=26*(1-q)
    if fim is not None and k>fim:z=sv((k-fim)/9);a*=1-z;dy-=16*z
    sp,L=pf(t,s,c,it,wg,arq,esp);ax=60 if al=='e' else 60+L;b=s*2*1.15;im=poe(im,som_(t,s,it,wg,arq,esp),mat(x,y+dy+5,.5,0,ax+60,b+60),a);return poe(im,sp,mat(x,y+dy,.5,0,ax,b),a)
lgp=lambda t,s,it=0,wg=700:pf(t,s,'#FBF3E8',it,wg)[1]
def frase(im,ls,f,fim,x=72,y=380,s=150,le_=1.08):
    for j,l in enumerate(ls):
        X=x
        for t,f0,d in l:
            im=pal(im,t,s,X,y+j*s*le_,f-f0,fim-f0,'#F0BE82' if d else '#FBF3E8',d);X+=lgp(t,s,d)+s*.25
    return im
# ---------- pincel e faíscas ----------
@functools.lru_cache(4)
def pinc(f):
    p=f'rp/{f:04d}.png'
    if not os.path.exists(p):return None
    a=np.float32(cv2.imread(p,-1))/255;a[...,:3]*=a[...,3:];return a if a.shape[1]==W else cv2.resize(a,(W,H))
@functools.lru_cache(None)
def ponta(f):
    a=pinc(f)
    if a is None:return None
    y,x=np.where(a[...,3]>.5)
    if len(y)<50:return None
    k=y>y.max()-34;return float(x[k].mean()),float(y[k].mean())-10
R_=np.random.default_rng(12)
def fais():
    o=[]
    for f in range(84,205):
        for _ in range(3 if f<140 else 2):o.append((f,R_.normal(0,1,2),R_.uniform(14,40),R_.uniform(1.2,3.6)*(1.5 if f<140 else 1),R_.uniform(0,6.28),R_.normal(0,.5),R_.uniform(.2,1.1)))
    return o
FA=fais()
def brilha(im,f):
    c=0 if f<140 else 140;o=np.zeros((H,W),'f4')
    for f0,d,vida,r,fa,vx,vy in FA:
        k=f-f0
        if k<0 or k>vida or f0<c or f>=208:continue
        p=ponta(f0)
        if p is None:continue
        e=1 if f0<140 else .55;x=p[0]+(d[0]*105+20)*e+vx*k;y=p[1]+(d[1]*60-50)*e+vy*k;a=np.sin(np.pi*k/vida)*(.55+.45*np.sin(k*.9+fa))
        if 8<x<W-8 and 8<y<H-8:cv2.circle(o,(int(x*8),int(y*8)),int(r*8),float(a),-1,cv2.LINE_AA,3)
    g=G(o,1.)+G(o,7)*2.2+G(o,26)*3.;return im+g[...,None]*OUR*np.float32([.72,.9,1.05])
def halo(im,a,l=.62):
    p=cv2.resize(im,(W//4,H//4),interpolation=3);y=p@np.float32([.11,.59,.30]);b=p*np.clip((y-l)/(1-l),0,1)[...,None];b=G(b,7)+G(b,24)*.8;return im+cv2.resize(b,(W,H))*a
def grao(im,f,s=.011):
    r=np.random.default_rng(f%7+31);return im+cv2.resize(r.normal(0,1,(H//2,W//2)).astype('f4'),(W,H))[...,None]*s
_av={}
def pil(im,t,s,y,cf,ct,k,px=44,A=104,arq='mon.ttf',wg=800,al_=1.):
    if k<=0:return im
    q=1-(1-cl(k/18))**3;sp,L=pf(t,s,ct,0,wg,arq);w=int((L+2*px)*2);p=Image.new('L',(w,A*2),0);ImageDraw.Draw(p).rounded_rectangle((0,0,w-1,A*2-1),A,fill=255);a=np.float32(p)/255*al_;z=np.dstack([a*cf[0],a*cf[1],a*cf[2],a]);o=sv(k/10)
    im=poe(im,z,mat(W/2,y,.5*(.94+.06*q),0,w/2,A),o);return poe(im,sp,mat(W/2,y+s*.36,.5*(.94+.06*q),0,60+L,s*2*1.15),o)
def logo(im,k):
    import monta_logo as m;return m.marca(im,k)
def reflexo(im,u):
    # brilho que atravessa o botão uma vez
    if not 0<u<1:return im
    if 'b' not in _av:p=Image.new('L',(W,H),0);ImageDraw.Draw(p).rounded_rectangle((156,1094,W-156,1206),56,fill=255);_av['b']=np.float32(p)/255
    x=150+800*sv(u);b=np.exp(-((Xg*W+(Yg*H-1150)*.45-x)/34)**2)*_av['b'];return im+(b*.55)[...,None]*np.float32([.85,.95,1.])
PS=[(84,138),(140,164),(165,184),(185,204)]
def quadro(f):
    im=tresd(f);im=brilha(im,f) if 84<=f<208 else im;fp=138 if f==139 else f;p=pinc(fp) if 84<=fp<=204 else None
    if p is not None:
        # entra e sai deslizando na direção do cabo
        a_,b_=next(((x,y) for x,y in PS if x<=fp<=y),(84,138));m=f<140;ki=cl((f-a_+1)/(11 if m else 6));ko=1. if m else cl((b_-f+1)/8);fo=(1-ki)**3+(1-ko)**3;en=1. if m else sv((f-a_+1)/2.5)*sv((b_-f+1)/2.5);dx,dy=(760*fo,-1250*fo) if m else (300*fo,-470*fo)
        t=ponta(fp);t=t and (t[0]+dx,t[1]+dy);g=G(p[...,3],20 if f<140 else 9);M=np.float32([[1,0,dx+(-22 if m else -9)-40*min(fo,1)],[0,1,dy+(30 if m else 13)+60*min(fo,1)]]);im=im*(1-.55*en*cv2.warpAffine(g,M,(W,H))[...,None])
        if t:r=.17 if f<140 else .085;im=im+(np.exp(-(((Xg-t[0]/W)**2+((Yg-t[1]/H)*H/W)**2)/r**2))*.20*en)[...,None]*OUR*(.25+im*2.4)
        im=poe(im,p,mat(dx,dy,1.,0,0,0),en)
    if f<72:y=(im@np.float32([.11,.59,.30]))[...,None];q=.30;im=y*q+im*(1-q);im=im*np.float32([1.05,1.,.95])*1.35
    im=np.clip(im,0,None)
    if f>=72:g=.10+.12*sv((f-84)/56);im=im*(1+g*1.3*np.clip(1-im,0,1))
    im=im*(1+.10*(im-.35));im=halo(im,.30 if f<208 else .24)
    for c0 in(140,208,310):
        if c0<=f<c0+9:im=im+OUR*.42*(1-(f-c0)/9)**2*(.5+im)
    esc=lambda y0,y1,a:1-a*sm_(Yg,y0,y1)[...,None]
    if f<72:im=im*(1-.42*(1-sm_(Yg,.26,.56))[...,None]);im=frase(im,[[('Seu',-14,0),('cabelo',-9,0)],[('perdeu',-3,0),('a',2,0)],[('luz?',7,1)]],f,64,y=400,s=172)
    elif f<208:
        im=im*(1-.42*(1-sm_(Yg,.12,.30))[...,None]) if f<140 else im*(1-.42*sm_(Yg,.42,.80)[...,None])
        im=frase(im,[[('Fio',92,0),('a',96,0),('fio,',99,1)]],f,134,y=400,s=172) if f<140 else frase(im,[[('no',143,0),('seu',148,0),('tom.',153,1)]],f,199,y=1376,s=150)
    elif f<310:im=im*(1-.46*sm_(Yg,.36,.80)[...,None]);im=frase(im,[[('Luz',212,1),('sem',217,0),('deixar',222,0)],[('de',230,0),('ser',234,0),('você.',239,1)]],f,300,y=1150,s=121)
    else:
        if f>400:z=1+.034*((f-400)/50)**1.6;im=cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H*.33*(1-z)]]),(W,H),flags=2,borderMode=1)
        im=im*(1-.50*sm_(Yg,.36,.72)[...,None]);x=W/2;im=pal(im,'STUDIO',46,x+9,330,f-331,c='#FBF3E8',wg=600,arq='mon.ttf',esp=18,al='c');im=pal(im,'Luz & Fio',196,x,512,f-337,c='#F0BE82',it=1,al='c',dur=26)
        im=pil(im,'MANDA “LUZ” NA DM',58,1150,OUR,'#210C0E',f-354,A=112);im=reflexo(im,(f-398)/26);im=pal(im,'Descobre qual técnica',46,x,1268,f-364,wg=600,arq='mon.ttf',al='c');im=pal(im,'combina com seu fio.',46,x,1324,f-367,wg=600,arq='mon.ttf',al='c');im=logo(im,f-376)
    im=im*(1-.30*np.clip(((Xg-.5)**2*2.2+(Yg-.48)**2*1.5),0,1)[...,None]);im=pil(im,'projeto demonstrativo • '+'marca fictícia',34,1461,VIN,'#FBF3E8',99,px=26,A=58,wg=700,al_=.78)
    return np.uint8(np.clip(grao(im,f),0,1)*255+.5)
def sm_(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
if __name__=='__main__':
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in([int(x) for x in sys.argv[2:]] if sys.argv[2]!='p' else range(int(sys.argv[3]),N,int(sys.argv[4]))):
        if not os.path.exists(f'{o}/{f:04d}.jpg'):cv2.imwrite(f'{o}/{f:04d}.jpg',quadro(f),[1,96])
