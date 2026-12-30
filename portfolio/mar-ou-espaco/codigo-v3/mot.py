# motor: céu + bichos (triângulos com pele calculada) + pontos de luz + estrelas
import numpy as np,cv2
from numba import njit,prange
from nz import *
W,H,SS=1080,1920,2
TAU=2*np.pi
def hx(h):return ((np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.)**2.2).astype('f4')
@njit(fastmath=True,cache=True,inline='always')
def ss(a,b,x):
    x=(x-a)/(b-a);x=0. if x<0 else(1. if x>1 else x);return x*x*(3-2*x)
class Cam:
    def __init__(c,o,alvo,rol=0.,f=1500.,up=(0,0,1)):
        o=np.asarray(o,float);d=np.asarray(alvo,float)-o;d/=np.linalg.norm(d);r=np.cross(d,up);r/=np.linalg.norm(r);u=np.cross(r,d);a,b=np.cos(rol),np.sin(rol)
        c.o=o;c.d=d;c.r=r*a+u*b;c.u=u*a-r*b;c.f=f;c.M=np.stack([c.r,-c.u,c.d]).astype('f4')
    def pr(c,P,s=1):
        q=(np.asarray(P)-c.o).astype('f4')@c.M.T;z=q[:,2];zz=np.where(z>.02,z,1e9);return (W/2+c.f*q[:,0]/zz)*s,(H/2+c.f*q[:,1]/zz)*s,z
_CEU=None
def ceu(c,luz=None,raio=0.,t=0.,ganho=1.):
    global _CEU
    if _CEU is None:_CEU=np.asarray(np.load('ceu32.npy',mmap_mode='r'))
    x=(np.arange(W)+.5-W/2)/c.f;y=(np.arange(H)+.5-H/2)/c.f
    D=c.d[None,None]+x[None,:,None]*c.r-y[:,None,None]*c.u;D/=np.linalg.norm(D,axis=2,keepdims=True)
    im=amostra(_CEU,D.astype('f4'))*ganho
    if raio>0:im+=raios(D.astype('f4'),np.asarray(luz,'f4'),float(t))*raio
    return im
@njit(parallel=True,fastmath=True,cache=True)
def amostra(C,D):
    h,w=D.shape[:2];Hh,Ww=C.shape[:2];o=np.empty((h,w,3),np.float32)
    for j in prange(h):
        for i in range(w):
            a=np.arctan2(D[j,i,1],D[j,i,0])/(2*np.pi);a-=np.floor(a);u=a*Ww-.5;v=(.5-np.arcsin(max(-1.,min(1.,D[j,i,2])))/np.pi)*Hh-.5
            v=max(0.,min(Hh-1.001,v));u0=int(np.floor(u));v0=int(v);fu=u-u0;fv=v-v0;u1=(u0+1)%Ww;u0%=Ww
            for k in range(3):o[j,i,k]=(C[v0,u0,k]*(1-fu)+C[v0,u1,k]*fu)*(1-fv)+(C[v0+1,u0,k]*(1-fu)+C[v0+1,u1,k]*fu)*fv
    return o
@njit(parallel=True,fastmath=True,cache=True)
def raios(D,L,t):
    h,w=D.shape[:2];o=np.zeros((h,w,3),np.float32);a=np.array([L[1],-L[0],0.]);a/=np.sqrt((a*a).sum())+1e-6
    b=np.array([L[1]*a[2]-L[2]*a[1],L[2]*a[0]-L[0]*a[2],L[0]*a[1]-L[1]*a[0]])
    for j in prange(h):
        for i in range(w):
            d=D[j,i];c=d[0]*L[0]+d[1]*L[1]+d[2]*L[2];x=d[0]*a[0]+d[1]*a[1]+d[2]*a[2];y=d[0]*b[0]+d[1]*b[1]+d[2]*b[2]
            r=np.sqrt(x*x+y*y)+1e-6;x/=r;y/=r
            n=.5+.9*pn(x*7,y*7,t*.22)+.6*pn(x*19+3,y*19,t*.35+5);n=max(0.,n)**2.2
            g=np.exp(-max(0.,1-c)*2.6)*(.12+.9*n)*ss(-.35,.75,c);k=np.exp(-(1-c)*26)
            o[j,i,0]=.10*g+.55*k;o[j,i,1]=.36*g+.75*k;o[j,i,2]=.44*g+.72*k
    return o
