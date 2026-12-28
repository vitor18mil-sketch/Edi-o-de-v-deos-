import cv2,numpy as np,sys,subprocess as S
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1080,1920;LW,LH=1200,2133;FPS=30;B=60/112*4;U=B/16;NF=int(round((B*12+.6)*FPS));K=.9
I=lambda n,f=1:cv2.imread(f'l/{n}.png',f)
A=lambda n:I(n,0).astype('f4')/255
T=lambda b,u=0:(b-1)*B+u*U
def lz(f,_c={}):
    if f not in _c:_c[f]=f and eval(f,globals())
    return _c[f]
def cor(n):return lz(f"I('{n}').astype('f4')")
def al(n):
    if '-' in n:
        def faz():
            a,b=n.split('-');b=al(b);k=3 if a.startswith('serra') else 0
            if k:b=np.vstack([b[:1].repeat(k,0)*0,b[:-k]])
            return (1-al(a[1:]) if a[0]=='!' else al(a))*(1-b)
        if n not in _M:_M[n]=faz()
        return _M[n]
    if n[0]=='!':
        if n not in _M:b=al(n[1:]);_M[n]=1-np.vstack([b[:1].repeat(2,0)*0,b[:-2]])
        return _M[n]
    return lz(f"A('{n}')")
_M={}
def quadro(n,j,k):
    return cv2.imread(f'l/{n}/{min(k-1,max(0,int(j))):03d}.jpg').astype('f4')
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
out=lambda x:1-(1-np.clip(x,0,1))**3.2
inn=lambda x:np.clip(x,0,1)**2.6
def golpe(t,t0,f=1.):  # clarao e tamanho na chegada
    d=t-t0
    return (0,1,1) if d<0 else (1,1+1.25*f*np.exp(-d/.045),1+.055*f*np.exp(-d/.07))
def mat(z=1,cx=LW/2,cy=LH/2,dx=0,dy=0,g=0):
    s=K*z;c,n=np.cos(g)*s,np.sin(g)*s;return np.float32([[c,-n,W/2+dx-c*cx+n*cy],[n,c,H/2+dy-n*cx-c*cy]])
def warp(q,M):return cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def poe(F,q,a,M,g=1.,op=1.):
    a=warp(a,M)*op;q=warp(q,M)
    if g!=1:q=q*g+(g-1)*26
    a=a[...,None];return F*(1-a)+q*a
UM=np.ones((LH,LW),'f4')
# ---------- letras: metade de cima e metade de baixo se encontram na batida
def letra(txt,tam,_c={}):
    if(txt,tam)not in _c:
        f=ImageFont.truetype('../bm/fo/instrument-serif-400-normal.ttf',tam);b=f.getbbox(txt);w,h=b[2]-b[0]+80,int(tam*1.35);m=Image.new('L',(w,h));ImageDraw.Draw(m).text((40-b[0],int(tam*.12)),txt,255,font=f);a=np.asarray(m,'f4')/255;_c[txt,tam]=(a,cv2.GaussianBlur(cv2.copyMakeBorder(a,60,60,60,60,0),(0,0),22))
    return _c[txt,tam]
def escreve(F,txt,tam,y,t,t0,t1,resto=0,x=W/2,cor=(240,245,245),ant=.16,ini=-9):
    if t<max(ini,t0-ant) or t>=t1:return F
    a,sh=letra(txt,tam);h,w=a.shape;p=np.clip((t-(t0-ant))/ant,0,1);d=(1-out(p))*260+resto;meio=int(h*.52);op=np.clip(p*2.2,0,1)
    s=1-np.clip((t-(t1-.1))/.1,0,1);op*=s
    M=np.zeros((H,W),'f4');SH=np.zeros((H,W),'f4');X=x-w/2;Y=y-h/2
    def cola(Z,q,xx,yy):
        T_=np.float32([[1,0,xx],[0,1,yy]]);return np.maximum(Z,cv2.warpAffine(q,T_,(W,H),flags=cv2.INTER_LINEAR))
    Y=round(Y);X=round(X)
    if d<.6:M=cola(M,a,X,Y)
    else:
        c=a.copy();c[meio:]=0;e=a.copy();e[:meio]=0;M=cola(cola(M,c,X-d,Y),e,X+d,Y)
    SH=cola(SH,sh,X-60,Y-60)
    F=F*(1-(SH*.55*op)[...,None]);return F*(1-(M*op)[...,None])+np.float32(cor)*(M*op)[...,None]
