# 2B oficina: letreiros, fundos e transições por cima (e por trás) do 3D
import sys,os,json,math;from base import *;import base
hx=lambda h:np.float32([int(h[i:i+2],16) for i in(5,3,1)])/255
GRA,CRE,LAR,CRE2,LAR2,GRA2=map(hx,('#16181D','#EFEBE3','#FF4A1C','#DDD5C7','#E23A0F','#23262D'))
B=16;N=512;CO=(0,80,144,240,336,416,512);FU=(GRA,CRE,CRE,LAR,GRA,LAR)
T=dict(w=900,wd=70);ASC=2.496                                        # Archivo Black condensada: cartaz de oficina
PA=sys.argv[1] if len(sys.argv)>1 else 'r'
@functools.lru_cache(None)
def tx(t,s,c='#F5F5F0',cont=0,w=900,wd=70,arq='arq'):
    b=texto(t,s,w,wd,arq,'b',cont);o=b.copy();k=hx(c);a=b[...,3:];o[...,:3]=a*k;return o
def lg(t,s,**k):return tx(t,s,**k).shape[1]/2-60
def linha(im,t,s,x,y,k,fim=None,c='#F5F5F0',al='e',dur=9,**kw):
    """linha de título: sobe de dentro de uma fresta, passa um pouco do ponto e assenta; sai subindo"""
    if k<=0 or (fim is not None and k>=fim+6):return im
    sp=tx(t,s,c,**kw);h,w=sp.shape[:2];q=1-(1-sai(k/dur))*(1);dy=(1-q)*s*2.1
    if fim is not None and k>fim:dy=-ent((k-fim)/6)*s*2.1
    d=int(round(dy));z=np.zeros_like(sp);y0=int(s*(ASC-2.0));y1=int(s*(ASC+.5))
    if abs(d)<h:
        if d>=0:z[d:]=sp[:h-d]
        else:z[:d]=sp[-d:]
    z[:max(0,y0)]=0;z[y1:]=0;ax=60 if al=='e' else w/2
    return poe(im,z,mat(x,y,.5,0,ax,s*ASC))
def pilula(im,t,s,x,y,k,cf=GRA,ct='#F5F5F0',al='e',px=30,py=20,fim=None,w=800,wd=100,arq='arq'):
    """etiqueta: abre do lado para fora"""
    if k<=0 or (fim is not None and k>=fim+5):return im
    sp=tx(t,s,ct,w=w,wd=wd,arq=arq);L=sp.shape[1]/2-60+2*px;A=s*.72+2*py;q=mola(k/16.,2.1,6)
    if fim is not None and k>fim:q=1-ent((k-fim)/5)
    q=max(q,.001);x0=x if al=='e' else x-L/2 if al=='c' else x-L
    p=Image.new('L',(int(L*2),int(A*2)),0);ImageDraw.Draw(p).rounded_rectangle((0,0,L*2-1,A*2-1),int(A*.32)*2,fill=255);a=np.float32(p)/255;b=np.dstack([a*cf[0],a*cf[1],a*cf[2],a]);yy=int(A+s*.72-s*ASC);z=np.zeros((b.shape[0]+800,b.shape[1]+400,4),'f4');z[400+yy:400+yy+sp.shape[0],200+px*2-60:200+px*2-60+sp.shape[1]]=sp;z=z[400:400+b.shape[0],200:200+b.shape[1]];b=b*(1-z[...,3:])+z
    ax=0 if al=='e' else L if al=='c' else L*2
    xx=x if al!='c' else x;return poe(im,b,mat(xx,y,.5*(.6+.4*q),0,ax,A,ex=.5*q),cl(k/2))
def fundo(cor_,cx=540,cy=1000):
    Y,X=np.mgrid[:H,:W].astype('f4');d=np.hypot((X-cx)/900,(Y-cy)/1150);l=1.07-.20*np.clip(d,0,1.4)**1.6;return cor_[None,None]*l[...,None]
_f={}
def fun(c):
    k=tuple(c)
    if k not in _f:_f[k]=np.clip(fundo(c),0,1)
    return _f[k].copy()