# ---------------- triângulos
@njit(parallel=True,fastmath=True,cache=True)
def raster(x,y,z,F,w,h,nb):
    Z=np.full((h,w),1e9,np.float32);I=np.full((h,w),-1,np.int32);B=np.zeros((h,w,2),np.float32);bh=h//nb+1
    for b in prange(nb):
        y0=b*bh;y1=min(h,y0+bh)
        for k in range(len(F)):
            p,q,r=F[k,0],F[k,1],F[k,2]
            if z[p]<.05 or z[q]<.05 or z[r]<.05:continue
            ya=min(y[p],y[q],y[r]);yb=max(y[p],y[q],y[r])
            if yb<y0 or ya>=y1:continue
            xa=min(x[p],x[q],x[r]);xb=max(x[p],x[q],x[r])
            if xb<0 or xa>=w:continue
            ar=(x[q]-x[p])*(y[r]-y[p])-(x[r]-x[p])*(y[q]-y[p])
            if ar==0:continue
            ia=1./ar;zp,zq,zr=1/z[p],1/z[q],1/z[r]
            for j in range(max(y0,int(np.ceil(ya-.5))),min(y1-1,int(np.floor(yb-.5)))+1):
                py=j+.5
                for i in range(max(0,int(np.ceil(xa-.5))),min(w-1,int(np.floor(xb-.5)))+1):
                    px=i+.5
                    l1=((px-x[p])*(y[r]-y[p])-(x[r]-x[p])*(py-y[p]))*ia
                    l2=((x[q]-x[p])*(py-y[p])-(px-x[p])*(y[q]-y[p]))*ia
                    l0=1-l1-l2
                    if l0<-1e-5 or l1<-1e-5 or l2<-1e-5:continue
                    iz=l0*zp+l1*zq+l2*zr;zz=1/iz
                    if zz<Z[j,i]:Z[j,i]=zz;I[j,i]=k;B[j,i,0]=l1*zq*zz;B[j,i,1]=l2*zr*zz
    return Z,I,B
@njit(fastmath=True,cache=True)
def normais(V,F):
    N=np.zeros_like(V)
    for k in range(len(F)):
        a,b,c=F[k,0],F[k,1],F[k,2];ux,uy,uz=V[b,0]-V[a,0],V[b,1]-V[a,1],V[b,2]-V[a,2];vx,vy,vz=V[c,0]-V[a,0],V[c,1]-V[a,1],V[c,2]-V[a,2]
        n0,n1,n2=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx
        for i in(a,b,c):N[i,0]+=n0;N[i,1]+=n1;N[i,2]+=n2
    for i in range(len(N)):
        l=np.sqrt(N[i,0]**2+N[i,1]**2+N[i,2]**2)+1e-20;N[i]/=l
    return N
@njit(fastmath=True,cache=True,inline='always')
def hs(i,j,k,s):
    n=(i*73856093)^(j*19349663)^(k*83492791)^(s*2654435761);n=(n^(n>>13))*1274126177;return ((n^(n>>16))&0xffffff)/16777215.
@njit(fastmath=True,cache=True)
def pontos(x,y,z,e,dens,raio,sd):     # estrelas na pele: um ponto por célula
    x*=e;y*=e;z*=e;X=int(np.floor(x));Y=int(np.floor(y));Z=int(np.floor(z));m=0.
    for a in(-1,0,1):
        for b in(-1,0,1):
            for c in(-1,0,1):
                h=hs(X+a,Y+b,Z+c,sd)
                if h>dens:continue
                g=h/dens;dx=X+a+hs(X+a,Y+b,Z+c,sd+1)-x;dy=Y+b+hs(X+a,Y+b,Z+c,sd+2)-y;dz=Z+c+hs(X+a,Y+b,Z+c,sd+3)-z
                r=raio*(.45+1.1*g*g);m=max(m,np.exp(-(dx*dx+dy*dy+dz*dz)/(r*r))*(.25+.95*g*g))
    return m