# ---------- objetos soltos
def solto(n,m,bx):
    x0,y0,x1,y1=bx;return cor(n)[y0:y1,x0:x1],(al(m) if isinstance(m,str) else m)[y0:y1,x0:x1]
def poesolto(F,q,a,x,y,h,g=0,br=1,op=1,seg=None):
    s=h/q.shape[0];c,n=np.cos(g)*s,np.sin(g)*s;w2,h2=q.shape[1]/2,q.shape[0]/2;M=np.float32([[c,-n,x-c*w2+n*h2],[n,c,y-n*w2-c*h2]])
    if s<.6:
        k=max(.2,s*1.0);q=cv2.resize(q,None,fx=k,fy=k,interpolation=3);a=cv2.resize(a,None,fx=k,fy=k,interpolation=3);r=s/k;w2,h2=q.shape[1]/2,q.shape[0]/2;c,n=np.cos(g)*r,np.sin(g)*r;M=np.float32([[c,-n,x-c*w2+n*h2],[n,c,y-n*w2-c*h2]])
    return poe(F,q,a,M,br,op)
def caixa(a):
    ys,xs=np.where(a>.1);return max(0,xs.min()-4),max(0,ys.min()-4),xs.max()+5,ys.max()+5
def objs(_c={}):
    if not _c:
        for k,n,m in(('xic','cafe','cafe_xic'),('prato','cafe','cafe_prato')):_c[k]=solto(n,m,caixa(al(m)))
        _c['bal']=(cor('balao'),al('balao_a'))
        ids=lz("I('predio_id',0)");a=al('predio_a')
        g=((ids>0)*a).copy();_c['jan']=(cor('predio')[930:1670,560:1190],g[930:1670,560:1190])
        r=al('road_a').copy();r[1050:]=0;_c['est']=solto('road',r,caixa(r))
    return _c
def fundo():return np.zeros((H,W,3),'f4')+np.float32([12,9,9])
# ---------- cenas
SOL=[('bal',735,470,690,.0,0,-1),('est',215,430,760,.0,4,-1),('xic',235,1500,580,-.12,0,1),('jan',850,1345,430,.0,6,1),('prato',700,1750,640,.25,10,1)]
def c1(t):
    F=fundo();O=objs()
    for k,x,y,h,g,u,s in SOL:
        on,br,z=golpe(t,T(1,u) if u else -.045)
        if on:F=poesolto(F,*O[k],x,y-14*t*s*-1,h*z*(1+.02*t),g+.02*t,br)
    return F
def sai1(F,t): # os soltos voam para fora
    p=inn((t-T(2))/.2);O=objs()
    if p<1:
        for k,x,y,h,g,u,s in SOL:F=poesolto(F,*O[k],x+(x-540)*p*3.2,y+(y-960)*p*2.4,h*(1+.04+p*.5),g+.04,1)
    return F
def c2(t):
    F=fundo();d=t-T(2);q=cor('serra');fim=T(2,15)
    M=lambda k:mat(1.0+.03*d,dy=5*d)
    if t<T(3)+.05:
        on,br,z=golpe(t,T(2),.6);F=poe(F,q,al('!serra_pico'),M(.3),br)
    for u,m,k in((4,'pico-serra_meio',.6),(6,'meio-serra_frente',1.1),(10,'frente',1.7)):
        on,br,z=golpe(t,T(2,u))
        if on and t<fim:
            P=M(k);F=poe(F,q,al('serra_'+m),P,br)
            # a camada desce alem da borda: completa embaixo
    F=sai1(F,t)
    return F
def c3(t,cheio=0):
    F=fundo();d=t-T(3);q=cor('cafe');z0=1.1-.085*out(d/1.9);so=t>=T(3,15) and not cheio;M=mat(z0,dy=min(20,(1919.7*z0-1920)/2-1.5))
    if cheio or(t>=T(3,10) and not so):
        F=poe(F,q,UM,M,1 if cheio else golpe(t,T(3,10))[1])
    if cheio:return F
    for u,m in((0,'xic'),(3,'prato'),(6,'pano-cafe_prato'),(8,'flor')):
        on,br,z=golpe(t,T(3,u))
        if on and(not so or m=='xic'):F=poe(F,q,al('cafe_'+m),mat(z0*z,dy=min(20,(1919.7*z0-1920)/2-1.5)) if m[:4]!='pano' else M,br)
    return F