@functools.lru_cache(None)
def cabe(t,L=1000):return int(300*L/lg(t,300))
def circulo(im,cor_,cx,cy,r,mole=0):
    if r<=0:return im
    Y,X=np.ogrid[:H,:W];a=np.clip(r-np.sqrt((X-cx)**2.+(Y-cy)**2.)+.5,0,1).astype('f4')[...,None];return im*(1-a)+(fun(cor_) if not isinstance(cor_,tuple) else np.float32(cor_))*a
def peca(f):
    a=cv2.imread(f'{PA}/{f:04d}.png',-1);J=json.load(open(f'{PA}/{f:04d}.json'));a=np.float32(a)/255;a[...,:3]*=a[...,3:]
    al=a[...,3];pa=((al>.02)&(al<.98)).astype('f4');w=np.clip((G(pa,3*a.shape[1]/720)-.42)/.3,0,1);w=G(w,2)[...,None]   # só onde há borrão de movimento: tira o granulado
    s=a.shape[1]/720;a=a*(1-w)+G(a,2.3*s)*w
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);b=a+(a-G(a,1.3))*.75*(1-cv2.resize(w,(W,H))[...,None]);b[...,3]=np.clip(a[...,3],0,1);b[...,:3]=np.clip(b[...,:3],0,1)*(b[...,3:]>0);return np.float32(b),J
def bota(im,a,som=.42,dx=26,dy=44,s=30):
    if som:
        p=cv2.resize(a[...,3],(W//4,H//4),interpolation=3);p=cv2.warpAffine(G(p,s/4),np.float32([[1,0,dx/4],[0,1,dy/4]]),(W//4,H//4),borderMode=cv2.BORDER_REPLICATE);im=im*(1-som*cv2.resize(p,(W,H))[...,None])
    return im*(1-a[...,3:])+a[...,:3]
def ondas(im,cx,cy,f,forca,c):# arcos de som saindo dos dois lados da roda
    o=np.zeros((H,W),'f4')
    for i in range(4):
        u=((f*.055+i/4)%1.);r=395+u*330;e=int(22*(1-u)+4)
        for a0 in(-24,156):cv2.ellipse(o,(int(cx*8),int(cy*8)),(int(r*8),int(r*8*1.02)),0,a0,a0+48,float((1-u)**.7*cl(u*6)),e,cv2.LINE_AA,3)
    o=(o*forca)[...,None];return im*(1-o)+c*o
def faixa(im,t,s,y,x,c,cont=0,al=1.,tr=0,**k):
    sp=tx(t,s,c,cont,**k);return poe(im,sp,mat(x,y+tr,.5,0,60,s*ASC),al)
def linha_guia(im,x0,y0,x1,y1,q,c):
    if q<=0:return im
    o=np.zeros((H,W),'f4');xe=x0+(x1-x0)*q;ye=y0+(y1-y0)*q;cv2.line(o,(int(x0*8),int(y0*8)),(int(xe*8),int(ye*8)),1.,4,cv2.LINE_AA,3);cv2.circle(o,(int(x0*8),int(y0*8)),int(10*8*min(1,q*3)),1.,-1,cv2.LINE_AA,3);o=o[...,None];return im*(1-o)+c*o
def cota(im,x,y0,y1,q,c,e=7):# medida da massa: traço com batentes
    if q<=0:return im
    m=(y0+y1)/2;a,b=m+(y0-m)*q,m+(y1-m)*q;o=np.zeros((H,W),'f4');L=lambda p,r:cv2.line(o,(int(p[0]*8),int(p[1]*8)),(int(r[0]*8),int(r[1]*8)),1.,e,cv2.LINE_AA,3);L((x,a),(x,b));L((x-20,a),(x+20,a));L((x-20,b),(x+20,b));o=o[...,None];return im*(1-o)+c*o
AV={}
def aviso(im,claro):
    t='projeto demonstrativo • marca fictícia'
    if 0 not in AV:
        s=texto(t,34,700,arq='mon');w=s.shape[1]//2-60+56;p=Image.new('L',(w*2,124),0);ImageDraw.Draw(p).rounded_rectangle((0,0,w*2-1,123),62,fill=255);a=np.float32(p)/255*.86;b=np.dstack([a*GRA[0],a*GRA[1],a*GRA[2],a]);y0=int(62+34*.72-34*ASC);z=np.zeros((524,w*2+400,4),'f4');xx=200+(w*2-s.shape[1])//2;z[200+y0:200+y0+s.shape[0],xx:xx+s.shape[1]]=s;z=z[200:324,200:200+w*2]*.97;AV[0]=b*(1-z[...,3:])+z
    s=AV[0];return poe(im,s,mat(W/2,1461,.5,0,s.shape[1]/2,62))
_lg=None
def marca(im,k):
    global _lg
    if k<=0:return im
    if _lg is None:l=np.float32(cv2.imread('../pf/txt/logo-com-nome-fundo-escuro.png',-1))/255;l[...,:3]*=l[...,3:];_lg=l
    q=sai(k/12);e=62/_lg.shape[0];lw=_lg.shape[1]*e;s=texto('edição por',30,700,arq='mon');w=larg('edição por',30,w=700,arq='mon');x=W/2-(w+18+lw)/2;pw=int(w+18+lw+72)*2;p=Image.new('L',(pw,156),0);ImageDraw.Draw(p).rounded_rectangle((0,0,pw-1,155),78,fill=255);a=np.float32(p)/255*.95;im=poe(im,np.dstack([a*GRA[0],a*GRA[1],a*GRA[2],a]),mat(W/2,1364,.5,0,pw/2,78),q)
    im=poe(im,s,mat(x,1374,.5,0,60,30*ASC),q);return poe(im,_lg,mat(x+w+18,1364,e,0,0,_lg.shape[0]/2),q)
def simbolo(im,x,y,r,k,c1,c2):# porca sextavada com o "ponto certo" no meio
    if k<=0:return im
    q=max(.001,mola(k/16.));g=(1-q)*2.5;o=np.zeros((H,W),'f4');P=lambda R,a0=0:np.round(np.float32([[x+R*q*np.cos(g+a0+i*np.pi/3),y+R*q*np.sin(g+a0+i*np.pi/3)] for i in range(6)])*8).astype(int)
    cv2.fillPoly(o,[P(r)],1.,cv2.LINE_AA,3);im=im*(1-o[...,None])+c1*o[...,None];o[:]=0;cv2.circle(o,(int(x*8),int(y*8)),int(r*.40*q*8),1.,-1,cv2.LINE_AA,3);return im*(1-o[...,None])+c2*o[...,None]
def quadro(f):
    s=[i for i in range(6) if CO[i]<=f][-1];k=f-CO[s];a,J=peca(f);im=fun(FU[s]);dy=44*(sai(k/20) if s==0 else 1-io(k/24) if s==1 else 0)
    dx=0
    if s==2:dx=40*io(k/14)*(1-io((k-50)/14));dy=-64*io((k-54)/20)        # disco longe da etiqueta; pastilha acima do aviso
    if s==3 and k<7:u=(k+1)/8.;dy=-64*(1-(u*u*(3-2*u)*.35+.65*u**3))
    if abs(dy)>.3 or abs(dx)>.3:a=cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H));J={q:(v[0]+dx,v[1]+dy) for q,v in J.items()}
    if s==0:
        fr=io((k-28)/10)*(1-io((k-64)/5));r=np.random.default_rng(f)
        if fr>0:
            for i,(y,v) in enumerate(((905,7),(1155,-7),(1405,7))):
                tr=r.normal(0,1,2)*8*fr;im=faixa(im,'NHIIIIIIIIIIIIIIIIIIIC!',250,y,-260-60*i+v*(k-28)+tr[0],'#FF4A1C' if i==1 else '#3A2320',al=fr,tr=tr[1])
        cx,cy=J['roda_c'];im=ondas(im,cx,cy,k,fr*.9,BRANCO)
        if k>=71:u=(k-70)/10.;im=circulo(im,CRE,cx,cy,1500*ent(u)**.8+380*cl(u*3))
        im=bota(im,a,.55);e=70
        im=linha(im,'SEU CARRO',168,72,452,k+5,e-3);im=linha(im,'TÁ FALANDO',168,72,612,k-1,e-5);
        im=linha(im,'COM VOCÊ.',168,72,772,k-7,e-9,'#FF4A1C')
    elif s==1:
        for i,(y,v) in enumerate(((1010,-5),(1290,5))):im=faixa(im,'DIAGNÓSTICO • DIAGNÓSTICO • DIAGNÓSTICO',270,y,(-60 if i==0 else -900)+v*k,'#DDD5C7',al=sai(k/12))
        im=bota(im,a);g='#16181D'
        im=linha(im,'A GENTE',168,72,452,k-1,29,g);im=linha(im,'ESCUTA.',168,72,612,k-5,25,'#FF4A1C')
        im=linha(im,'E ABRE',168,72,452,k-34,29,'#FF4A1C');im=linha(im,'PRA OLHAR.',168,72,612,k-40,23,g)
    elif s==2:
        q=sai(k/16)*(1-ent((k-46)/10))
        if q>0:
            for i,(y,v) in enumerate(((560,6),(1000,-6),(1440,6))):im=faixa(im,'FREIO FREIO FREIO',430,y,(-520 if i%2 else -40)-v*k*-1 if i!=1 else -300-v*k*-1,'#DDD5C7',al=q)
        if k>=60:
            cx,cy=J['velha_f_c'];im=circulo(im,tuple(CRE2),cx,cy,330*mola((k-60)/16.))
            if k>=91:im=circulo(im,LAR,cx,cy,1500*ent((k-90)/5.))
        im=bota(im,a)
        for n,t,lado,ini in(('pinca','PINÇA',0,9),('velha_f','PASTILHA',0,13),('disco','DISCO',0,17),('cubo','CUBO',0,21)):
            u=k-ini;fim=49-ini
            if u<=0 or n+'_c' not in J:continue
            x,y=J[n+'_c'];ex=230 if lado==0 else 850;ox=dict(pinca=-110,velha_f=-95,disco=-255,cubo=-90)[n];qq=sai(u/7)*(1-cl((u-fim+2)/4));xl=72 if lado==0 else 1008
            im=linha_guia(im,x+ox,y,ex if lado else ex+30,y,qq,GRA);im=pilula(im,t,50,xl,y,u-3,al='e' if lado==0 else 'd',fim=fim-3,cf=LAR if n=='velha_f' else GRA)
        im=linha(im,'ACHAMOS',168,72,452,k-55,37,'#16181D');im=linha(im,'O BARULHO.',168,72,612,k-58,33,'#FF4A1C')
    elif s==3:
        im=faixa(im,'GASTA',cabe('GASTA'),905,40,'#E23A0F',al=cl((k-6)/3)*(1-ent((k-14)/8))) if 6<k<22 else im
        if k>=22:
            y1,y2=J['velha_f_c'][1],J.get('past_f_c',(0,1300))[1];im=faixa(im,'GASTA GASTA GASTA',300,y1+98,-120-3*k,'#E23A0F',al=sai((k-22)/10));im=faixa(im,'NOVA NOVA NOVA NOVA',300,y2+88,-500+3*k,'#E23A0F',al=sai((k-26)/10))
        im=bota(im,a,.40)
        im=linha(im,'OLHA A',150,72,398,k-24,None,dur=8);im=linha(im,'DIFERENÇA.',150,72+lg('OLHA A ',150)+34,398,k-28,None,'#16181D',dur=8) if 0 else linha(im,'DIFERENÇA.',150,72,540,k-28,None,'#16181D',dur=8)
        if k>=40:
            im=cota(im,92,J['velha_f_cima'][1],J['velha_f_baixo'][1],sai((k-40)/8),BRANCO);im=cota(im,92,J['past_f_cima'][1],J['past_f_baixo'][1],sai((k-46)/10),BRANCO)
        im=pilula(im,'GASTA',50,72,J['velha_f_c'][1]+112,k-34) if k>34 else im;im=pilula(im,'NOVA',50,72,J['past_f_c'][1]-150,k-40) if k>40 else im
        if k>36:im=frase_(im,'a gente te mostra a peça',540,962,k-36,60,'#16181D');im=frase_(im,'antes de trocar',540,1030,k-38,60,'#16181D')
        if k>=88:im=barras(im,(k-87)/8.,GRA)
    elif s==4:
        for t,i0,i1,y in(('CLAC!',16,24,1090),('CLAC!',24,35,1090),('TUM!',36,48,1090),('TRRRRRRR!',48,66,1090),):
            if i0<=k<i1:
                u=k-i0;z=1+.25*(1-sai((u+1)/5));tr=np.random.default_rng(f).normal(0,1,2)*(9 if t[1]=='R' else 5*math.exp(-u/3));sz=cabe(t);sp=tx(t,sz,'#FF4A1C' if t=='TUM!' else '#30343D');im=poe(im,sp,mat(540+tr[0],y+sz*.36+tr[1],.5*z,0,sp.shape[1]/2,sz*ASC),1-cl((u-(i1-i0)+3)/3))
        im=bota(im,a,.5)
        im=linha(im,'SÓ TROCA',142,72,452,k-25,45);im=linha(im,'O QUE PRECISA.',142,72,590,k-29,41,'#FF4A1C')
        if k>=70:cx,cy=J['roda_c'];im=circulo(im,LAR,cx,cy,1500*ent((k-69)/10.)**.85)
    else:
        for i,(y,v) in enumerate(((1090,4),(1390,-4))):im=faixa(im,'PONTO CERTO PONTO CERTO PONTO CERTO',300,y,-900+400*i+v*k*.6,'#EE4115',al=sai(k/14))
        im=bota(im,a,.45,20,36)
        t='OFICINA PONTO CERTO';x=72+34;im=simbolo(im,x-2,316,33,k-2,GRA,BRANCO);im=linha(im,t,52,x+48,334,k-3,None,'#16181D',wd=100)
        im=linha(im,'OUVIU UM',150,72,498,k-4);im=linha(im,'BARULHO?',150,72+0,636,k-7)
        if k>12:
            p=1+.035*math.sin(math.pi*cl((k-52)/9));im=botao(im,'MANDA O BARULHO NA DM',540,716+20,k-12,p)
        im=marca(im,k-26)
    im=aviso(im,0);g=ruido(H,W,.7,f)*.010;return np.clip((im+g[...,None])*255+.5,0,255).astype('uint8')
