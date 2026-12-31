# monta.py saida qual_dir (cheio) f...  | aplica brilho, neve, nevoa, vapor, letra e aviso num quadro (sempre em 1080x1920)
import sys,math,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
import tempo as T
B='/tmp/claude-0/s/699197924864/scratchpad/borralho/';F='/tmp/claude-0/s/699197924864/scratchpad/bm/fo/inter-tight-%s-normal.ttf';W,H=1080,1920
def ft(p,t):return ImageFont.truetype(F%p,t)
# ---------- camera igual a do Blender
def proj(P,t):
    p,al,le,_=T.camera(t);f=al-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);q=P-p;z=q@f;k=le/24*H;zz=np.maximum(z,.05);return W/2+k*(q@r)/zz,H/2-k*(q@u)/zz,z
def oculto(P,t):   # atras da garrafa?
    p=T.camera(t)[0];h,ti,ya=T.garrafa(t);v=np.array([math.sin(math.radians(T.camera(t)[3])),-math.cos(math.radians(T.camera(t)[3])),0]);a=math.radians(ti);k=v;R=lambda x:x*math.cos(a)+np.cross(k,x)*math.sin(a)+np.outer(x@k,k)*(1-math.cos(a))if x.ndim==2 else None
    C=np.array([0,0,h]);inv=lambda x:(x-C)*math.cos(a)-np.cross(k,(x-C))*math.sin(a)+np.outer((x-C)@k,k)*(1-math.cos(a))
    p_=inv(p[None])[0];q=inv(P);d=q-p_;ab=T.portas(t);r=.43+.55*T.cl(ab/50)+(.05 if t<T.D[0] else 0)
    A=d[:,0]**2+d[:,1]**2;s=np.clip(-(p_[0]*d[:,0]+p_[1]*d[:,1])/np.maximum(A,1e-6),0,1);m=p_+d*s[:,None];z=m[:,2]+T.CZ;rr=np.where(z>1.85,np.where(ab>2,.34,.33 if t>=T.D[0] else .38),r);top=2.25 if 15.95<t<17.75 else 2.70;return (np.hypot(m[:,0],m[:,1])<rr)&(z>-.02)&(z<top)
rn=np.random.RandomState(4);N=15000;CX=np.array([15.,15.,8.]);P0=rn.rand(N,3)*CX;VR=1+rn.normal(0,.16,(N,3));SZ=.55+rn.rand(N)**3*1.5;FA=rn.rand(N);PH=rn.rand(N)*6.28
_i=[0.];_tt=np.arange(0,T.DUR+.2,1/120)
VT=[];_a=np.zeros(3)
for q in _tt:
    k=T.tempest(q);x=q-T.D[0];slow=1. if x<0 else 1-.80*math.exp(-((x-.75)/.62)**4);VT.append(_a.copy());_a=_a+np.array([-(6.6*k+.25),1.0*k,-(2.0*k+.55)])*slow/120   # na camera lenta a neve tambem freia
VT=np.array(VT)
def desl(t):return np.array([np.interp(t,_tt,VT[:,i]) for i in range(3)])
def campo(t,des):
    d=desl(t)*VR;w=np.stack([.05*np.sin(t*1.7+PH),.05*np.cos(t*1.3+PH*2),0*PH],1);return (P0+d+w)
def linhas(im,a,b,cor,esp):
    for (x0,y0),(x1,y1),c,e in zip(a,b,cor,esp):cv2.line(im,(int(x0*16),int(y0*16)),(int(x1*16),int(y1*16)),int(c),int(e),cv2.LINE_AA,4)