PAL=np.stack([hx(c) for c in('0b5563','1c9fb0','3158c8','7a36d8','d8457f','ff7a2e','ffd08a')]).astype('f4')
@njit(fastmath=True,cache=True)
def nebula(x,y,z,PAL):
    q1=fbm(x*1.6+3,y*1.6,z*1.6,3);q2=fbm(x*1.6-9,y*1.6+5,z*1.6,3);X=x*1.5+q1*1.8;Y=y*1.5+q2*1.8;Z=z*1.5+q1*1.1
    d=ss(.02,.75,fbm(X,Y,Z,6)*1.25+.32);f=rid(X*1.9+4,Y*1.9,Z*1.9,6);f=ss(.35,.95,f);h=min(.999,max(0.,fbm(x*.8+q2*.8+11,y*.8,z*.8+q1*.8,3)*2.2+.42))*5
    n=int(h);u=h-n;l=d*(.16+1.5*f*f);r=PAL[n,0]*(1-u)+PAL[n+1,0]*u;g=PAL[n,1]*(1-u)+PAL[n+1,1]*u;b=PAL[n,2]*(1-u)+PAL[n+1,2]*u
    return r*l,g*l,b*l
@njit(fastmath=True,cache=True)
def caustica(x,y,t):
    a=pn(x+.4*pn(x*1.3,y*1.3,t*.5),y,t*.55);b=pn(x*1.7+5,y*1.7+.4*pn(x*2,y*2,t*.5+9),t*.7+3)
    c=1-abs(a)*2.6;d=1-abs(b)*2.6;c=max(0.,c);d=max(0.,d);return c**7*.9+d**7*.6+.35*c*d
