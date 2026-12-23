import sys,os,glob
from capo import *
from tempo import C,B,N
CE={c[0]:c for c in C}
def lin(p):return np.float32(cv2.imread(p))/255
def fonte_q(n,k): return int(round(CE[n][4][min(k,len(CE[n][4])-1)]))
def crop(n,k,cx,z,cy=.5,rot=0,masc=False):
    """clipe ampliado (2x): janela vertical centrada em cx (px da fonte), z = zoom sobre a altura cheia"""
    q=fonte_q(n,k);a=lin(f'pr/{n}/{q:04d}.jpg') if not masc else cv2.resize(np.float32(cv2.imread(f'pr/{n}/m{q:04d}.png',0))/255,(1800,2160));x0,_=CE[n][5];h=a.shape[0];e=H/h*z
    M=mat(W/2,H*.5,e,rot,(cx-x0)*2,h*(.5+(cy-.5)*(1-1/z)));return cv2.warpAffine(a,M.astype('f4'),(W,H),flags=cv2.INTER_CUBIC if e>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
def cheio(n,k,z=1.,cx=.5,cy=.5,m=False):
    q=fonte_q(n,k);a=lin(f'pr/{n}/{q:04d}.jpg');
    if n=='final':
        i=sorted(glob.glob('pr/final/0*.jpg')).index(f'pr/final/{q:04d}.jpg');x,y=np.load('pr/emb.npy')[i];y0,y1,x0,x1=y-44,y+13,x-80,x+80
        t=G(a[y0-3:y0+1,x0:x1].mean(0)[None],6);b=G(np.minimum(np.median(a[y1-3:y1,x0:x1],1),np.median(a[y0-3:y0+1,x0:x1],1).mean(0))[-2:].min(0)[None,None].repeat(x1-x0,1),6);u=np.linspace(0,1,y1-y0,dtype='f4')[:,None,None];p=t*(1-u)+b*u
        g=np.zeros((y1-y0,x1-x0),'f4');g[4:,8:-8]=1;g=G(g,1.6)[...,None];p=p+np.random.default_rng(q).normal(0,.006,p.shape).astype('f4');a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-g)+p*g
    a=zoom(a,z,cx,cy)
    if m:return a,zoom(np.float32(cv2.imread(f'pr/{n}/m{q:04d}.png',0))/255,z,cx,cy)
    return a
def grad(im,a,h=900):
    y=np.arange(H,dtype='f4')/h;g=a*np.clip(1-y,0,1)**1.15;return im*(1-g[:,None,None])
def soco(im,k,f=.12,n=6):
    if k>=n:return im
    q=1-sai((k+.6)/n);r=np.random.default_rng(k+5).normal(0,1,2)*9*q;im=zoom(im,1+f*q,.5,.5,0,*r);return zoomborra(im,f*q*.9,n=7) if k<4 else im
ASC=.78*1.6*2
def palavra(im,tx,t,x,y,k,sai_=None,al='e',mask=None,cor_='b',rapido=8.,modo='sobe'):
    """título: bate na tela (escala + borrão) e sai cortando para cima; x,y = linha de base"""
    if k<0 or (sai_ is not None and k>=sai_+5):return im
    sp=texto(tx,t,cor=cor_);w=sp.shape[1];ax=60 if al=='e' else w/2;v=[]
    for s in(-.35,0,.35):
        q=sai((k+1+s)/rapido);e=.5*(1+.42*(1-q));dy=-26*(1-q);a=cl((k+1.2)/2.2);
        if sai_ is not None and k>=sai_:u=(k-sai_+1+s)/5;a*=1-cl(u);dy-=70*ent(u)
        v.append((e,dy,a))
    sh=sombra_c(('t',tx,t),sp)
    e,dy,a=v[1];im=poe(im,sh,mat(x+2,y+6+dy,e,0,ax+60,t*ASC+60),a*.85,mask=mask)
    if k>=rapido-2 and (sai_ is None or k<sai_):return poe(im,sp,mat(x,y,.5,0,ax,t*ASC),1.,mask=mask)
    for e,dy,a in v:im=poe(im,sp,mat(x,y+dy,e,0,ax,t*ASC),a/2.1,mask=mask)
    return im