def neve(t):
    A=campo(t-1/120,0);o=np.floor(A/CX)*CX;cz=np.array([7.5,7.5,.0]);PA=A-o-cz;PB=campo(t+1/120,0)-o-cz
    x0,y0,z0=proj(PA,t-1/120);x1,y1,z1=proj(PB,t+1/120);ok=(z0>.9)&(z1>.9)&(PA[:,2]>0)&(x0>-90)&(x0<W+90)&(y0>-90)&(y0<H+90)&(z0<11);k=T.tempest(t);ok&=FA<(.20+.80*k)
    d=np.hypot(PA[:,0],PA[:,1]);ok&=(d>.55);ii=np.where(ok)[0];ii=ii[~oculto(PA[ii],t)]
    r=SZ[ii]*.0052*(T.camera(t)[2]/24*H)/z0[ii];L=np.hypot(x1-x0,y1-y0)[ii];al=np.clip(r/1.0,.25,1)*np.clip(1.45*r*2/(L*.42+r*2),.16,1)*np.clip((z0[ii]-.9)/1.3,0,1)*np.clip(1.25-z0[ii]/12,0,1)
    fr=z0[ii]<np.linalg.norm(T.camera(t)[0][:2])-.5;al=np.where(fr&(np.abs((x0[ii]-W/2))<230),al*.45,al)      # alivia na frente do produto
    fino=np.zeros((H,W),'u1');gros=np.zeros((H,W),'u1');e=np.clip(np.round(r*2),1,9);g=r>2.6
    for m,im in((~g,fino),(g,gros)):
        j=ii[m];o_=np.argsort(al[m]);linhas(im,np.stack([x0[j],y0[j]],1)[o_],np.stack([x1[j],y1[j]],1)[o_],(al[m]*235)[o_],e[m][o_])
    return np.maximum(cv2.GaussianBlur(fino,(0,0),.6),cv2.GaussianBlur(gros,(0,0),1.3)).astype('f4')/255
# ---------- po de gelo do estouro e da queda
rp_=np.random.RandomState(7)
def po(n,z0,z1,vr,vz,s):
    r=np.random.RandomState(s);a=r.rand(n)*2*np.pi;z=z0+(z1-z0)*r.rand(n);v=r.rand(n)**.7*vr;return np.stack([.46*np.sin(a),-.46*np.cos(a),z],1),np.stack([np.sin(a)*v,-np.cos(a)*v,r.normal(.3,.5,n)*vz],1),r.rand(n)**5*.010+.0015,r.rand(n)
PO=[(T.D[0],)+po(4200,.05,2.75,3.4,1.5,1)+(1.9,),(T.D[4],)+po(3000,.01,.05,3.6,1.1,2)+(1.3,),(T.D[3],)+po(500,1.,3.,1.2,.4,3)+(.7,)]
def graos(t):
    im=np.zeros((H,W),'u1')
    for t0,p,v,s,f,vida in PO:
        x=t-t0
        if x<0 or x>vida:continue
        def em(x):
            x=max(x,0);r=(1-np.exp(-(4+5*f)*x))/(4+5*f)*5.2+.10*x;q=p+v*r[:,None];q[:,2]-=.55*x*x*(1+f);return q
        A,Bb=em(x-1/120),em(x+1/120);x0,y0,z0=proj(A,t-1/120);x1,y1,z1=proj(Bb,t+1/120);ok=(z0>.6)&(z1>.6)&(A[:,2]>0);ii=np.where(ok)[0];ii=ii[~oculto(A[ii],t)];r=s[ii]*(T.camera(t)[2]/24*H)/z0[ii];L=np.hypot(x1-x0,y1-y0)[ii];al=np.clip(2.4*r/(L*.62+r*2),.03,1)*(1-x/vida)**1.1*min(1,.30+x*4);o_=np.argsort(al);j=ii[o_];linhas(im,np.stack([x0[j],y0[j]],1),np.stack([x1[j],y1[j]],1),al[o_]*230,np.clip(np.round(r[o_]*1.7),1,4))
    return cv2.GaussianBlur(im,(0,0),.7).astype('f4')/255
