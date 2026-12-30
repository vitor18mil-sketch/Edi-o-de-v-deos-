# malhas dos bichos: baleia, arraia, peixe. x = frente, y = esquerda, z = cima
import numpy as np
def ip(s,a,b):
    from scipy.interpolate import PchipInterpolator as P
    return P(a,b)(s)
def grade(ns,nt,fecha=True):
    i=np.arange(ns-1)[:,None];j=np.arange(nt if fecha else nt-1)[None];k=(j+1)%nt;a=i*nt+j;b=i*nt+k;c=(i+1)*nt+k;d=(i+1)*nt+j
    a,b,c,d=[np.broadcast_to(v,(ns-1,j.shape[1])).ravel() for v in(a,b,c,d)];return np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]).astype(np.int32)
S0=np.array([0,.012,.04,.09,.16,.23,.31,.40,.50,.60,.70,.80,.88,.94,1.])
TOP=np.array([-.0099,.008,.019,.031,.045,.058,.070,.077,.076,.067,.054,.039,.028,.021,.013])
BOT=-np.array([.010,.030,.052,.080,.106,.119,.121,.112,.095,.073,.052,.036,.027,.021,.013])
WID=np.array([.0002,.028,.050,.068,.079,.086,.090,.089,.081,.066,.047,.029,.018,.013,.013])
class Baleia:
    """comprimento 1; partes: 0 corpo, 1 nadadeira, 2 cauda, 3 dorsal"""
    def __init__(b,ns=620,nt=420):
        s=np.linspace(0,1,ns)**1.0;a=np.linspace(0,2*np.pi,nt,endpoint=False)      # a=0 topo, pi ventre
        S,A=np.meshgrid(s,a,indexing='ij');t,bo,w=ip(S,S0,TOP),ip(S,S0,BOT),ip(S,S0,WID);m=(t+bo)/2;h=(t-bo)/2
        ca,sa=np.cos(A),np.sin(A);e=.92;Y=w*np.sign(sa)*abs(sa)**e;Z=m+h*np.sign(ca)*abs(ca)**e
        q=np.pi-abs(np.where(A>np.pi,2*np.pi-A,A));q=np.where(A>np.pi,-q,q)          # angulo a partir do ventre, com sinal
        pl=np.clip((1.18-abs(q))/.18,0,1)*np.clip((S-.012)/.03,0,1)*np.clip((.56-S)/.12,0,1);g=np.cos(q*2*np.pi/ .105);gr=np.where(g<-.25,(g+.25)/.75,0)
        d=.0042*pl*gr
        r=np.random.default_rng(4);tub=np.zeros_like(S)                              # calombos da cabeca
        for i in range(46):
            si=r.uniform(.012,.17);ai=r.choice([0,.42,.75,1.02,1.25])*r.choice([-1,1])+r.normal(0,.05);da=(A-ai+np.pi)%(2*np.pi)-np.pi
            tub+=np.exp(-((S-si)**2+(da*ip(S,S0,WID))**2)/(2*.0030**2))
        d+=.0032*np.clip(tub,0,1)
        boc=.86*np.pi/2+.34*np.clip(S/.21,0,1)**2+.0;db=abs(q)-(np.pi-boc-.18);ml=np.exp(-(db/.042)**2)*np.clip((.215-S)/.012,0,1);d-=.0030*ml
        X=.5-S;R=np.sqrt(Y**2+(Z-m)**2)+1e-6;Y=Y*(1+d/R);Z=m+(Z-m)*(1+d/R)
        P=np.stack([X,Y,Z],-1).reshape(-1,3);at=np.stack([S,abs(q)/np.pi,pl*(-gr),ml],-1).reshape(-1,4)
        V=[P];F=[grade(ns,nt)[:,::-1]];AT=[at];PT=[np.zeros(len(P))];n=len(P)
        # nadadeiras peitorais
        nu,nv=260,90
        for lado in(1,-1):
            u=np.linspace(0,1,nu);v=np.linspace(0,2*np.pi,nv,endpoint=False);U,Vv=np.meshgrid(u,v,indexing='ij')
            c=ip(U,[0,.18,.28,.38,.50,.66,.82,.94,1],[.040,.042,.050,.066,.076,.068,.050,.028,.004]);le=.0042*(.75+.35*np.sin(U*31))*np.clip(np.cos(U*2*np.pi*8.5+.6*np.sin(U*9)),-.3,1)*np.clip((U-.34)/.12,0,1)*np.clip((1-U)/.1,0,1)
            sw=-.060*U-.075*U**2.2;xc=np.cos(Vv);th=.0125*(1-.72*U)*np.sin(Vv)*(1+.55*xc)*(1+1.5*np.exp(-(U/.33)**4)+1.2*np.exp(-((U-.22)/.07)**2))
            x=.200+sw+c*.5*xc+np.where(xc>0,le*xc,0);y=.300*U;z=th+.0*U
            P=np.stack([x,y,z],-1).reshape(-1,3);at=np.stack([U,xc,np.sin(Vv),0*U],-1).reshape(-1,4)
            V.append(np.stack([P[:,0],P[:,1]*lado,P[:,2]],1));F.append((grade(nu,nv) if lado>0 else grade(nu,nv)[:,::-1])+n);AT.append(at);PT.append(np.full(len(P),1.*lado));n+=len(P)
        # cauda
        for lado in(1,-1):
            u=np.linspace(0,1,220);U,Vv=np.meshgrid(u,v,indexing='ij')
            fr=ip(U,[0,.1,.3,.6,.85,1],[-.462,-.470,-.492,-.527,-.562,-.590]);tr=ip(U,[0,.05,.16,.35,.6,.85,1],[-.530,-.541,-.566,-.574,-.578,-.585,-.592]);tr-=.0011*(np.cos(U*37+.6)+.8*np.cos(U*83+1)+.5*np.cos(U*149)+.7*np.cos(U*15))*np.clip((U-.1)/.1,0,1)*np.clip((.95-U)/.1,0,1)
            xc=np.cos(Vv);x=(fr+tr)/2+(fr-tr)/2*xc;y=.176*U*(1-.0*U);z=.0098*(1-.85*U)*np.sin(Vv)*(1+.5*xc)
            P=np.stack([x,y,z],-1).reshape(-1,3);at=np.stack([U,xc,np.sin(Vv),0*U],-1).reshape(-1,4)
            V.append(np.stack([P[:,0],P[:,1]*lado,P[:,2]],1));F.append((grade(220,nv) if lado>0 else grade(220,nv)[:,::-1])+n);AT.append(at);PT.append(np.full(len(P),2.));n+=len(P)
        # dorsal
        u=np.linspace(0,1,60);U,Vv=np.meshgrid(u,v,indexing='ij');c=.085*(1-U)**.8+.004;xc=np.cos(Vv);x=-.135-.052*U**1.3+c*.5*xc;z=.048+.027*U;x=x+.012*np.exp(-U*9)*xc;y=(.0065*(1-.8*U)+.012*np.exp(-U*10))*np.sin(Vv)
        P=np.stack([x,y,z],-1).reshape(-1,3);V.append(P);F.append(grade(60,nv)[:,::-1]+n);AT.append(np.stack([U,xc,np.sin(Vv),0*U],-1).reshape(-1,4));PT.append(np.full(len(P),3.))
        b.V=np.concatenate(V).astype('f8');b.F=np.concatenate(F).astype(np.int32);b.A=np.concatenate(AT).astype('f4');b.T=np.concatenate(PT).astype('f4')
        for tp in np.unique(b.T):                       # todas as faces viradas para fora
            m=b.T==tp;f=b.F[m[b.F[:,0]]];v=b.V;n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);cc=(v[f[:,0]]+v[f[:,1]]+v[f[:,2]])/3
            if tp==0:ref=np.stack([cc[:,0],0*cc[:,0],ip(np.clip(.5-cc[:,0],0,1),S0,(TOP+BOT)/2)],1)
            elif tp==3:ref=np.stack([cc[:,0],0*cc[:,0],cc[:,2]],1)
            elif tp==2:ref=np.stack([cc[:,0],cc[:,1],0*cc[:,0]],1)
            else:ref=np.stack([cc[:,0],cc[:,1],0*cc[:,0]],1)
            s_=np.sum(np.einsum('ij,ij->i',n,cc-ref));
            if tp==2:
                for l in(1,-1):
                    q=cc[:,1]*l>0;
                    if np.sum(np.einsum('ij,ij->i',n[q],(cc-ref)[q]))<0:
                        ix=np.flatnonzero(m[b.F[:,0]])[q];b.F[ix]=b.F[ix][:,::-1]
            elif s_<0:ix=np.flatnonzero(m[b.F[:,0]]);b.F[ix]=b.F[ix][:,::-1]
        # posição de textura: nadadeira na pose neutra e dorsal colada no lombo, para a pele seguir sem emenda
        b.R=b.V.copy()
        for l in(1,-1):
            m=b.T==l;p=b.V[m];y=abs(p[:,1]);an=-.25;b.R[m]=np.stack([p[:,0],l*(.012+y*np.cos(an)),-.030+p[:,2]+y*np.sin(an)],1)
        m=b.T==3;b.R[m,2]=ip(np.clip(.5-b.V[m,0],0,1),S0,TOP)+.06*(b.V[m,2]-.06)
        # olho
        b.olho=np.array([.5-.232,0,0])
    def pose(b,fase,amp=1.,nad=0.,arco=0.,gira=0.,abre=0.):
        """fase: nado; nad: batida das nadadeiras; arco: curva vertical do corpo; gira: curva lateral"""
        P=b.V.copy();T=b.T
        for l in(1,-1):
            m=T==l;p=P[m];y=abs(p[:,1]);u=y/.30;root=np.array([.21,0,0]);ang=(-.42+abre+nad*.55)+ (nad*.40-.10)*u          # bate e verga
            bend=y*np.cos(ang);dz=y*np.sin(ang);tw=.35*nad*u;x=p[:,0]-.20;z=p[:,2];xz=x*np.cos(tw)-z*np.sin(tw);zz=x*np.sin(tw)+z*np.cos(tw)
            P[m]=np.stack([.20+xz,l*(.012+bend-zz*np.sin(ang)),-.030+dz+zz*np.cos(ang)],1)
        s=np.clip(.5-P[:,0],0,1.1);A=amp*(.004+.060*np.clip(s-.15,0,1)**1.7);k=4.6
        zc=A*np.sin(fase-k*s)+arco*(s-.35)**2;ds=1e-3;s2=s+ds;A2=amp*(.004+.060*np.clip(s2-.15,0,1)**1.7);dzds=(A2*np.sin(fase-k*s2)+arco*(s2-.35)**2-zc)/ds
        yc=gira*(s-.3)**2;dy=2*gira*(s-.3);th=np.arctan(-dzds);c,sn=np.cos(th),np.sin(th);cy,sy=np.cos(np.arctan(-dy)),np.sin(np.arctan(-dy))
        X=(.5-s)-np.clip(P[:,0]+0-(.5-s),-9,0)*0;ex=P[:,0]-(.5-s);z=P[:,2];x1=ex*c-z*sn;z1=ex*sn+z*c;y=P[:,1]
        return np.stack([.5-s+x1*cy-y*sy,yc+x1*sy+y*cy,zc+z1],1)