def etiqueta(im,tx,x,y,k,rot,t=46,A=84,sem=1,sai_=None,al='e',arq_L=None):
    if k<0 or (sai_ is not None and k>=sai_+5):return im
    L=arq_L or larg(tx,t,w=900,wd=118)+96;sp=fita(int(L),A,sem,tx,t);cx=x+L/2 if al=='e' else x
    if sai_ is not None and k>=sai_:                                   # arrancada
        u=cl((k-sai_+1)/5);return poe(im,sp,mat(cx+60*u,y-150*ent(u),.5*(1+.25*u),rot-16*u,sp.shape[1]/2,sp.shape[0]/2),1-u**2)
    return cola_fita(im,sp,cx,y,cl((k+1)/9),rot)
def frase(im,tx,x,y,k,t=40,al='e',dur=8):
    if k<0:return im
    q=sai((k+1)/dur);sp=texto(tx,t,700,arq='mon');ax=60 if al=='e' else sp.shape[1]/2
    im=poe(im,sombra_c(('m',tx,t),sp),mat(x,y+4,.5,0,ax+60,t*ASC+60),q);return poe(im,sp,mat(x-18*(1-q)*(al=='e'),y,.5,0,ax,t*ASC),q)
def passos(im,n,k):
    for i in range(5):
        x=76+i*186;y=262;s=im[y:y+9,x:x+172];c=ROXO if i<n else BRANCO*.9;p=1. if i<n-1 else sai((k+1)/10) if i==n-1 else 1
        s[:]=s*(1-.22)+BRANCO*.22*.9
        if i<n:w=int(172*p);s[:,:w]=ROXO
    return im
def titulo(im,tx,y,k,fim,mask=None,tmax=190,larg_=925):
    t=tmax
    while larg(tx,t)>larg_:t-=2
    return palavra(im,tx,t,72,y,k,fim,mask=mask)
def varre(im,k,sent=1):
    """transição: três tiras de fita gigantes atravessam a tela; cobre tudo em k=0"""
    if k<-7 or k>7:return im
    sp=fita(1500,800,55,rasgo=1)
    for j,(y,d) in enumerate(((250,0),(960,1.3),(1670,.6))):
        u=(k+d)/7.;p=np.sign(u)*abs(u)**1.5;x=W/2-sent*p*2300*(1 if j!=1 else -1)
        im=poe(im,sp,mat(x,y,.62,-9*sent,sp.shape[1]/2,sp.shape[0]/2))
    return im
def anel(im,cx,cy,k,ate=24,r=(210,250)):
    if k<0:return im
    q=sai(k/ate);o=np.zeros((H,W),'f4');e0=-120
    pts=np.array([[cx+(r[0]+7*np.sin(a*2.3+1)+10*a/6.3)*np.cos(a),cy+(r[1]+6*np.cos(a*1.7)+12*a/6.3)*np.sin(a)] for a in np.radians(np.linspace(e0,e0+395*q,140))])
    cv2.polylines(o,[np.round(pts*8).astype(int)],False,1.,11,cv2.LINE_AA,3);s=G(o,7)*.6;im=im*(1-s[...,None]);return im*(1-o[...,None])+BRANCO*o[...,None]