# ---------- nevoa e vapor filmados (Pexels, fundo preto)
class V:
    def __init__(s,f,preto,esc=1.):s.c=cv2.VideoCapture(f);s.n=int(s.c.get(7));s.p=preto;s.i=-1;s.u=None;s.e=esc
    def q(s,i):
        i=int(i)
        if i!=s.i+1:s.c.set(1,i)
        if i!=s.i:ok,a=s.c.read();s.u=np.clip((cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype('f4')/255-s.p)/(1-s.p),0,1) if ok else s.u
        s.i=i;return s.u
NE=V(B+'vid/nevoa.mp4',.05);VA=V(B+'vid/vapor.mp4',.065)
def cola(a,cx,cy,larg,flip=False):   # cx,cy: onde cai a base-centro da imagem
    h,w=a.shape;k=larg/w;M=np.float32([[k*(-1 if flip else 1),0,cx+(1 if flip else -1)*w*k/2],[0,k,cy-h*k]]);return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA,borderValue=0)
def bruma(t):   # rajada que atravessa a nevasca + nuvem do estouro e da queda
    o=np.zeros((H,W),'f4');k=T.tempest(t)
    if k>.22:
        a=NE.q(40+(t*25*1.6)%800);a=cv2.GaussianBlur(a,(0,0),2);o+=cv2.warpAffine(a,np.float32([[1.95,0,-1300+260*math.sin(t*.5)],[0,1.95,-90]]),(W,H),flags=cv2.INTER_CUBIC)*.42*(k-.2)/.8
    return o
_v0=8;h_=1080/1920
def sopro(t):   # nuvem rapida de gelo moido (usa o comeco do vapor, que nasce em nuvem)
    o=np.zeros((H,W),'f4')
    for t0,z,larg,du,fo in((T.D[0],.0,2300,1.5,.95),(T.D[4],.0,2500,1.25,.85)):
        x=t-t0
        if 0<=x<du:
            e=T.eo(x/.5,3);a=VAi(_v0+30*x+ (34 if t0==T.D[0] else 20));px,py,_=proj(np.array([[0,0,z]]),t);lg=larg*(.35+.75*e+.12*x)
            ba=py[0]+50+60*x;yy=np.arange(H,dtype='f4')[:,None];pe=np.clip((ba-yy)/(.10*lg*h_),0,1);pe=pe*pe*(3-2*pe)
            for fl,dx in((False,-.23),(True,.23)):o+=cola(a,px[0]+dx*lg*.55,ba,lg,fl)*pe*fo*(1-x/du)**1.4*min(1,x*14+.35)
    return o
def corpo_m(t):   # silhueta do corpo da garrafa em pe (a nuvem nasce por tras dela)
    m=np.zeros((H,W),'f4');A_=np.linspace(0,2*np.pi,49)[:-1];h=T.garrafa(t)[0]-T.CZ;P=np.concatenate([np.stack([r_*np.cos(A_),r_*np.sin(A_),0*A_+z_+h],1) for z_,r_ in((.0,.37),(.05,.42),(1.80,.42),(2.16,.27),(2.68,.30))]);x,y,_=proj(P,t);u=np.zeros((H,W),'u1')
    for a_ in(slice(0,144),slice(96,192),slice(144,240)):cv2.fillConvexPoly(u,cv2.convexHull(np.stack([x,y],1)[a_].astype('f4')).astype('i4'),255,cv2.LINE_AA)
    return cv2.GaussianBlur(u,(0,0),2.).astype('f4')/255
_ca={}
def VAi(i):
    i=int(i)
    if i not in _ca:
        if len(_ca)>40:_ca.clear()
        _ca[i]=np.clip((cv2.GaussianBlur(VA.q(i),(0,0),1.1)-.02)/.98,0,1)
    return _ca[i]