@njit(parallel=True,fastmath=True,cache=True)
def pele(Z,I,B,F,V,N,R,A,T,C,o,LU,LC,AMB,t,cau,PAL):
    """V mundo, N normal, R pos. de repouso, A atributos, T tipo, C cor da instância; LU luzes (n,3), LC cor"""
    h,w=Z.shape;O=np.zeros((h,w,3),np.float32)
    for j in prange(h):
        for i in range(w):
            k=I[j,i]
            if k<0:continue
            a,b,c=F[k,0],F[k,1],F[k,2];l1=B[j,i,0];l2=B[j,i,1];l0=1-l1-l2
            px=V[a,0]*l0+V[b,0]*l1+V[c,0]*l2;py=V[a,1]*l0+V[b,1]*l1+V[c,1]*l2;pz=V[a,2]*l0+V[b,2]*l1+V[c,2]*l2
            nx=N[a,0]*l0+N[b,0]*l1+N[c,0]*l2;ny=N[a,1]*l0+N[b,1]*l1+N[c,1]*l2;nz=N[a,2]*l0+N[b,2]*l1+N[c,2]*l2
            rx=R[a,0]*l0+R[b,0]*l1+R[c,0]*l2;ry=R[a,1]*l0+R[b,1]*l1+R[c,1]*l2;rz=R[a,2]*l0+R[b,2]*l1+R[c,2]*l2
            q0=A[a,0]*l0+A[b,0]*l1+A[c,0]*l2;q1=A[a,1]*l0+A[b,1]*l1+A[c,1]*l2;q2=A[a,2]*l0+A[b,2]*l1+A[c,2]*l2;q3=A[a,3]*l0+A[b,3]*l1+A[c,3]*l2
            ty=T[a];vx=o[0]-px;vy=o[1]-py;vz=o[2]-pz;dd=np.sqrt(vx*vx+vy*vy+vz*vz);vx/=dd;vy/=dd;vz/=dd
            l=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=l;ny/=l;nz/=l
            if ty>=20 and nx*vx+ny*vy+nz*vz<0:nx=-nx;ny=-ny;nz=-nz
            al0=.02;al1=.035;al2=.055;e0=e1=e2=0.;glo=30.;esp=.35;fk=1.
            if ty<5:                                                   # baleia
                olh=0.;fr=fbm(rx*34,ry*34,rz*34,4);ri=fbm(rx*16,ry*110,rz*110,3)       # manchas e riscos
                bx=pn(rx*150,ry*150,rz*150)*.10+ri*.10;nx+=bx;ny+=pn(rx*150+9,ry*150,rz*150)*.10;nz+=bx*.4
                n0,n1,n2=nebula(rx*5.2+2,ry*5.2+1.5,rz*5.2,PAL)
                if ty==0:ven=ss(.50,.24,abs(q1)+.12*fr)*ss(.72,.50,q0+.1*fr)
                elif ty==2:ven=.55*ss(.1,-.4,q2)*ss(.95,.4,q0)
                elif abs(ty)==1:ven=.40*ss(.15,-.35,q2+.5*fr)*ss(.15,.45,q0)+.25*ss(.55,.98,q0+.2*fr)
                else:ven=0.
                pp=ss(16.,6.,dd)*(.55*pn(rx*900,ry*900,rz*900)+.35*pn(rx*2100,ry*2100,rz*2100));fil=rid(rx*44+1,ry*44,rz*44+n0,3)
                po=pn(rx*620,ry*620,rz*620);arr=ss(.60,.92,rid(rx*20+3,ry*7,rz*7+fr,3))*ss(.0,.35,fr);m=(.70+1.0*fr+.22*po)*(1+1.6*arr)*.8;fk=.55;esp=.22;m*=(1+.8*pp)*(1. if ty==0 else (.25 if ty==3 else .62));al0=(.0032+.034*ven)*m;al1=(.0078+.062*ven)*m;al2=(.0155+.088*ven)*m
                if ty==0:
                    sul=ss(.02,.9,q2);al0*=1-.80*sul;al1*=1-.72*sul;al2*=1-.62*sul
                    e0+=.010*sul;e1+=.17*sul*(1+.8*fr);e2+=.22*sul*(1+.8*fr);bo=ss(.25,.95,q3);al0*=1-.8*bo;al1*=1-.8*bo;al2*=1-.75*bo
                    ex=(rx-.272)/.0098;ez=(rz+.012)/.0074;er=np.sqrt(ex*ex+ez*ez)
                    if er<5.5 and abs(ry)>.03:
                        # amêndoa: pálpebra de cima pesada, de baixo suave; o olho fica fundo e escuro
                        cima=.60-.50*ex*ex-.10*ex;baix=-.66+.62*ex*ex;ab_=min(cima-ez,ez-baix);k1=ss(-.05,.09,ab_)*(abs(ex)<1.25)
                        olh=np.exp(-er*er/3.6);fora=max(0.,-ab_);dob=np.exp(-((ez-cima-.30-.10*ex*ex)/.085)**2)*ss(1.7,.9,abs(ex))+.6*np.exp(-((ez-baix+.26)/.07)**2)*ss(1.5,.7,abs(ex))+.35*np.exp(-((ez-cima-.62)/.07)**2)*ss(1.6,.8,abs(ex))
                        borda=np.exp(-((fora-.07)/.055)**2)*(1-k1)
                        q_=(1-k1)*(1-.45*olh)*(1-.75*dob)+.05*borda;al0*=q_;al1*=q_;al2*=q_;d_=(1-.80*olh)*(1-.5*dob);e0*=d_*(1-k1);e1*=d_*(1-k1);e2*=d_*(1-k1)
                        lz=np.exp(-((ez-cima-.17)/.09)**2)*ss(1.3,.4,abs(ex));e0+=.006*lz;e1+=.013*lz;e2+=.020*lz
                        if k1>0:
                            rr_=np.sqrt(ex*ex+(ez+.04)**2);so=ss(.0,.45,cima-ez);ii=ss(.62,.50,rr_)*ss(.24,.34,rr_)*(.7+.5*pn(np.arctan2(ez,ex)*5,rr_*3,2.));esp=1.2*k1;glo=90.
                            e0+=k1*so*(.0012+.0065*ii);e1+=k1*so*(.0018+.0050*ii);e2+=k1*so*(.0032+.0060*ii);hh=np.exp(-((ex-.16)**2+(ez-.13)**2)*170)+.035*np.exp(-((ex+.16)**2/.16+(ez+.34)**2/.03));e0+=.75*hh;e1+=.90*hh;e2+=1.0*hh
                st=pontos(rx,ry,rz,60.,.46,.052,7)*.9+pontos(rx,ry,rz,150.,.42,.070,17)*.42+pontos(rx,ry,rz,330.,.35,.09,27)*.13;fo=(1-.75*ven)
                g=1.9*fo*(1-olh)*(1+.55*pp)*(.80+.75*fil*fil)*(.9 if ty==3 else 1.);st*=2.2*(1-olh);e0+=n0*g+st*fo*.80;e1+=n1*g+st*fo*1.0;e2+=n2*g+st*fo*1.1;fk=1.
            elif ty<20:                                                # arraia
                n0,n1,n2=nebula(rx*2.1+8,ry*2.1,rz*2.1+3,PAL);fr=fbm(rx*14,ry*14,rz*14,4);bx=pn(rx*70,ry*70,rz*70)*.06;nx+=bx;ny+=bx*.5
                ay=abs(ry)
                if ty==10:
                    if q2>-.02:
                        fo_=.20*fr+.05*pn(rx*60,ry*60,3.);om=ss(.135,.02,abs(rx-.23+.45*(ay-.2)+.35*fo_))*ss(.03,.15,ay+.3*fo_)*ss(.52,.28,ay+.4*fo_)*(.75+1.3*fr);om=min(1.,max(0.,om));al0=.005+.030*om;al1=.011+.052*om;al2=.021+.070*om;g=2.6*(1-.55*om);st=pontos(rx,ry,0.,30.,.40,.11,3)*(1-om)
                    else:
                        br=ss(.98,.72,ay+.1*fr)*(.9+.4*fr);al0=.008+.045*br;al1=.016+.072*br;al2=.028+.092*br;g=1.35;st=pontos(rx,ry,0.,30.,.40,.11,3)*.6
                        gu=0.
                        for kk in range(5):
                            cx=.20-.075*kk;dx=rx-cx-.12*(ay-.16);gu=max(gu,np.exp(-(dx/.010)**2)*ss(.09,.12,ay)*ss(.235,.205,ay))
                        al0*=1-.93*gu;al1*=1-.9*gu;al2*=1-.86*gu
                elif ty==13:                                           # golfinho: dorso escuro, faixa de luz no flanco, ventre claro
                    fl=ss(.05,-.45,q1+.10*fr);fx_=np.exp(-((q1-.02-.10*np.sin(q0*9)+.05*fr)/.13)**2)*ss(.10,.25,q0)*ss(1.,.75,q0);al0=.007+.10*fl;al1=.012+.125*fl;al2=.022+.145*fl;g=(1.-.8*fl)*1.5+2.6*fx_;st=pontos(rx,ry,rz,26.,.40,.10,5)*(1-fl)*.8
                    oe=np.sqrt((rx-.325)**2+(rz+.012)**2);ol=ss(.0115,.009,oe)*(abs(ry)>.02);g*=1-ol;fl*=1-ol;al0*=1-.95*ol;al1*=1-.95*ol;al2*=1-.95*ol;br_=np.exp(-((rx-.3285)**2+(rz+.008)**2)/.0000035)*(abs(ry)>.02);e0+=br_;e1+=br_;e2+=br_
                else:al0,al1,al2=.007,.013,.024;g=.8;st=0.
                fk=.8;esp=.25;e0+=n0*g+st*1.2;e1+=n1*g+st*1.5;e2+=n2*g+st*1.6
                if ty==11 and False:pass
            elif ty<30:                                                # peixe
                hz_=(rz+.004)/.13;cost=ss(.05,.75,hz_);bar=ss(-.25,-.85,hz_);cor=ss(-.36,-.33,rx)
                # escamas: losangos finos
                sx=rx*46;sz=rz*52;sx+=.5*(int(np.floor(sz))&1);fx=sx-np.floor(sx)-.5;fz=sz-np.floor(sz)-.5;esc=np.exp(-((np.sqrt(fx*fx+fz*fz)-.42)/.10)**2)*cor*ss(.33,.24,rx)
                al0=.012+.085*C[a,0]*(1-cost)+.07*bar*C[a,0];al1=.018+.095*C[a,1]*(1-cost)+.08*bar*C[a,1];al2=.026+.105*C[a,2]*(1-cost)+.09*bar*C[a,2]
                nx+=.10*(fx*esc);nz+=.22*fz*esc
                rr=nx*vx+ny*vy+nz*vz;r0=2*rr*nx-vx;r1=2*rr*ny-vy;r2=2*rr*nz-vz;br=pn(r0*2.2+3,r1*2.2,r2*2.2)*.5+.5      # espelho: reflete o céu
                sl=max(0.,r0*LU[1,0]+r1*LU[1,1]+r2*LU[1,2]);sp_=(1-.75*cost)*(.35+.65*cor)*(1-.35*esc);cl_=(C[a,0]+C[a,1]+C[a,2])/3+.02;k0=(C[a,0]/cl_)**1.5;k1_=(C[a,1]/cl_)**1.5;k2=(C[a,2]/cl_)**1.5
                bb=.035+.95*br**4+.12*max(0.,r2);e0=sp_*(bb*k0*.62+4.6*sl**7);e1=sp_*(bb*k1_*.66+2.8*sl**7);e2=sp_*(bb*k2*.72+1.5*sl**7)
                li=np.exp(-((rz-.012)/.010)**2)*ss(-.35,-.2,rx)*ss(.30,.2,rx);e0+=li*C[a,0]*.16;e1+=li*C[a,1]*.16;e2+=li*C[a,2]*.16
                gu=np.exp(-((rx-.265-.35*(rz)**2*8)/.008)**2)*ss(.10,.06,abs(rz+.005));oe=np.sqrt((rx-.385)**2+(rz-.012)**2);iris=ss(.026,.022,oe);pu=ss(.013,.010,oe);br_=np.exp(-((rx-.392)**2+(rz-.020)**2)/.000012)
                q_=1-.75*gu;al0*=q_;al1*=q_;al2*=q_;e0=e0*q_*(1-iris)+iris*(1-pu)*.55*C[a,0]+br_;e1=e1*q_*(1-iris)+iris*(1-pu)*.50*C[a,1]+br_;e2=e2*q_*(1-iris)+iris*(1-pu)*.40*C[a,2]+br_;al0*=1-iris;al1*=1-iris;al2*=1-iris
                if abs(ry)<1e-4 or rx<-.385:e0*=.45;e1*=.45;e2*=.45                 # nadadeiras: finas, translúcidas
                esp=.5;glo=40.;fk=.18;nev=np.exp(-dd/75.);e0*=nev;e1*=nev;e2*=nev;al0*=nev;al1*=nev;al2*=nev
            else:                                                      # planeta: faixas de correnteza
                r=np.sqrt(rx*rx+ry*ry+rz*rz);ux=rx/r;uy=ry/r;uz=rz/r;q=fbm(ux*2.4+t*.02,uy*2.4,uz*7,5);y=uz+.055*q+.022*fbm(ux*7+q*2,uy*7-t*.03,uz*22,5)
                ban=.5+.5*np.sin(y*23+1.3*np.sin(y*9));fi=rid(ux*5+q*2.2,uy*5,uz*26+q*4,6);h=min(.999,max(0.,.60+.27*np.sin(y*5.2+.9)+.20*(ban-.5)+.42*q))*5.;n=int(h);u=h-n
                lm=(.10+.50*ban+.80*fi*fi)*.40;al0=(PAL[n+1,0]*(1-u)+PAL[min(6,n+2),0]*u)*lm;al1=(PAL[n+1,1]*(1-u)+PAL[min(6,n+2),1]*u)*lm;al2=(PAL[n+1,2]*(1-u)+PAL[min(6,n+2),2]*u)*lm;esp=.0
                AM=.30;e0=al0*.02;e1=al1*.02;e2=al2*.03;al0,al1,al2=al0*1.,al1*1.,al2*1.
            l=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9;nx/=l;ny/=l;nz/=l
            nv=nx*vx+ny*vy+nz*vz
            if nv<0 and ty>=20 and ty<30:nx=-nx;ny=-ny;nz=-nz;nv=-nv
            nv=max(0.,nv);fre=(1-nv)**(5.5 if ty<19 else 3.2)*((1-.92*ss(.50,.40,q1)*ss(.62,.54,q0)) if ty==0 else 1.);ce=.5+.5*nz
            if ty==10 and t>67:q_=.30+.85*nv*nv;q_*=ss(1.15,.35,abs(ry)*.8+.35*(1-nv));e0*=q_;e1*=q_;e2*=q_
            aq=.40 if ty>=30 else 1.;c0=al0*aq*(AMB[0,0]*ce+AMB[1,0]*(1-ce))+e0;c1=al1*aq*(AMB[0,1]*ce+AMB[1,1]*(1-ce))+e1;c2=al2*aq*(AMB[0,2]*ce+AMB[1,2]*(1-ce))+e2
            for m_ in range(len(LU)):
                if ty>=30 and m_==0:continue
                nl=nx*LU[m_,0]+ny*LU[m_,1]+nz*LU[m_,2];di=max(0.,(nl+.12)/1.12);hx_=LU[m_,0]+vx;hy=LU[m_,1]+vy;hz=LU[m_,2]+vz;hl=np.sqrt(hx_*hx_+hy*hy+hz*hz)+1e-6
                nh=max(0.,(nx*hx_+ny*hy+nz*hz)/hl);sp=esp*nh**glo*(.15+fre)*(nl>0);rm=fre*(1.15 if ty<19 else 1.)*max(0.,min(1.,nl*1.4+.35))*.55*(ty<29)*fk
                ca=1.
                if m_==0 and cau>0 and ty<29 and nz>0:ca=1+cau*nz*caustica(px*1.1,py*1.1,t)*3.2
                c0+=LC[m_,0]*(al0*di*ca+sp*.30+rm*.55);c1+=LC[m_,1]*(al1*di*ca+sp*.30+rm*.55);c2+=LC[m_,2]*(al2*di*ca+sp*.30+rm*.55)
            if ty>=30:
                di=max(0.,nx*LU[1,0]+ny*LU[1,1]+nz*LU[1,2]+.30);at=(1-nv)**5.*di*1.8;az=(1-nv)**3*(1-min(1.,di))*.16;c0+=at*.75+az*.35;c1+=at*.55+az*.75;c2+=at*.55+az*1.1
            O[j,i,0]=c0;O[j,i,1]=c1;O[j,i,2]=c2
    return O