class Arraia:
    """envergadura 2 (y de -1 a 1)"""
    def __init__(b,nu=520,nv=200):
        y=np.linspace(-1,1,nu);v=np.linspace(0,2*np.pi,nv,endpoint=False);Y,Vv=np.meshgrid(y,v,indexing='ij');a=abs(Y)
        le=ip(a,[0,.10,.17,.30,.50,.75,.93,1],[.455,.455,.44,.385,.27,.055,-.145,-.235]);te=ip(a,[0,.06,.14,.30,.50,.75,.93,1],[-.46,-.45,-.39,-.285,-.215,-.195,-.215,-.240])
        t=ip(a,[0,.12,.25,.5,.8,1],[.105,.098,.060,.026,.010,.002]);xc=np.cos(Vv);sn=np.sin(Vv);x=(le+te)/2+(le-te)/2*xc;z=t*sn*(1+.35*xc)*np.where(sn>0,1.05,.62)
        P=np.stack([x,Y,z],-1).reshape(-1,3);V=[P];F=[grade(nu,nv)];A=[np.stack([a,xc,sn,0*a],-1).reshape(-1,4)];T=[np.full(len(P),10.)];n=len(P)
        for l in(1,-1):                                     # chifres da cabeca
            u=np.linspace(0,1,70);w=np.linspace(0,2*np.pi,40,endpoint=False);U,W=np.meshgrid(u,w,indexing='ij');c=.036*(1-.55*U)*np.sqrt(np.clip(1-U**6,0,1));x=.43+.20*U;y=l*(.150-.045*U**2)+l*c*np.cos(W)*.45;z=.0-.055*U**1.5+c*np.sin(W)*1.5
            P=np.stack([x,y,z],-1).reshape(-1,3);V.append(P);F.append((grade(70,40)[:,::-1] if l<0 else grade(70,40)[:,::-1])+n);A.append(np.stack([U*0+.1,0*U+.9,np.sin(W),0*U],-1).reshape(-1,4));T.append(np.full(len(P),11.));n+=len(P)
        u=np.linspace(0,1,160);w=np.linspace(0,2*np.pi,16,endpoint=False);U,W=np.meshgrid(u,w,indexing='ij');c=.014*(1-U)**.7+.0012;P=np.stack([-.44-.95*U,c*np.cos(W),.012+c*np.sin(W)],-1).reshape(-1,3)
        V.append(P);F.append(grade(160,16)[:,::-1]+n);A.append(np.stack([U,0*U-1,np.sin(W),0*U],-1).reshape(-1,4));T.append(np.full(len(P),12.))
        b.V=np.concatenate(V);b.F=np.concatenate(F).astype(np.int32);b.A=np.concatenate(A).astype('f4');b.T=np.concatenate(T).astype('f4')
        for tp in(10,11,12):
            for l in((1,-1) if tp==11 else (0,)):
                fi=np.flatnonzero((b.T[b.F[:,0]]==tp)&((b.V[b.F[:,0],1]*l>0) if l else True));f=b.F[fi];v=b.V;n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);cc=(v[f[:,0]]+v[f[:,1]]+v[f[:,2]])/3
                r_=np.stack([cc[:,0],cc[:,1],0*cc[:,0]],1) if tp==10 else(np.stack([cc[:,0],l*(.150-.045*np.clip((cc[:,0]-.43)/.2,0,1)**2),-.055*np.clip((cc[:,0]-.43)/.2,0,1)**1.5],1) if tp==11 else np.stack([cc[:,0],0*cc[:,0],0*cc[:,0]+.012],1))
                if np.sum(np.einsum('ij,ij->i',n,cc-r_))<0:b.F[fi]=f[:,::-1]
    def pose(b,f,amp=1.):
        P=b.V.copy();a=np.where(b.T==10,abs(P[:,1]),0);z=amp*.40*a**1.55*np.sin(f-1.25*a+.35*P[:,0])+amp*.07*a;P[:,1]*=1-.16*amp*a*abs(np.sin(f-1.0*a))
        P[:,2]+=z-.03*amp*np.sin(f);cau=np.clip(-.44-P[:,0],0,1);P[:,2]+=.10*cau*np.sin(f-3*cau-1);P[:,1]+=.05*cau*np.sin(f*1-2.2*cau);return P