_cx=None
def centro(i):   # de onde o vapor sai no video original (media movel, para nao tremer)
    global _cx
    if _cx is None:
        import os
        if not os.path.exists(B+'cx.npy'):
            q=[];c=cv2.VideoCapture(B+'vid/vapor.mp4');c.set(1,50)
            for _ in range(300):a=c.read()[1][-260:,:,0].astype('f4').sum(0);a=np.clip(a-np.percentile(a,30),0,None)**1.5;q.append((a*np.arange(a.size)).sum()/a.sum())
            np.save(B+'cx.npy',np.convolve(np.pad(q,30,'edge'),np.hanning(61)/np.hanning(61).sum(),'valid'))
        _cx=np.load(B+'cx.npy')
    return _cx[int(min(max(i-50,0),299))]
_AL=np.array([(-.322,0,2.43),(-.340,0,2.60),(-.29,0,2.80),(-.17,0,2.90),(0,0,2.93),(.17,0,2.90),(.29,0,2.80),(.340,0,2.60),(.322,0,2.43)]);_an=np.linspace(0,2*np.pi,49)[:-1]
_CI=np.concatenate([np.stack([r*np.cos(_an),r*np.sin(_an),0*_an+z],1) for z,r in((2.20,.222),(2.25,.222),(2.26,.30),(2.655,.30),(2.675,.235))])
def tampa_m(t):   # silhueta da tampa: o vapor passa por tras dela
    o=np.zeros((H,W),'f4')
    for q in(t-.006,t,t+.006):
        z,gi,la,inc=T.tampa(q);az=T.camera(q)[3];ya=T.garrafa(q)[2];r=math.radians(az-ya+18);k=np.array([-math.sin(r),math.cos(r),0]);c=np.array([0,0,2.45]);g,b=math.radians(gi),math.radians(inc);y=math.radians(ya)
        def tr(P):
            p=P-c;p=np.stack([p[:,0]*math.cos(g)-p[:,1]*math.sin(g),p[:,0]*math.sin(g)+p[:,1]*math.cos(g),p[:,2]],1);p=p*math.cos(b)+np.cross(k,p)*math.sin(b)+np.outer(p@k,k)*(1-math.cos(b))+c+np.array([la*math.cos(r),la*math.sin(r),z]);p=np.stack([p[:,0]*math.cos(y)-p[:,1]*math.sin(y),p[:,0]*math.sin(y)+p[:,1]*math.cos(y),p[:,2]],1);return proj(p,q)
        m=np.zeros((H,W),'u1');x,yy,zz=tr(_CI)
        if zz.min()>.3:
            for a in(slice(0,96),slice(48,240)):cv2.fillConvexPoly(m,cv2.convexHull(np.stack([x,yy],1)[a].astype('f4')).astype('i4'),255,cv2.LINE_AA)
            x,yy,zz=tr(_AL);cv2.polylines(m,[np.stack([x,yy],1).astype('i4')],False,255,int(max(2,.060*T.camera(q)[2]/24*H/zz.mean())),cv2.LINE_AA)
        o+=m/255/3
    return o
def vapor(t):   # o vapor filmado nasce estreito, dentro da boca, e abre conforme sobe
    if not T.D[5]-.05<t<18.35:return np.zeros((H,W),'f4')
    x=t-(T.D[5]-.05);px,py,z=proj(np.array([[0,0,2.20]]),t);k=(T.camera(t)[2]/24*H)/z[0];rb=.215*k;el=max(.10,(T.camera(t)[0][2]-2.2)/np.linalg.norm(T.camera(t)[0]-np.array([0,0,2.2])))
    i=60+150*T.eo(x/1.25,2)+38*x;a=VAi(i);cx=centro(i);yy,xx=np.mgrid[:H,:W].astype('f4');u=(xx-px[0])/rb;cp=T.camera(t)[0][:2];cp=cp/np.linalg.norm(cp)*.225;_,ly,_=proj(np.array([[0,0,2.238],[cp[0],cp[1],2.238]]),t);bo=ly[0]+(ly[1]-ly[0])*np.sqrt(np.clip(1-u**2,0,1));al=np.clip(py[0]+rb*el-yy,0,None)
    e=k*3.3/1920;f=.34+.80*np.clip(al/(1.15*k),0,1)**.85;incl=-.10*al*np.clip(al/(1.5*k),0,1)   # o vento empurra um pouco
    o=cv2.remap(a,(cx+(xx-px[0]-incl)/(e*f)).astype('f4'),(1079-al/e*.92).astype('f4'),cv2.INTER_CUBIC,borderValue=0);w=np.clip((1.02-np.abs(u)/(1+al/(.33*k)))/.30,0,1);o=np.clip(o,0,1)**.86*2.5*w*w*(3-2*w)
    o*=np.clip((bo-yy)/6+.2,0,1)*(1-.90*tampa_m(t))*T.cl(x/.10)*(1-T.ss(T.rp(t,17.50,18.10)))*(1-.55*np.clip((al-.9*k)/(1.4*k),0,1));return 1-np.exp(-1.15*o)