IN={n:b*B for n,_,b,_,_,_ in C}
def base_q(f):
    if f<IN['risco1']:                                                # 1. gancho: fita colada no capô filmado
        k=f;q=fonte_q('fita',k);cx=1105-150*k/42;z=1.04+.05*k/42;im=crop('fita',k,cx,z)
        xt=np.interp(q,[17,35,52,70],[289,202,150,57])+430;xb=np.interp(q,[17,35,52,70],[1422,1224,1081,867])+350
        x0,_=CE['fita'][5];e=H/im.shape[0];s=H/1080*z
        tl=lambda x,y:np.float32([W/2+(x-cx)*s,H/2+(y-540)*s])
        a,b=tl(xt,0),tl(xb,1080);a,b=a-(b-a)*.06,b+(b-a)*.06;p,q2=EIXO[0],EIXO[3];v,u=b-a,q2-p;c=(v[0]*u[0]+v[1]*u[1])/(u@u);d=(v[1]*u[0]-v[0]*u[1])/(u@u);R=np.float32([[c,-d],[d,c]]);T=np.vstack([np.hstack([R*1,(a-R@p)[:,None]]),[0,0,1]]).astype('f4')
        im=cor(im,1.05)
        if k>=10:
            fr=max(0.,CP[-1]*(1-sai((k-9)/9.)*1.02))
            P,kk,zz,_=enrolada(fr,130.) if fr>5 else (chapada(),np.ones(NS,'f4'),np.zeros(NS,'f4'),0)
            P2=cv2.perspectiveTransform(P.reshape(1,-1,2).astype('f4'),T)[0].reshape(-1,2,2);sm=np.zeros((H,W),'f4');Q=np.clip(P2+np.stack([9+zz*.3,12+zz*.4],1)[:,None],-9000,9000)
            for i in range(0,NS-1,2):
                j=min(i+2,NS-1);cv2.fillConvexPoly(sm,np.round(np.float32([Q[i,0],Q[i,1],Q[j,1],Q[j,0]])).astype(int),1.)
            im=im*(1-G(sm,11)*.6)[...,None];im=malha(im,P2,kk*1.02)
            if 17<=k<22:im=zoom(im,1+.03*(22-k)/5,.5,.5,0,*(np.random.default_rng(k).normal(0,8,2)*(22-k)/5))
        return im,None
    if f<IN['risco2']:k=f-IN['risco1'];return cor(crop('risco1',k,905-10*k/42,1.40+.16*io(k/42),0.),1.12,.5),None
    if f<IN['espuma']:k=f-IN['risco2'];return cor(crop('risco2',k,725,1.36+.10*k/42,.30),1.18,.5),None
    if f<IN['pincel']:k=f-IN['espuma'];return cor(cheio('espuma',k,1.02+.05*k/42),1.15,.72),None
    if f<IN['pano']:k=f-IN['pincel'];a,m=cheio('pincel',k,1.04+.04*k/42,m=True);return cor(a,1.25,.62),m
    if f<IN['poli']:k=f-IN['pano'];return cor(cheio('pano',k,1.10+.06*k/28,.45,.55),1.75,.75,cont=1.18),None
    if f<IN['dentro1']:k=f-IN['poli'];return cor(crop('poli',k,1090-105*k/56+0,1.0+.10*io(k/56),.35),1.05,.95),crop('poli',k,1090-105*k/56+0,1.0+.10*io(k/56),.35,masc=True)
    if f<IN['puxa']:
        d='dentro1' if f<IN['dentro2'] else 'dentro2';k=f-IN[d];q=fonte_q(d,k);a=lin(f'pr/{d}/{q:04d}.jpg');a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H),interpolation=3);a=a[:,:W] if a.shape[1]>=W else zoom(cv2.copyMakeBorder(a,0,0,0,W-a.shape[1],cv2.BORDER_REFLECT),1.05,0,.5)
        hs=cv2.cvtColor(np.clip(a,0,1),cv2.COLOR_BGR2HSV);h_=hs[...,0];az=np.clip((h_-195)/12,0,1)*np.clip((268-h_)/10,0,1)*np.clip(hs[...,1]*3-.6,0,1);hs[...,0]=h_*(1-az)+262*az;hs[...,2]*=1+.25*az;hs[...,1]*=1-.16*az;a=cv2.cvtColor(hs,cv2.COLOR_HSV2BGR)
        z=(1.03+.06*k/28) if d=='dentro1' else 1.10+.05*k/14;return cor(zoom(a,z,.45,.6 if d=='dentro1' else .75),.86 if d=='dentro1' else .72,.80,cont=1.2),None
    if f<IN['carro']:
        k=f-IN['puxa'];r=k-2*B;g=k/(11*B)                                # câmera única do silêncio à revelação
        J=janela(1590+70*g,1088-10*g,.905+.05*io(g),-.6+1.6*g,.10*g);px=-46*g
        ex=.62+.38*sai((r+2)/8) if r>-2 else .62
        kw=dict(luzx=-.3+.55*k/28 if r<0 else .25+1.1*((r%50)/50),parx=px)
        if r<4:kw['frente']=max(8.,150*sai(max(0,k-10)/14.)) if k>10 else None
        elif r<46:kw['frente']=150+(CP[-1]+260-150)*(.10*sai((r-4)/9)+.90*io((r-9)/36.));
        else:kw['sem_fita']=True
        if kw.get('frente') and r>34:kw['solta']=(r-34)/12.
        if r>=88:kw['limpa']=min(1.,io((r-88)/16.)+1e-4)
        o,_=cena(J,**kw)
        if 6<r<44:o=zoom(o,1.012,.5,.5,0,*(np.random.default_rng(r).normal(0,2.6,2)))
        return cor(o,ex,.9),None
    if f<IN['farol']:k=f-IN['carro'];return cor(crop('carro',k,610-30*k/28,1.06,.4),1.05,.7),None
    if f<IN['final']:k=f-IN['farol'];return cor(cheio('farol',k,1.05+.05*k/28,.3,.45),1.25,.6),None
    k=f-IN['final'];a,m=cheio('final',k,1.0+.03*k/84,.5,.66,m=True);Y=np.arange(H,dtype='f4')[:,None]/H;m=m*np.clip((Y-.46)/.03,0,1)*np.clip((.90-Y)/.03,0,1)
    on=.16 if k<5 else 1.;a=a*np.float32([1,1,1])
    if k<5:a=a*.30
    a=cor(a,1.75,.55);gl=np.exp(-(((np.mgrid[:H,:W][1]/W-.5)/.62)**2+((Y-.565)/.13)**2)).astype('f4')*(1-m)*(.0 if k<5 else .50+.05*np.sin(k*.22));a=a+gl[...,None]*ROXO*.75
    if 5<=k<14:a=a*(1+1.1*(1-(k-5)/9)**2)
    return a,m