def peixe(ns=9,n=8):
    """peixe de comprimento 1; ns fatias, n lados"""
    s=np.linspace(0,1,ns);x=.5-.88*s;h=ip(s,[0,.06,.2,.4,.6,.8,.93,1],[.004,.050,.106,.132,.112,.062,.030,.026]);w=ip(s,[0,.06,.2,.4,.6,.8,.93,1],[.003,.026,.050,.056,.044,.022,.009,.006]);zc=ip(s,[0,.2,.5,1],[-.004,-.006,-.004,.004])
    V=[]
    for k in range(ns):
        for j in range(n):a=2*np.pi*j/n;c=np.cos(a);V.append([x[k],w[k]*np.sin(a)*(1-.25*abs(c)),zc[k]+h[k]*c])
    F=grade(ns,n)[:,::-1].tolist()
    def leque(raiz,pts):
        b=len(V);V.extend(raiz+pts);m=len(pts);r=len(raiz)
        for q in range(m-1):F.append([b+min(r-1,q*r//m),b+r+q,b+r+q+1])
        if r>1:F.append([b,b+r+m//2,b+1])
    leque([[-.36,0,.024],[-.36,0,-.020]],[[-.60,0,.165],[-.545,0,.105],[-.50,0,.045],[-.482,0,.002],[-.50,0,-.041],[-.545,0,-.10],[-.60,0,-.160]])
    leque([[.13,0,.118],[-.06,0,.112]],[[.10,0,.165],[.05,0,.192],[-.01,0,.178],[-.07,0,.150],[-.12,0,.118]])
    leque([[-.12,0,-.092],[-.26,0,-.050]],[[-.16,0,-.128],[-.21,0,-.118],[-.27,0,-.070]])
    for l in(1,-1):leque([[.20,l*.050,-.045],[.17,l*.050,-.050]],[[.08,l*.085,-.075],[.06,l*.088,-.095],[.09,l*.080,-.110]])
    return np.array(V,float),np.array(F,np.int32)
class Golfinho:
    """comprimento 1, bico em +x. atributos: q0 ao longo, q1 altura (-1 ventre a 1 dorso)"""
    def __init__(b,ns=170,nt=72):
        s0=[0,.02,.06,.105,.125,.16,.24,.36,.48,.62,.76,.88,.95,1.];tp=[.004,.011,.015,.018,.040,.060,.078,.090,.089,.072,.047,.026,.017,.012];bt=[-.006,-.013,-.018,-.022,-.030,-.044,-.068,-.088,-.090,-.070,-.044,-.025,-.017,-.012];wd=[.003,.013,.018,.021,.034,.052,.074,.086,.084,.062,.034,.014,.008,.006]
        s=np.linspace(0,1,ns);a=np.linspace(0,2*np.pi,nt,endpoint=False);S,A=np.meshgrid(s,a,indexing='ij');t,bo,w=ip(S,s0,tp),ip(S,s0,bt),ip(S,s0,wd);m=(t+bo)/2;h=(t-bo)/2
        V=[np.stack([.5-S,w*np.sin(A),m+h*np.cos(A)],-1).reshape(-1,3)];F=[grade(ns,nt)[:,::-1]];AT=[np.stack([S,np.cos(A),0*S,0*S],-1).reshape(-1,4)];n=len(V[0]);v=np.linspace(0,2*np.pi,28,endpoint=False)
        def fol(nu,fx):
            nonlocal n
            u=np.linspace(0,1,nu);U,Vv=np.meshgrid(u,v,indexing='ij');P,at=fx(U,Vv);V.append(P.reshape(-1,3));F.append(grade(nu,28)+n);AT.append(at.reshape(-1,4));n+=P.shape[0]*P.shape[1]
        def dor(U,Vv):
            xc,sn=np.cos(Vv),np.sin(Vv);le=.045-.205*U**1.15;te=-.082-.085*U**1.5;x=(le+te)/2+(le-te)/2*xc*np.sqrt(np.clip(1-U**3.5,0,1));return np.stack([x,.007*(1-.8*U)*sn,.080+.105*U],-1),np.stack([0*U+.5,0*U+1,U,0*U],-1)
        fol(40,dor)
        for l in(1,-1):
            def pei(U,Vv,l=l):
                xc,sn=np.cos(Vv),np.sin(Vv);le=.235-.135*U**1.4;te=.160-.085*U**.9;x=(le+te)/2+(le-te)/2*xc*np.sqrt(np.clip(1-U**3.5,0,1));return np.stack([x,l*(.055+.125*U),-.045-.075*U+.008*(1-.7*U)*sn],-1),np.stack([0*U+.3,0*U+.8,U,0*U],-1)
            def cau(U,Vv,l=l):
                xc,sn=np.cos(Vv),np.sin(Vv);le=-.440-.125*U**1.3;te=-.505-.070*U**.8+.022*np.exp(-(U/.12)**2);x=(le+te)/2+(le-te)/2*xc*np.sqrt(np.clip(1-U**3.5,0,1));return np.stack([x,l*(.004+.150*U),.007*(1-.8*U)*sn],-1),np.stack([0*U+.95,0*U+.8,U,0*U],-1)
            fol(40,pei);fol(40,cau)
        b.V=np.concatenate(V).astype('f8');b.F=np.concatenate(F).astype(np.int32);b.A=np.concatenate(AT).astype('f4');b.T=np.full(len(b.V),13.,'f4')
        k0=0                                         # vira cada peca para fora
        for P in V:
            q=(b.F[:,0]>=k0)&(b.F[:,0]<k0+len(P));f=b.F[q];nn=np.cross(b.V[f[:,1]]-b.V[f[:,0]],b.V[f[:,2]]-b.V[f[:,0]]);cc=b.V[f].mean(1);vol=np.einsum('ij,ij->i',nn,cc-P.mean(0)).sum()
            if vol<0:b.F[q]=f[:,::-1]
            k0+=len(P)
    def pose(b,f,amp=1.,arco=0.):
        P=b.V.copy();s=np.clip(.5-P[:,0],0,1.1);g=lambda s:amp*(.006+.085*np.clip(s-.2,0,1)**1.6)*np.sin(f-4.2*s)+arco*(s-.45)**2;z=g(s);dz=(g(s+1e-3)-z)/1e-3;th=np.arctan(-dz);x=P[:,0]-(.5-s)
        P[:,2]+=z;return P