# ---------- letra
OS=np.array([220,233,242],'f4')/255   # BGR osso
def texto(t0,t1,s,y,tam,peso=300,x=W/2,esp=0,an='m',sobe=26,mascara=True):return dict(t0=t0,t1=t1,s=s,y=y,tam=tam,peso=peso,x=x,esp=esp,an=an,sobe=sobe)
LT=[texto(.10,3.12,'Ainda tá quente?',330,104),texto(8.10,9.62,'Duas paredes.',330,96),texto(9.98,11.12,'Entre elas,',300,80,x=838),texto(10.22,11.18,'nada.',392,80,x=838),texto(12.34,13.32,'Não vaza.',1440,104),texto(14.08,15.36,'Aguenta.',330,104),texto(16.70,17.44,'Ainda.',330,132)]
def letras(t):
    A=np.zeros((H,W),'f4')
    for q in LT:
        if not q['t0']-.02<=t<=q['t1']+.3:continue
        f=ft(q['peso'],q['tam']);ws=[f.getlength(c) for c in q['s']];kern=[f.getlength(q['s'][:i+1]) for i in range(len(q['s']))];tot=kern[-1];x=q['x']-tot/2;im=np.zeros((H,W),'f4');n=len(q['s'])
        for i,c in enumerate(q['s']):
            if c==' ':continue
            u=T.eo((t-q['t0']-i*.018)/.38,4);sa=T.ei(T.cl((t-q['t1']-i*.006)/.22),2);al=T.cl((t-q['t0']-i*.018)/.10)*(1-sa)
            if al<=0:continue
            xi=x+(kern[i]-ws[i]);dy=(1-u)*q['sobe']*1.6-sa*18;L=Image.new('L',(int(ws[i])+40,q['tam']*2),0);ImageDraw.Draw(L).text((20,q['tam']*1.4),c,font=f,fill=255,anchor='ls');g=np.asarray(L,'f4')/255*al;M=np.float32([[1,0,xi-20],[0,1,q['y']-q['tam']*1.4+dy]]);im=np.maximum(im,cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR))
        A=np.maximum(A,im)
    return A
def pil(fn):
    L=Image.new('L',(W,H),0);fn(ImageDraw.Draw(L));return np.asarray(L,'f4')/255
def esp(d,x,y,t,f,e,c=255):
    w=sum(f.getlength(q)+e for q in t)-e;x-=w/2
    for q in t:d.text((x,y),q,font=f,fill=c,anchor='ls');x+=f.getlength(q)+e
AV=pil(lambda d:esp(d,W/2,176,'projeto demonstrativo • marca fictícia',ft(500,25),1.))
AS=np.clip(cv2.GaussianBlur(AV,(0,0),7)*2.2,0,1)[...,None]   # sombra macia para ler sobre qualquer fundo
def termo(t):
    a=T.eo(T.rp(t,.30,.60))*(1-T.ss(T.rp(t,2.86,3.12)))
    if a<=0:return None
    v=T.termometro(t);s=f'−{abs(round(v))}°';return pil(lambda d:(esp(d,W/2,420,'LÁ FORA',ft(500,27),4.,215),d.text((W/2+8,505),s,font=ft(300,76),fill=255,anchor='ms')))*a