def xicsai(F,t):
    p=(t-T(4))/(3*U)
    if 0<=p<1:
        O=objs()['xic'];e=inn(p);F=poesolto(F,*O,455+e*330,360-e*620,700*(1-.5*e),e*.9)
    return F
def c4(t,j=None):
    F=fundo();d=t-T(4);q=quadro('road',(d*30 if j is None else j),84);M=mat(1.0+.03*max(0,d));a=al('road_a')
    if j is not None:return poe(F,q,UM,M)
    so=t>=T(4,15);yy=np.arange(LH)[:,None]
    e=al('road_esq')
    if not so:
        for u,m in((6,e),(8,1-e)):
            on,br,z=golpe(t,T(4,u))
            if on:F=poe(F,q,m,M,br)
    for k,u in enumerate((0,2,3,4)):
        on,br,z=golpe(t,T(4,u))
        if on:F=poe(F,q,a*np.float32((yy>=k*LH/4-(k>0))&(yy<(k+1)*LH/4+1)),M,br)
    return xicsai(F,t)
def bigbal(F,t,shadow=0):
    d=t-T(5);on,br,z=golpe(t,T(5));p=inn((t-T(6,2))/(6*U));y=640-26*d-1500*p;x=365+10*d
    if not on or p>=1:return F
    if shadow:
        s=np.zeros((H//4,W//4),'f4');cv2.ellipse(s,(int((x+250)/4),int((y+420)/4)),(76,70),0,0,360,1,-1);s=cv2.resize(cv2.GaussianBlur(s,(0,0),7),(W,H));F=F*(1-.42*s[...,None])
    return poesolto(F,*objs()['bal'],x,y,900*z,.015*np.sin(d*2),br)
def c5(t,cheio=0):
    F=fundo();d=t-T(5);so=t>=T(5,15) and not cheio;M=mat(1.0+.03*max(0,d))
    if cheio:return poe(F,cor('baloes'),UM,M)
    if t<T(5,2):
        F=poe(F,quadro('road',64+d*30,84),al('road_a'),mat(1.064+.03*d),1,1)
    if so:return F
    on,br,z=golpe(t,T(5,10),.4)
    if on:F=poe(F,cor('baloes_ceu'),UM,M,br)
    g=lz("I('baloes_id',0)")
    for k,u in enumerate((2,3,4,6,8)):
        on,br,z=golpe(t,T(5,u))
        if on:F=poe(F,cor('baloes'),al('baloes_a')*((g>0)&((g-1)%5==k)),mat((1.0+.03*d),dy=-7*(t-T(5,u))),br)
    return F
def onda(y0,s,_c={}):
    if(y0,s)not in _c:
        x=np.arange(LW);r=np.random.RandomState(s);y=y0+sum(r.uniform(8,34)/(1+k*.6)*np.sin(x/LW*2*np.pi*(k+.6)+r.uniform(0,6)) for k in range(5));_c[y0,s]=np.clip(np.arange(LH)[:,None]-y[None],0,2).astype('f4')/2
    return _c[y0,s]
def c6(t,j=None):
    F=fundo();d=t-T(6);q=quadro('sea',d*30 if j is None else j,90);M=mat(1.0+.025*max(0,d))
    if j is not None:return poe(F,q,UM,M)
    if T(6,10)<=t<T(6,15):return poe(F,q,UM,M)
    ys=((545,1),(985,2),(1290,3));L=[1-onda(551,1),onda(545,1)*(1-onda(991,2)),onda(985,2)*(1-onda(1296,3)),onda(1290,3)]
    for u,f,m in((8,15,L[0]),(6,16,L[1]),(3,15.5,L[2]),(0,15,L[3])):
        on,br,z=golpe(t,T(6,u),.38)
        if on and t<T(6,f):
            P=M.copy();P[1,2]+=(1-out((t-T(6,u))/.2))*46;F=poe(F,q,m,P,br)
    return F
OJ=None
def ordem():
    global OJ
    if OJ is None:
        g=lz("I('predio_id',0)");v=cor('predio').max(2);n=g.max();E=[(-(v*(g==i)).sum(),i) for i in range(1,n+1)];big=[i for _,i in sorted(E)];us=[0,0,0,0,0,1,2,2,3,3,3,4,4,5,5,5,5]+[10]*30;OJ=dict(zip(big,us))
    return OJ
def c7(t,cheio=0):
    F=fundo();d=t-T(7);M=mat(1.1-.07*sm(d/2.4),cy=LH/2+26);q=cor('predio')
    if cheio:return poe(F,q,UM,mat(1.02))
    on,br,z=golpe(t,T(7,6),.8)
    if on:F=poe(F,q,UM,M,br)
    g=lz("I('predio_id',0)")
    for u in sorted(set(ordem().values())):
        on,br,z=golpe(t,T(7,u))
        if on and u<10:
            m=np.isin(g,[i for i in ordem() if OJ[i]==u]);F=poe(F,q,al('predio_a')*m,M,br*(1.12))
    return F
def janestrela(F,t):
    p=(t-T(8))/(4*U);q=cor('predio');g=lz("I('predio_id',0)");Mb=mat(1.1-.07,cy=LH/2+26);e=sm(p)
    if p>=1.25:return F
    r=np.random.RandomState(5)
    for i,u in ordem().items():
        dx,dy=r.uniform(-90,90),r.uniform(-260,40)
        if u>=10:continue
        ys,xs=lz(f"np.where(I('predio_id',0)=={i})");x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;c=Mb@np.float32([(x0+x1)/2,(y0+y1)/2,1]);h=(y1-y0)*K*1.03*(1-e*.96)
        F=poesolto(F,q[y0:y1,x0:x1],al('predio_a')[y0:y1,x0:x1],c[0]+dx*e,c[1]+dy*e,max(3,h),0,1.12+e*2.2,1 if p<1 else 1-(p-1)/.25)
    return F
def c8(t,cheio=0):
    F=fundo();d=t-T(8);M=mat(1.09-.06*sm(d/2.3));q=cor('ceu')
    if cheio:return poe(F,q,UM,mat(1.03))
    for u,m in((2,'viva'),(4,'est'),(6,'faixa')):
        on,br,z=golpe(t,T(8,u),.8)
        if on and t<T(8,10):F=poe(F,q,al('ceu_'+m),M,br)
    on,br,z=golpe(t,T(8,8),.7)
    if on:F=poe(F,q,1-al('ceu_pin'),M,br)
    on,br,z=golpe(t,T(8,10),.8)
    if on:P=M.copy();P[1,2]+=(1-out((t-T(8,10))/.25))*90;F=poe(F,q,al('ceu_pin'),P,br)
    return janestrela(F,t)
CENAS=[lambda t:c5(t,1),lambda t:c8(t,1),lambda t:poe(fundo(),cor('serra'),UM,mat(1.03)),lambda t:c7(t,1),lambda t:c4(t,20+(t-T(9))*30),lambda t:c6(t,30+(t-T(9))*30),lambda t:c3(T(4)-.01,1)]
FX=[0,.105,.235,.335,.475,.585,.715,.86,1]
E0=[3,0,6,2,5,7,1,4];C0={0:1,1:0,2:2,3:3,4:4,5:1,6:5,7:6};C1={0:5,1:4,2:1,3:6,4:0,5:3,6:2,7:1};E1=[4,1,7,2,6,0,3,5]
def c9(t):
    u=(t-T(9))/U;F=fundo();gap=9*(1-sm((u-11)/4.6));C={}
    for k in range(8):
        a,b=E0.index(k),8+E1.index(k)
        if u<a:continue
        c,t0=(C0[k],T(9,a)) if u<b else (C1[k],T(9,b))
        if c not in C:C[c]=CENAS[c](t)
        on,br,z=golpe(t,t0,.5);y0,y1=int(FX[k]*H+gap*(k>0)),int(FX[k+1]*H-gap*(k<7));e=(1-out((t-t0)/.2))*(1 if k%2 else -1)*220;q=C[c][y0:y1]
        q=cv2.warpAffine(q,np.float32([[1,0,e],[0,1,0]]),(W,y1-y0),borderMode=cv2.BORDER_CONSTANT,borderValue=(12,9,9));F[y0:y1]=q*br+(br-1)*26
    return F
LOGO=None
def c10(t):
    global LOGO
    F=fundo();d=t-T(10);q=quadro('fim',d*30,175);p6=t-T(10,6);z=1.1-.085*out(d/2.2)+.012*(np.exp(-p6/.12) if p6>=0 else 0);on,br,_=golpe(t,T(10),.62);F=poe(F,q,UM,mat(z),br)
    s=t-T(11)
    F=escreve(F,'Agora é.',300,700,t,T(10),T(11)+.02,ant=.2)
    if s>-.1:
        e=sm((s+.1)/.7);F=255*(np.clip(F,0,255)/255)**(1+e*1.05)*(1-e*.16)
        if LOGO is None:
            L=cv2.imread('/home/user/Edi-o-de-v-deos-/identidade/logo-com-nome-fundo-escuro.png',-1).astype('f4');x0,y0,x1,y1=caixa(L[...,3]/255);L=L[y0:y1,x0:x1];k=700/L.shape[1];a=cv2.resize(L[...,3]/255,None,fx=k,fy=k,interpolation=3);LOGO=(cv2.resize(L[...,:3]*L[...,3:]/255,None,fx=k,fy=k,interpolation=3)/np.maximum(a[...,None],1e-3),a)
        if s>0:
            on,br,z=golpe(t,T(11),.6);h=LOGO[0].shape[0];F=poe(F,LOGO[0].clip(0,255),LOGO[1],np.float32([[z,0,540-350*z],[0,z,590-h/2*z]]),1+(br-1)*.5,np.clip(s/.07,0,1))
        for txt,tam,y,u in(('@vitorantonio.edita',64,800,6),('Orçamento na DM',52,895,10)):
            t0=T(11,u);p=out((t-t0)/.3)
            if t>=t0:
                f=ImageFont.truetype('../bm/fo/inter-tight-500-normal.ttf',tam);m=Image.new('L',(W,H//4));ImageDraw.Draw(m).text((540,150),txt,255,font=f,anchor='mm');a=np.asarray(m,'f4')/255;a=cv2.warpAffine(a,np.float32([[1,0,0],[0,1,y-150+(1-p)*24]]),(W,H))*p;F=F*(1-a[...,None])+np.float32([240,245,245])*a[...,None]
    return F
def cena(t):
    b=min(10,int(t/B)+1)
    F=(c1,c2,c3,c4,c5,c6,c7,c8,c9,c10)[b-1](t)
    F=np.clip(F,0,255)
    if b in(5,6):F=bigbal(F,t,b==6)
    if b==1:
        k=(t-T(1,14))/.09;rs=8+(26*np.exp(-max(0,k-1)*.5) if k>=1 else 26*out(k) if k>0 else 0)
        F=escreve(F,'Isso ainda',178,860,t,.05,T(2)-.01,resto=rs,ant=.3);F=escreve(F,'não é um vídeo.',178,1035,t,T(1,4),T(2)-.01,resto=-rs if k>0 else rs)
    if b in(1,2):
        F=escreve(F,'São só',210,960,t,T(2,1),T(2,15),ini=T(2));F=escreve(F,'pedaços.',210,1165,t,T(2,6),T(2,15))
    if b==4:F=escreve(F,'Cada um,',230,1000,t,T(4,8),T(4,15.8))
    if b==5:F=escreve(F,'no tempo certo.',168,1330,t,T(5,6),T(5,15.8))
    return F
R=[(T(2)-.03,T(2)+.2),(T(4)-.01,T(4,3)),(T(6,4),T(6,8))]
def frame(n):
    t=n/FPS+.022
    if any(a<=t<b for a,b in R):F=np.mean([cena(t+k/6*.5/FPS) for k in range(6)],0)
    else:F=cena(t)
    r=np.random.RandomState(n);g=cv2.GaussianBlur(r.normal(0,2.2,(H//1,W//1)).astype('f4'),(0,0),.6);return np.clip(F+g[...,None],0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='v':
        L=[]
        for a in sys.argv[3:]:
            b,u=a.split(':');L.append(cv2.resize(frame(int(np.ceil(T(int(b),float(u))*FPS-.6))),(320,569),interpolation=3))
        L+=[L[0]*0]*(-len(L)%8);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+8]) for i in range(0,len(L),8)]))
    else:
        a,b=int(sys.argv[2]),min(NF,int(sys.argv[3]));p=S.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 6 -pix_fmt yuv444p -x264-params threads=1 {sys.argv[4]}',shell=True,stdin=S.PIPE)
        for n in range(a,b):p.stdin.write(frame(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