AV={}
def aviso(im,tx):
    if tx not in AV:
        s=texto(tx,34,700,arq='mon');w=s.shape[1]//2-60+56;p=Image.new('L',(w*2,124),0);ImageDraw.Draw(p).rounded_rectangle((0,0,w*2-1,123),62,fill=255);a=np.float32(p)/255*.80;b=np.dstack([a*PRETO[0],a*PRETO[1],a*PRETO[2],a]);y0=int(62+34*.72-34*ASC);z=np.zeros((124+400,w*2+400,4),'f4');z[200+y0:200+y0+s.shape[0],200+(w*2-s.shape[1])//2:200+(w*2-s.shape[1])//2+s.shape[1]]=s;z=z[200:324,200:200+w*2]*.96;AV[tx]=b*(1-z[...,3:])+z
    s=AV[tx];return poe(im,s,mat(W/2,1461,.5,0,s.shape[1]/2,62))
_lg=None
def marca(im,k):
    global _lg
    if _lg is None:
        l=np.float32(cv2.imread('../pf/txt/logo-com-nome-fundo-escuro.png',-1))/255;l[...,:3]*=l[...,3:];_lg=l
    q=sai(k/12);e=62/_lg.shape[0];lw=_lg.shape[1]*e;s=texto('edição por',30,700,arq='mon');w=larg('edição por',30,w=700,arq='mon');x=W/2-(w+18+lw)/2;pw=int(w+18+lw+72)*2;p=Image.new('L',(pw,156),0);ImageDraw.Draw(p).rounded_rectangle((0,0,pw-1,155),78,fill=255);a=np.float32(p)/255*.94;im=poe(im,np.dstack([a*PRETO[0],a*PRETO[1],a*PRETO[2],a]),mat(W/2,1342,.5,0,pw/2,78),q)
    im=poe(im,s,mat(x,1352,.5,0,60,30*ASC),q*.9);return poe(im,_lg,mat(x+w+18,1342,e,0,0,_lg.shape[0]/2),q)