LG=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',cv2.IMREAD_UNCHANGED)
def assina(im,t):
    a=T.eo(T.rp(t,18.95,19.45),3)
    if a<=0:return im
    k=430/LG.shape[1];L=cv2.resize(LG,None,fx=k,fy=k,interpolation=cv2.INTER_AREA).astype('f4');h,w=L.shape[:2];y=int(232+(1-a)*18);x=(W-w)//2;al=L[...,3:]/255*a;im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-al)+L[...,:3]/255*al
    b=T.eo(T.rp(t,19.05,19.5),3)
    if b>0:m=pil(lambda d:(d.text((W/2,232+h+52),'@vitorantonio.edita',font=ft(500,38),fill=255,anchor='ms'),d.text((W/2,232+h+102),'Orçamento na DM',font=ft(400,34),fill=225,anchor='ms')))[...,None]*b;im=im*(1-m)+OS*m
    return im
def brilho(a,t):   # halo da brasa, em luz linear
    b,g,r=a[...,0],a[...,1],a[...,2];m=np.clip((r-b-.22)*2.2,0,1)[...,None];l=(a**2.2)*m;ab=T.cl(T.portas(t)/12);h=0
    p=cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA)
    for s,k in((5,.50),(16,.22),(60,.12)):h=h+(cv2.GaussianBlur(l,(0,0),s) if s<8 else cv2.resize(cv2.GaussianBlur(p,(0,0),s/4),(W,H)))*k
    h=h*np.array([.35,.75,1.15],'f4')*(1-.62*ab)*(.75+.25*T.forca(t));return np.clip(a**2.2+h,0,1)**(1/2.2)
AZ=np.array([1.,.93,.84],'f4');QU=np.array([.34,.62,1.],'f4')
def tela(a,m,c):return 1-(1-a)*(1-np.clip(m,0,1)[...,None]*c)
def quadro(a,t):
    a=a.astype('f4')/255
    if a.shape[1]!=W:a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC),0,1)
    a=brilho(a,t);a=tela(a,bruma(t)*.8,np.array([.80,.66,.46],'f4'));s=sopro(t);s=s*(1-.80*corpo_m(t)) if s.max()>0 else s;a=tela(a,s,np.array([.98,.90,.80],'f4'));a=tela(a,neve(t)*.92,AZ);g=graos(t);a=tela(a,g,AZ)
    v=vapor(t)
    if v.max()>0:
        yy=np.arange(H,dtype='f4')[:,None];_,py,_=proj(np.array([[0,0,2.21]]),t);q=np.clip(1-(py[0]-yy)/430,0,1)**1.5;c=(np.array([.95,.92,.90],'f4')*(1-q[...,None])+QU*q[...,None]);a=1-(1-a)*(1-np.clip(v,0,1)[...,None]*c)
    x=t-T.D[0]
    if 0<=x<.14:a=tela(a,np.full((H,W),.30*(1-x/.14)**2,'f4'),np.array([.80,.88,1.],'f4'))
    L=letras(t);te=termo(t);L=L if te is None else np.maximum(L,te);so=cv2.GaussianBlur(L,(0,0),14)[...,None];a=a*(1-.34*so);a=a*(1-L[...,None])+OS*L[...,None]
    a=assina(a,t);m=AV[...,None]*.90;a=a*(1-.50*AS);a=a*(1-m)+OS*m
    return a
if __name__=='__main__':
    D,O=sys.argv[1],sys.argv[2]
    for f in map(int,sys.argv[3:]):cv2.imwrite(f'{O}/{f:04d}.jpg',(quadro(cv2.imread(f'{D}/{f:04d}.png'),f/30)*255+.5).clip(0,255).astype('u1'),[1,95])
