# comercial: mesa creme, sol de janela com folhas, camisetas que chegam e trocam com o vento, no tempo da musica
import cv2,numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30;B=60/130;D=6*B;DUR=16.9;N=int(DUR*FPS)
bt=lambda n:D+n*B
S0=.285;T={}
def tex(k,l):
    q=(k,l)
    if q not in T:T[q]=np.load(('t_','t2_','t4_','t8_')[l]+k+'.npy',mmap_mode='r')
    return np.asarray(T[q])
for k in('jd','nk','di','ad','hb','ve'):
    if not os.path.exists('t8_'+k+'.npy'):np.save('t8_'+k+'.npy',cv2.resize(np.load('t4_'+k+'.npy'),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
# ---------- mesa e folhas (texturas grandes, com repeticao espelhada)
def base():
    if os.path.exists('mesa.npy'):return
    r=np.random.RandomState(5);n=2048
    def ru(s):c=max(4,int(round(n/s)));q=np.pad(r.normal(0,1,(c,c)).astype('f4'),3,mode='wrap');e=n/c;q=cv2.resize(q,None,fx=e,fy=e,interpolation=2);o=int(round(3*e));q=q[o:o+n,o:o+n];return q/q.std()
    m=ru(1.5)*.006+ru(5)*.007+ru(22)*.006+ru(90)*.009+ru(380)*.013;np.save('mesa.npy',m.astype('f4'))
    G=2400;S=np.zeros((G,G),'f4')
    def palma(x,y,ang,comp,lado):
        P=[];a=ang
        for k in range(60):P.append((x,y,a));x+=np.cos(a)*comp/60;y+=np.sin(a)*comp/60;a+=.009*lado
        for k in range(5,60,3):
            for sg in(-1,1):
                px,py,pa=P[k];l=comp*.34*np.sin(np.pi*(k/60)**.75)+comp*.05;b=pa+sg*(1.05-.55*k/60)+r.uniform(-.06,.06);w=comp*.0135;t=np.linspace(0,1,9);cx=px+np.cos(b)*l*t;cy=py+np.sin(b)*l*t+l*.10*t**2;q=np.stack([-np.sin(b)*np.ones(9),np.cos(b)*np.ones(9)],1)*(w*np.sin(np.pi*np.clip(t*.92+.06,0,1))**.8)[:,None];c=np.stack([cx,cy],1);cv2.fillPoly(S,[np.int32(np.vstack([c+q,(c-q)[::-1]])*16)],1.,cv2.LINE_AA,4)
        cv2.polylines(S,[np.int32([(p[0],p[1]) for p in P])],False,1.,int(comp*.008)+1,cv2.LINE_AA)
    for a in((1890,340,2.35,1000,-1),(1980,1040,2.95,760,-1),(300,2300,-.9,900,1),(2300,2250,-2.5,820,-1),(150,250,.5,700,1)):palma(*a)
    np.save('folha.npy',np.stack([cv2.GaussianBlur(S,(0,0),7),cv2.GaussianBlur(S,(0,0),17)],-1).astype('f4'))
base();ME=np.load('mesa.npy');FO=np.load('folha.npy')
MR=cv2.BORDER_WRAP
def suave(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def quint(x):x=np.clip(x,0,1);return np.where(x<.5,16*x**5,1-(-2*x+2)**5/2)
def freia(x,p=4):return 1-(1-np.clip(x,0,1))**p
def acel(x,p=3):return np.clip(x,0,1)**p
# ---------- letras: tinta na mesa
FT={'s':'fo/cormorant-garamond-latin-500-normal.ttf','m':'fo/allura-latin-400-normal.ttf','j':'fo/jost-latin-400-normal.ttf'}
MAR=np.float32([30,38,58]);COB=np.float32([58,94,164])
def letra(itens,w,h,f):   # w,h em unidades da mesa; f = pontos por unidade -> camadas (marrom, cobre)
    o=[]
    for cor in(0,1):
        m=Image.new('L',(int(w*f),int(h*f)),0);d=ImageDraw.Draw(m)
        for t,fo,tam,x,y,c,sp in itens:
            if c!=cor:continue
            ft=ImageFont.truetype(FT[fo],int(round(tam*f)))
            if sp:
                L=sum(ft.getlength(ch)+sp*f for ch in t)-sp*f;xx=x*f-L/2
                for ch in t:d.text((xx,y*f),ch,255,font=ft,anchor='ls');xx+=ft.getlength(ch)+sp*f
            else:d.text((x*f,y*f),t,255,font=ft,anchor='ms')
        o.append(np.asarray(m,'f4')/255)
    return np.stack(o,-1)
z1=3.0
L1=letra([('Elegância também veste','s',31.5,180,45,0,0),('camiseta','m',92,180,118,1,0)],360,150,5)   # centro x=0, topo y=-640
zf=.40
L2=letra([('Qual é a sua?','m',455,1230,765,1,0),('Chama no direct  •  @perfil_da_loja','j',94,1250,3838,0,1)],2500,4000,.62);LG=np.load('logo.npy');LW=1720.;LH=LW*LG.shape[0]/LG.shape[1];LY=535.
# ---------- camera por batida: (batida, x, y, zoom, giro, inclinacao) com tipo de curva ate chegar
A,Bx,Cx,Fx=0,1650,3300,7000
CAM=[(-6,A-14,-300,3.25,-.085,.09,'i'),(-4.7,A+4,-398,z1,-.055,.05,'q'),(-1.2,A+2,-412,z1*.955,-.035,.04,'l'),
 (0,A,10,1.10,0,0,'q'),(3.2,A,6,1.02,.018,.01,'l'),(4,A,4,1.10,0,0,'q'),(5.6,A,0,1.06,-.012,.0,'l'),(6.35,A+2,-190,2.05,.05,.07,'q'),(7.4,A+14,-172,1.95,.04,.06,'l'),
 (8.15,Bx-34,-165,2.75,-.12,.13,'q'),(9.7,Bx+26,-105,2.45,-.07,.10,'l'),(10.4,Bx,8,1.10,0,0,'q'),(12.6,Bx,5,1.05,.015,.01,'l'),(13.5,Bx+120,-185,1.72,.05,.06,'q'),(15.3,Bx+98,-165,1.62,.03,.04,'l'),
 (16.1,Cx,4,1.10,0,0,'q'),(16.9,Cx,0,1.07,-.01,0,'l'),(17.7,Cx-26,-255,2.75,.06,.12,'q'),(19.1,Cx+30,-250,2.6,.04,.10,'l'),
 (20,Fx+22,318,.405,0,0,'q'),(24,Fx+22,330,.386,0,0,'l'),(31,Fx+22,330,.379,0,0,'l')]
def cam(t):
    n=(t-D)/B
    for i in range(1,len(CAM)):
        a,b=CAM[i-1],CAM[i]
        if n<=b[0]:
            u=np.clip((n-a[0])/(b[0]-a[0]),0,1)
            if b[6]=='q':
                # segura, dispara e chega freando no tempo
                g=float(quint(u*.98+.02)) if b[0]-a[0]>.75 else float(freia(suave(u),1.6))
            else:g=float(u)
            z=np.exp(np.log(a[3])*(1-g)+np.log(b[3])*g);k=g if abs(a[3]-b[3])<1e-6 else (1/a[3]-1/z)/(1/a[3]-1/b[3])
            if b[6]=='l':k=g
            return [a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k,z,a[4]+(b[4]-a[4])*g,a[5]+(b[5]-a[5])*g]
    return list(CAM[-1][1:6])
yy,xx=np.mgrid[0:H,0:W].astype('f4')
SOL=(.50,-.62,.60)
def vento(t):   # rajadas: folhas balancam mais quando a cena troca
    v=.35
    for n in(0,2,8,12,20):v+=.9*np.exp(-((t-bt(n)-.05)/.32)**2)
    return v
FASE=np.cumsum([0]+[vento(i/240)/240 for i in range(int(DUR*240)+600)])
def luz(X,Y,t,cx):   # sol na mesa: janela + folhas; X,Y em unidades
    f=float(np.interp(t+1,np.arange(len(FASE))/240,FASE));dx=26*np.sin(f*3.1)+14*np.sin(f*7.3+1);dy=16*np.sin(f*2.3+.6)
    if cx>5000:X,Y=(X-Fx)*.50+20,Y*.50
    elif cx>(Bx+Cx)/2:X=X-Cx+6000
    elif cx>Bx/2:X=X-Bx+3000
    u=((X+540)*.80+(Y+960)*.60)/1000

    gx=(X+540+660+dx+9*np.sin(Y/240+f*4)).astype('f4');gy=(Y+960+300+dy+7*np.sin(X/210+f*3.4)).astype('f4')
    s=cv2.remap(FO,gx,gy,1,borderMode=cv2.BORDER_REFLECT);k=np.clip((Y+960)/1900,0,1);s=s[...,0]*(1-k)+s[...,1]*k
    fx=lambda c,w,e:1/(1+np.exp(-(w-np.abs(((u-c+1.5)%2.4)-1.5))/e));j=np.maximum(fx(.62+dx/2600,.43,.022),fx(1.40+dx/2600,.25,.030))
    return j*(1-.80*np.clip(s,0,1))
def amostra(k,u,v,z):   # u,v em unidades a partir do centro da peca
    e=S0;px=1/(z*e);l=0 if px<1.6 else 1 if px<3.2 else 2 if px<6.4 else 3;t=tex(k,l);f=1/(e*2**l);h,w=t.shape[:2]
    c=cv2.remap(t,(u*f+w/2).astype('f4'),(v*f+h/2).astype('f4'),cv2.INTER_CUBIC if l==0 and px<1 else 1,borderMode=0).astype('f4');return c[...,:3],c[...,3]/255
def meio(f,*a):   # calcula em 1/4 e amplia (campos suaves)
    return f
def malha(n=1024):   # trama fina de malha, repetivel
    r=np.random.RandomState(5);y,x=np.mgrid[:n,:n].astype('f4');b=lambda sx,sy:(lambda q:q/q.std())(np.real(np.fft.ifft2(np.fft.fft2(r.normal(0,1,(n,n)))*np.exp(-2*np.pi**2*((np.fft.fftfreq(n)[None]*sx)**2+(np.fft.fftfreq(n)[:,None]*sy)**2)))))
    c=np.sin(2*np.pi*x*(n//8)/n)*np.sin(2*np.pi*y*(n//8)/n+np.sin(2*np.pi*x*(n//8)/n));return (.45*c+.55*b(1.1,3.2)+.40*b(3.5,1.1)+.12*b(14,5)).astype('f4')
TR=malha()
class Peca:
    def __init__(s,k,x,y,ini,fim=1e9,esc=1.,modo='ja',troca=None,rot=0.,hit=None,de=(0,0,0)):
        s.k,s.x,s.y,s.ini,s.fim,s.e,s.modo,s.troca,s.rot,s.hit,s.de=k,x,y,ini,fim,esc,modo,troca or [],rot,hit,de
    def estado(s,t):
        x,y,r,l,am=s.x,s.y,s.rot,0.,0.
        if s.modo=='cai':
            dv=.50;u=(t-(s.hit-dv))/dv
            if u<1:g=.55*u+.45*acel(u,2.0);l=760*(1-g);x+=s.de[0]*(1-g);y+=s.de[1]*(1-g);r+=s.de[2]*(1-g);am=46*(1-.35*u)
        return x,y,r,l,am
    def altura(s,U,V,t):   # ondas do tecido (unidades), em coordenadas da peca
        h=np.zeros_like(U);x,y,r,l,am=s.estado(t)
        if am:h+=am*(np.sin(V*.0098+U*.0042-t*15)+.38*np.sin(U*.015-V*.004+t*11))
        if s.modo=='cai' and t>=s.hit:
            q=t-s.hit;R=np.sqrt(U*U+V*V);a=24*np.exp(-q*4.6);h+=a*np.sin(V*.0105+U*.0045-q*15)*np.clip(R/260,.25,1.2)+a*.42*np.sin(U*.017-V*.005+q*11)*np.clip(R/260,.2,1.1)
        for tt,dr in s.eventos():
            sf=(U*dr[0]+V*dr[1])/s.e;fr=-760+1520*float(suave((t-tt+.30)/.60))
            if abs(t-tt)<.75:env=np.exp(-((sf-fr)/170)**2)*np.sin(np.pi*np.clip((t-tt+.36)/.9,0,1));h+=30*env*np.cos((sf-fr)*.022)
        if s.modo=='ja' and s.k in SOPRO:
            q=t-SOPRO[s.k]
            if -.12<q<1.4:a=17*np.exp(-max(q,0)*3.6)*float(suave((q+.12)/.14));h+=a*np.sin(V*.0105+U*.005-q*14)+a*.35*np.sin(U*.016-q*9)
        h+=1.6*np.sin(U*.011+V*.006-t*2.1)   # nunca parado
        return h+l
    def eventos(s):return [(a,b) for a,b,_ in s.troca]
    def cor(s,U,V,t,z):
        k=s.k;c=None
        for tt,dr,nv in s.troca:
            if t>tt+.36:k=nv;continue
            if t>tt-.36:
                sf=(U*dr[0]+V*dr[1])/s.e;fr=-760+1520*float(suave((t-tt+.30)/.60));o=34*np.sin((U*dr[1]-V*dr[0])*.0085/s.e+1)+9*np.sin((U*dr[1]-V*dr[0])*.023/s.e);m=suave((fr-sf+o)/170+.5).astype('f4')
                c1,a1=amostra(k,U/s.e,V/s.e,z*s.e);c2,a2=amostra(nv,U/s.e,V/s.e,z*s.e);a=a1*(1-m)+a2*m;c=(c1*(a1*(1-m))[...,None]+c2*(a2*m)[...,None])/np.maximum(a,1e-3)[...,None];return c,a
        return amostra(k,U/s.e,V/s.e,z*s.e)
def faixa(X,Y,t,P):   # sombra que passa com o vento na hora da troca
    f=1.
    for p in P:
        for tt,dr,_ in p.troca:
            if abs(t-tt)<.45:
                sf=((X-p.x)*dr[0]+(Y-p.y)*dr[1])/p.e;fr=-760+1520*float(suave((t-tt+.30)/.60));q=((X-p.x)*dr[1]-(Y-p.y)*dr[0])/p.e;o=34*np.sin(q*.0085+1)+22*np.sin(q*.05)+12*np.sin(q*.11);f=f*(1-.92*np.exp(-np.abs((sf-fr+o)/125)**3))
    return f
SOPRO=dict(jd=bt(0),ad=bt(8.1));d1=(.84,.54);d2=(-.80,.60)
def lista():
    P=[Peca('jd',A,0,-9,bt(4)+.45,troca=[(bt(2),d1,'nk')]),Peca('ve',A,0,bt(4)-.5,bt(7.99),modo='cai',hit=bt(4),de=(620,-1500,.50)),
       Peca('ad',Bx,0,bt(7),bt(15.99),troca=[(bt(12),d2,'di')]),Peca('hb',Cx,0,bt(14),bt(19.99),modo='cai',hit=bt(16),de=(-620,-1500,-.50))]
    for (k,i,j),n in zip([('jd',-1,0),('ve',0,0),('nk',1,0),('ad',-1,1),('hb',0,1),('di',1,1)],(20,20.5,21,22,22.5,23)):
        P.append(Peca(k,Fx+i*858,-705+j*838,bt(n)-.5,esc=.935,modo='cai',hit=bt(n),de=(i*1200+200,-2300 if j==0 else 2700,i*.4+.25)))
    return P
PE=lista()
AMB=np.float32([.745,.755,.785]);DI=np.float32([.965,1.02,1.085]);CREME=np.float32([219,226,239])
def quadro(t,rapido=1):
    PE[0].e=1-.09*float(suave((t-bt(4)-.02)/.22))   # a de baixo recolhe, escondida pela que caiu
    cx,cy,z,ro,ti=cam(t);w,h=W//rapido,H//rapido;sx=(xx[:h,:w]*rapido-540)/z;sy=(yy[:h,:w]*rapido-960)/z;d=1/(1+ti*(960-yy[:h,:w]*rapido)/960*-1*-1);d=1/(1-ti*(yy[:h,:w]*rapido-960)/960)
    d=d.astype('f4');sx,sy=sx*d,sy*d;co,se=np.cos(ro),np.sin(ro);X=(sx*co-sy*se+cx).astype('f4');Y=(sx*se+sy*co+cy).astype('f4');zz=z/rapido
    V=(luz(X,Y,t,cx)*faixa(X,Y,t,[p for p in PE if p.ini<=t<p.fim])).astype('f4');C=CREME*(1+cv2.remap(ME,X*.9,Y*.9,1,borderMode=MR))[...,None]
    # letra na mesa
    if cx<A+900 and t<bt(.6):
        m=cv2.remap(L1,((X-A+180)*5),((Y+652)*5),1,borderMode=0);e1=suave((t+.22)/.55);y1=(X-A+165)/330;r0=np.clip((e1*1.5-y1)/.35,0,1)*m[...,0];g=(X-A+165)/330;p=float(np.clip((t-.38)/.85,0,1));p=p*.55+.45*float(suave(p));r1=np.clip((p*1.06-g)/.02,0,1)*m[...,1];s=1-float(suave((t-bt(-.9))/(.8*B)));r0,r1=r0*s,r1*s
        C=C*(1-r0[...,None])+MAR*r0[...,None];C=C*(1-r1[...,None])+COB*r1[...,None]
    if t>bt(19.5):
        m=cv2.remap(L2,((X-Fx+1250)*.62),((Y+2080)*.62),1,borderMode=0);u=(X-Fx+1250)/2500
        topo=(Y<-1150);p=float(np.clip((t-bt(23.4))/.75,0,1));p=p*.5+.5*float(suave(p));r1=m[...,1]*topo*np.clip((p*1.14-.09-(u-.10)/.80)/.03,0,1)
        q=lambda n,dt=.40:float(suave((t-bt(n))/dt));linha=q(24.4);rv=np.clip((linha*1.5-np.abs(u-.5)*2)/.4,0,1);r0=m[...,0]*rv;r1=r1+m[...,1]*(~topo)*rv
        if t>bt(23.3):
            e=LG.shape[1]/LW;l=cv2.remap(LG,((X-Fx+LW/2)*e),((Y-LY)*e),cv2.INTER_AREA if 0 else 1,borderMode=cv2.BORDER_CONSTANT,borderValue=(1,1,1));k=q(23.5,.6);rl=np.clip((k*1.5-np.abs(X-Fx)/(LW/2))/.4,0,1)[...,None];C=C*(1+(l-1)*rl)
        C=C*(1-r0[...,None])+MAR*r0[...,None];C=C*(1-r1[...,None])+COB*r1[...,None]
    AO=np.ones_like(X);ND=np.ones_like(X);NZ=np.ones_like(X);ES=np.zeros_like(X);PM=np.zeros_like(X)
    for p in PE:
        if not p.ini<=t<p.fim:continue
        px,py,pr,l,am=p.estado(t);meia=(620*p.e+l*1.3+90)
        if abs(px-cx)>540/z*1.35+meia or abs(py-cy)>960/z*1.35+meia:continue
        cr,sr=np.cos(pr),np.sin(pr);loc=lambda Xa,Ya:((Xa-px)*cr+(Ya-py)*sr,-(Xa-px)*sr+(Ya-py)*cr)
        # altura e inclinacao em 1/4
        q=4 if rapido==1 else 2;Xq=cv2.resize(X,(w//q,h//q),interpolation=1);Yq=cv2.resize(Y,(w//q,h//q),interpolation=1);DC=1900
        U,Vv=loc(Xq,Yq);hh=p.altura(U,Vv,t).astype('f4');pa=1-np.clip(hh,-60,900)/DC;U2,V2=loc(cx+(Xq-cx)*pa,cy+(Yq-cy)*pa);hh=p.altura(U2,V2,t).astype('f4');pa=1-np.clip(hh,-60,900)/DC
        un=q*rapido/z;gy_,gx_=np.gradient(hh);gx_,gy_=gx_/un,gy_/un   # inclinacao na tela ~ mesa (giro pequeno)
        up=lambda a:cv2.resize(a.astype('f4'),(w,h),interpolation=1);Pa=up(pa);gx,gy=up(gx_),up(gy_);Xs=cx+(X-cx)*Pa;Ys=cy+(Y-cy)*Pa;u,v=loc(Xs,Ys);u,v=u+gx*9,v+gy*9
        cc,al=p.cor(u,v,t,zz*(1+l/DC))
        fo=float(np.clip((zz*(1+l/DC)-.75)/.55,0,1))
        if fo>0:cc=cc*(1+.026*fo*cv2.remap(TR,((u*2.6)%1024).astype('f4'),((v*2.6)%1024).astype('f4'),1,borderMode=MR))[...,None]
        # sombra no que esta embaixo: contato e sol
        hs=l+9+float(np.clip(am,0,40))*.3;uu,vv=loc(Xq+SOL[0]/SOL[2]*hs,Yq+SOL[1]/SOL[2]*hs);_,as_=p.cor(uu,vv,t,z/(q*rapido)*.9);as_=cv2.GaussianBlur(as_,(0,0),max(.6,(2.2+hs*.10)*z/(q*rapido)))
        uu,vv=loc(Xq,Yq);_,ac=p.cor(uu,vv,t,z/(q*rapido)*.9);con=np.exp(-l/60);b1=cv2.GaussianBlur(ac,(0,0),max(.6,5*z/(q*rapido)));b2=cv2.GaussianBlur(ac,(0,0),max(.8,22*z/(q*rapido)))
        nasce=float(suave((t-p.ini)/.24)) if p.modo=='cai' else 1.
        V*=1-.90*nasce*up(as_);AO*=(1-.34*up(b1)*con)*(1-(.12+.14*con)*up(b2))
        no=np.sqrt(1+gx*gx+gy*gy);nd=np.clip((-gx*SOL[0]-gy*SOL[1]+SOL[2])/no/SOL[2],.25,1.75);nz=np.clip(1-.5*(gx*gx+gy*gy)-.25*gy,.6,1.2)
        X2,Y2=X+SOL[0]/SOL[2]*(l+6),Y+SOL[1]/SOL[2]*(l+6);Vp=V if l<1 else luz(X2,Y2,t,cx).astype('f4')
        if l<1:Vp=(luz(X,Y,t,cx)*faixa(X,Y,t,[p])).astype('f4')
        a=al;ia=1-a;C=C*ia[...,None]+cc*a[...,None];V=V*ia+Vp*a;ND=ND*ia+nd*a;NZ=NZ*ia+nz*a;AO=AO*ia+a;PM=PM*ia+a;ES=ES*ia+np.clip((112-cc.mean(2))/50,0,1)*a
    PM=PM[...,None];V=V[...,None];lu=AMB*(AO*NZ)[...,None]*(1-V)+(DI*(.42*AO*NZ+.58*ND)[...,None])*V;lu=lu*(1-.62*PM)+lu.mean(2,keepdims=True)*.62*PM;o=C*lu
    # tecido escuro: recebe mais luz e um brilho leve nas dobras
    e=ES[...,None];o=o*(1+.17*V*e)+e*V*np.float32([4.5,5,6])*np.clip(ND,.4,1.7)[...,None]+e*np.clip(ND-1,0,1)[...,None]*V*np.float32([20,22,25])
    o=o-np.maximum(o-248,0)*.8
    return o
def velocidade(t):
    a,b=cam(t-.008),cam(t+.008);v=(abs(a[0]-b[0])+abs(a[1]-b[1]))*b[2]+abs(np.log(a[2]/b[2]))*900+abs(a[3]-b[3])*900
    for p in PE:
        if p.modo=='cai' and p.hit-.46<t<p.hit+.02:v=max(v,34*b[2]**.5)
    return v
def final(i,rapido=1):
    t=i/FPS;v=velocidade(t);n=int(np.clip(round(v/2.0),1,40));o=0
    for j in range(n):o=o+quadro(t+((j+.5)/n-.5)*.5/FPS if n>1 else t,rapido)
    o=o/n;g=np.random.RandomState(i).normal(0,1,o.shape[:2]).astype('f4');return (o+(cv2.GaussianBlur(g,(0,0),.7)*2.0)[...,None]).clip(0,255).astype('u1')
if __name__=='__main__':
    m=sys.argv[1]
    if m=='p':
        L=[float(x) for x in sys.argv[3:]];cv2.imwrite(sys.argv[2],np.hstack([final(int(round((x if x<100 else x-100)*FPS)),2) for x in L]))
    if m=='u':
        for x in sys.argv[2:]:cv2.imwrite(f'u_{x}.png',final(int(round(float(x)*FPS))))
    if m=='v':   # todos os quadros, dividido: i de n
        a,n,ra=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);os.makedirs('q%d'%ra,exist_ok=True)
        for i in range(a+(int(sys.argv[5]) if len(sys.argv)>5 else 0),N,n):
            f='q%d/%04d.%s'%(ra,i,'jpg');cv2.imwrite(f,final(i,ra),[1,97 if ra==1 else 90])