class Malhas:
    def __init__(s):s.V=[];s.F=[];s.R=[];s.A=[];s.T=[];s.C=[];s.N=[];s.n=0
    def add(s,V,F,R,A,T,C=None,N=None):
        V=np.asarray(V,'f8');s.N.append(normais(V,F) if N is None else N);s.V.append(V);s.F.append(F+s.n);s.R.append(R);s.A.append(A);s.T.append(T);s.C.append(np.zeros((len(V),3),'f4') if C is None else C);s.n+=len(V)
    def rende(s,c,LU,LC,AMB,t=0.,cau=0.):
        if not s.V:return None
        V=np.concatenate(s.V);F=np.concatenate(s.F);x,y,z=c.pr(V,SS);Z,I,B=raster(x.astype('f4'),y.astype('f4'),z.astype('f4'),F,W*SS,H*SS,16)
        f4=lambda l:np.concatenate(l).astype('f4')
        O=pele(Z,I,B,F,(V).astype('f4'),f4(s.N),f4(s.R),f4(s.A),f4(s.T),f4(s.C),c.o.astype('f4'),np.asarray(LU,'f4'),np.asarray(LC,'f4'),np.asarray(AMB,'f4'),float(t),float(cau),PAL)
        m=(I>=0).astype('f4');q=lambda a:a.reshape(H,SS,W,SS,*a.shape[2:]).mean((1,3))
        O=O/(1+O.max(2,keepdims=True)*.12);return q(O),q(m),Z.reshape(H,SS,W,SS).min((1,3))