def frase_(im,t,x,y,k,s=50,c='#F5F5F0'):
    q=sai(k/8);sp=tx(t,s,c,w=800,arq='mon',wd=0);return poe(im,sp,mat(x,y+16*(1-q),.5,0,sp.shape[1]/2,s*ASC),q)
def barras(im,u,c):
    for i in range(6):
        q=io(cl(u*1.5-.08*i));q=1. if q>.985 else q;y0,y1=int(H/6*i),int(H/6*(i+1));w=int(W*q)
        if w<=0:continue
        b=fun(c)
        if i%2:im[y0:y1,W-w:]=b[y0:y1,W-w:]
        else:im[y0:y1,:w]=b[y0:y1,:w]
    return im
def botao(im,t,x,y,k,p):
    s=68;sp=tx(t,s,'#F5F5F0',wd=88);L=936;A=128;b=np.zeros((A*2+40,L*2+40,4),'f4');q=Image.new('L',(L*2,A*2),0);ImageDraw.Draw(q).rounded_rectangle((0,0,L*2-1,A*2-1),52,fill=255);a=np.float32(q)/255;b[20:20+A*2,20:20+L*2]=np.dstack([a*GRA[0],a*GRA[1],a*GRA[2],a]);yy=int(20+A+s*.72-s*ASC);xx=int(20+L-sp.shape[1]/2);z=np.zeros((b.shape[0]+800,b.shape[1]+800,4),'f4');z[400+yy:400+yy+sp.shape[0],400+xx:400+xx+sp.shape[1]]=sp;z=z[400:400+b.shape[0],400:400+b.shape[1]];b=b*(1-z[...,3:])+z
    e=.5*max(.01,mola(k/18.,2.1,6))*p;im=poe(im,sombra(b,22,.35,0),mat(x,y+14,e,0,b.shape[1]/2+60,b.shape[0]/2+60),cl(k/3));return poe(im,b,mat(x,y,e,0,b.shape[1]/2,b.shape[0]/2),cl(k/2))
if __name__=='__main__':
    d=sys.argv[2];a=sys.argv[3:];os.makedirs(d,exist_ok=True);qs=range(int(a[1]),N,int(a[2])) if a[0]=='p' else [int(x) for x in a]
    for f in qs:
        o=f'{d}/{f:04d}.jpg'
        if (os.path.exists(o) and a[0]=='p') or not os.path.exists(f'{PA}/{f:04d}.png'):continue
        cv2.imwrite(o,quadro(f),[1,97])