PAS=[('espuma','LAVAGEM','espuma solta a sujeira',-2.2,'pincel'),('pincel','PINCEL','onde a mão não alcança',1.6,'pano'),('pano','SECAGEM','microfibra macia',-1.4,'poli'),('poli','POLIMENTO','reduz riscos e traz brilho',1.8,'dentro1'),('dentro1','INTERIOR','espuma no console e volante',-1.8,'puxa')]
def quadro(f):
    im,m=base_q(f);im=halo(im,.42);im=vinheta(im)
    I=IN
    if f<I['risco1']+0:
        k=f;im=grad(im,.72,980);
        if k>=36:u=(k-35)/6;im=borra(zoom(im,1+.32*u*u,dy=-260*u*u),90,60*u)
        s=36;im=palavra(im,'FITA NO',156,72,430,k+3,s);im=palavra(im,'MEIO DO',156,72,582,k-4,s);im=etiqueta(im,'CAPÔ.',64,716,k-11,-2.5,150,196,3,s-11)
    elif f<I['espuma']:
        k=f-I['risco1'];j=f-I['risco2']
        if k<6:im=borra(zoom(im,1+.32*(1-k/6)**2,dy=260*(1-k/6)**2),90,60*(1-k/6))
        if j>=0:im=soco(im,j,.18)
        im=grad(im,.62,820)
        if j>=0:im=anel(im,515,985,j-5,20,(330,430))
        im=etiqueta(im,'ANTES',68,300,k-2,-2.5,50,88,4,78)
        im=palavra(im,'OLHA OS',150,72,480,k-4,37);im=palavra(im,'RISCOS.',150,72,626,k-9,32)
        im=etiqueta(im,'lavagem errada',68,430,j-1,1.4,58,102,6,39);im=etiqueta(im,'deixa essas marcas',68,544,j-3,-1.2,58,102,7,37)
    elif f<I['puxa']:
        i=[n for n,p in enumerate(PAS) if f>=I[p[0]]][-1];n,tx,sb,rt,pr=PAS[i];k=f-I[n];d=I[pr]-I[n];fim=d-5
        if n not in('espuma','dentro1'):im=soco(im,k)
        if n=='dentro1' and f>=I['dentro2']:im=soco(im,f-I['dentro2'],.10)
        im=grad(im,{'espuma':.66,'pincel':.5,'pano':.35,'poli':.66,'dentro1':.80}[n],880)
        if n=='poli' and k<9:                                        # círculo que nasce no centro
            ant,_=base_q(I['poli']-1);ant=vinheta(halo(ant,.42));Y,X=np.mgrid[:H,:W].astype('f4');dd=np.hypot(X-540,Y-900);r=1500*ent((k+2)/9.)+60*k+30;m1=np.clip(r-dd,0,1)[...,None];m2=np.clip(r*1.28+70-dd,0,1)[...,None];im=(ant*(1-m2)+ROXO*m2)*(1-m1)+im*m1
        if n=='poli':                                                # letreiro em contorno correndo por trás da politriz
            for y,sn,al in((742,1,.50),(900,-1,.62),(1058,1,.50)):
                sp=texto('POLIMENTO • POLIMENTO • POLIMENTO',150,contorno=5);im=poe(im,sp,mat(W/2+sn*(-260+9.5*k),y,.5,0,sp.shape[1]/2,150*ASC),al*sai((k-3)/9),mask=np.clip(m*1.3,0,1))
        im=passos(im,i+1,k)
        im=titulo(im,tx,470 if n!='pincel' else 500,k-1,fim,tmax=190 if n!='pincel' else 214)
        im=etiqueta(im,sb,68,560 if n!='pincel' else 594,k-3,rt,44 if n!='pano' else 54,84 if n!='pano' else 96,20+i,fim-1)
    elif f<I['carro']:
        k=f-I['puxa'];r=k-2*B;im=grad(im,.55 if r<50 else .62,860)
        im=palavra(im,'PUXA',186,72,470,k-3,2*B+2);im=palavra(im,'A FITA.',186,72,646,k-10,2*B-5)
        if r>=46:
            im=palavra(im,'METADE ANTES.',82,72,404,r-46,36);im=palavra(im,'METADE DEPOIS.',82,72,502,r-54,28)
            im=etiqueta(im,'ANTES',120,716,r-48,-3,48,88,4,36);im=etiqueta(im,'DEPOIS',668,716,r-56,2.5,48,88,8,30)
        if r>=94:im=palavra(im,'BRILHO DE',112,72,400,r-94);im=espelho(im,r-99)
    elif f<I['farol']:
        k=f-I['carro'];im=soco(im,k,.2,7);im=grad(im,.62,860);
        if k<4:im=im+(1-k/4)*.5
    elif f<I['final']:
        k=f-I['farol'];im=soco(im,k,.16)
        if k>=20:u=(k-19)/9;im=zoomborra(im,.10*u,.35,.5)*(1+1.6*u*u)+.55*u**3
    else:
        k=f-I['final'];im=grad(im,.80,900)
        if k<5:im=im+.75*(1-k/5)**2
        im=palavra(im,'QUER O SEU',114,72,398,k-1);im=palavra(im,'ASSIM?',114,72,512,k-4)
        im=etiqueta(im,'MANDA A FOTO DO SEU CARRO',540,634,k-6,-1.2,43,118,9,None,'c',936)
        if 40<=k<50:pass
        im=frase(im,'avaliação da pintura pelo WhatsApp',540,762,k-13,42,'c');im=marca(im,k-20) if k>=20 else im
    im=varre(im,f-I['espuma']);im=varre(im,f-I['dentro1'],-1)
    im=aviso(im,'projeto demonstrativo • antes e depois simulado' if I['puxa']<=f<I['carro'] else 'projeto demonstrativo • marca fictícia')
    g=ruido(H//1,W//1,.75,f)*.020;im=im+g[...,None]*(1-.55*np.clip(im.mean(2,keepdims=True),0,1))
    return np.clip(im*255+.5,0,255).astype('uint8')
def espelho(im,k,s=-1):
    """ESPELHO. na fita não: letra cheia + reflexo dela no capô"""
    if k<0:return im
    t=168;y=560;sp=texto('ESPELHO.',t);
    while larg('ESPELHO.',t)>930:t-=2
    sp=texto('ESPELHO.',t);im=palavra(im,'ESPELHO.',t,72,y,k,None if s<0 else k-s)
    q=sai((k-3)/10.)*(1 if s<0 else 1-cl((s+1)/5))
    if q<=0:return im
    r=sp[::-1].copy();h=r.shape[0];b=h-t*ASC;yy=np.arange(h,dtype='f4');r*=np.clip(1-(yy-b)/(t*1.5),0,1)[:,None,None]**1.4*(yy>=b-2)[:,None,None]
    X,Yy=np.meshgrid(np.arange(r.shape[1],dtype='f4'),yy);r=cv2.remap(r,X+5*np.sin(Yy*.055+k*.25),Yy,1);r=G(r,1.6);w=r.shape[1]
    Mx=cv2.getPerspectiveTransform(np.float32([[60,b],[w-60,b],[w-60,h],[60,h]]),np.float32([[72,y+14],[72+w/2-60,y+14],[72+w/2-60+70,y+14+(h-b)*.62],[72-60,y+14+(h-b)*.62]]));return poe(im,r,Mx,.55*q)
if __name__=='__main__':
    a=[x for x in sys.argv[2:]];d=sys.argv[1];os.makedirs(d,exist_ok=True)
    qs=[int(x) for x in a] if a and a[0]!='p' else list(range(int(a[1]),N,int(a[2])))
    for f in qs:
        o=f'{d}/{f:04d}.jpg'
        if os.path.exists(o) and a[0]=='p':continue
        cv2.imwrite(o,quadro(f),[1,97])