# ---------------- pontos de luz
@njit(parallel=True,fastmath=True,cache=True)
def splat(x,y,z,c,w,Z,T):
    H,W=Z.shape;b=np.zeros((T,H,W,3),np.float32);n=len(x);k=n//T+1
    for t in prange(T):
        for i in range(t*k,min(n,(t+1)*k)):
            X=x[i];Y=y[i]
            if not(z[i]>.05 and X>=0 and Y>=0 and X<W-1 and Y<H-1):continue
            a=int(X);d=int(Y)
            if z[i]>Z[d,a]:continue
            f=X-a;g=Y-d
            for j in range(3):
                v=c[i,j]*w[i]
                b[t,d,a,j]+=v*(1-f)*(1-g);b[t,d,a+1,j]+=v*f*(1-g);b[t,d+1,a,j]+=v*(1-f)*g;b[t,d+1,a+1,j]+=v*f*g
    return b
def luzes(P,C,w,c,Z,at=None):
    x,y,z=c.pr(P);return splat(x.astype('f4'),y.astype('f4'),z.astype('f4'),C.astype('f4'),w.astype('f4'),Z,4).sum(0)
@njit(fastmath=True,cache=True)
def astros(x,y,z,m,s,C,Z,o):
    H,W=Z.shape
    for i in range(len(x)):
        X=x[i];Y=y[i]
        if not(z[i]>.05 and X>-20 and Y>-20 and X<W+20 and Y<H+20):continue
        k=int(3.2*s[i])+2;a=int(X);b=int(Y)
        for j in range(max(0,b-k),min(H,b+k+1)):
            for l in range(max(0,a-k),min(W,a+k+1)):
                if z[i]>Z[j,l]:continue
                v=m[i]*np.exp(-((l-X)**2+(j-Y)**2)/(2*s[i]*s[i]))
                o[j,l,0]+=v*C[i,0];o[j,l,1]+=v*C[i,1];o[j,l,2]+=v*C[i,2]
def rampa(u,cs,ps):
    cs=np.array([hx(c) for c in cs]);return np.stack([np.interp(u,ps,cs[:,j]) for j in range(3)],1).astype('f4')
_r=np.random.default_rng(12);_D=_r.normal(size=(26000,3));_D/=np.linalg.norm(_D,axis=1)[:,None];_DM=np.clip(_r.pareto(1.5,26000)*.5+.10,0,14);_DC=rampa(_r.random(26000),['ffc98f','fff1dc','ffffff','bfe2ff','7fd8ff'],[0,.25,.5,.75,1])
CX=40.;_S=_r.uniform(0,CX,(9000,3));_SM=_r.pareto(1.8,9000)*.5+.25;_SC=rampa(_r.random(9000),['9ff3ea','4fd8ea','ffffff','ffc27a'],[0,.4,.75,1])
def estrelas(c,Z,o,g=1.,desl=0.):
    x,y,z=c.pr(c.o+_D*5000);astros(x.astype('f4'),y.astype('f4'),z.astype('f4'),(_DM*.30*g).astype('f4'),(.60+.085*np.sqrt(_DM)).astype('f4'),_DC,Z,o)
    P=(_S+np.array([0,0,-desl])-c.o)%CX-CX/2;d=np.linalg.norm(P,axis=1);x,y,z=c.pr(P+c.o);s=np.clip(.012*c.f/np.maximum(z,.3)*.5,.62,3.2);m=_SM*np.clip((CX/2-d)/6,0,1)*np.clip((d-.6)/1.2,0,1)*.42*g
    astros(x.astype('f4'),y.astype('f4'),z.astype('f4'),m.astype('f4'),s.astype('f4'),_SC,Z,o)
def fecha(im,exp=1.25,br=(.15,.10,.065)):
    p=cv2.resize(im,(W//4,H//4),interpolation=3);gl=cv2.GaussianBlur(im,(0,0),2.6)*br[0]+cv2.resize(cv2.GaussianBlur(p,(0,0),3.6)*br[1]+cv2.GaussianBlur(p,(0,0),16)*br[2],(W,H),interpolation=1)
    im=im*.88+gl;L=im.max(2,keepdims=True)+1e-6;T=1-np.exp(-L*exp);im=im/L*T;e=np.clip(T-.74,0,1)*1.5;im=im*(1-e)+T*e
    im=np.clip(im,0,1)**(1/2.2);l_=im.mean(2,keepdims=True);im=l_+(im-l_)*1.10;im=np.clip(im,0,1);im=im+.16*(im*im*(3-2*im)-im)-.012*(1-im)**4;g=np.random.default_rng(1).normal(0,.0045,(H,W,1)).astype('f4');return np.clip((im[...,::-1]+g)*255,0,255).astype('u1')
