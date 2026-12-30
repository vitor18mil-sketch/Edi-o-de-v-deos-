# nuvens de cor em volume: textura 3D calculada (densidade, cor, luz) e marcha de raios
import numpy as np,cv2,time,sys,os
from numba import njit,prange
from nz import *
from mot import hx,ss,W,H,rampa
N=256;ESC=1.45                     # cubo vai de -ESC a ESC raios
@njit(parallel=True,fastmath=True,cache=True)
def assa(N,ESC,sd,ach,fo):
    D=np.zeros((N,N,N),np.float32);C=np.zeros((N,N,N),np.float32)
    for i in prange(N):
        for j in range(N):
            for k in range(N):
                x=(i+.5)/N*2*ESC-ESC;y=(j+.5)/N*2*ESC-ESC;z=((k+.5)/N*2*ESC-ESC)/ach;r=np.sqrt(x*x+y*y+z*z)+1e-6
                if r>1.44:continue
                s=sd*7.31;u=x/r;v=y/r;w=z/r
                q1=fbm(x*1.7+s,y*1.7,z*1.7,3);q2=fbm(x*1.7,y*1.7+s,z*1.7+9,3);q3=fbm(x*1.7+17,y*1.7,z*1.7+s,3)
                X=x+q1*.55;Y=y+q2*.55;Z=z+q3*.55
                lob=.80+.62*fbm(u*1.7+s,v*1.7,w*1.7,2)+.30*pn(u*4.2+s,v*4.2,w*4.2)           # lobos do jorro
                b=0.;a=.5;f=2.6                                                         # couve-flor
                for o in range(5):
                    n=1-abs(pn(X*f+s,Y*f+o*3.1,Z*f))*2.1;b+=a*n;f*=2.07;a*=.5
                jt=1-abs(pn(u*6.5+q1*1.2+s,v*6.5+q2*1.2,w*6.5+q3*1.2))*2.4;jt=max(0.,jt)       # jatos radiais
                rh=np.sqrt(x*x+y*y);oco=ss(.10,.42,r+.22*(b-.4))
                if fo==0:d=(lob-r)*2.0+(b-.42)*1.05+.38*jt*ss(.2,.9,r)
                elif fo==1:                                     # anel
                    q=np.sqrt((rh-.88-.10*q1)**2+(z*1.15)**2);d=(.21+.16*q2+.10*pn(u*3+s,v*3,1.)-q)*3.1+(b-.42)*1.15+.30*jt*ss(.75,1.2,rh);oco=ss(.30,.62,rh+.15*(b-.4))
                elif fo==2:                                     # jato duplo
                    ab=abs(w);q=rh/(.10+.40*abs(z)**1.15+.05);d=(1.02-q)*.95+(b-.42)*1.25-ss(.80,1.38,abs(z)+.25*q2)*1.5+.25*jt;oco=1.
                else:                                           # espiral
                    an=np.arctan2(y,x);br=.5+.5*np.cos(2*an-5.2*np.log(rh+.12)+2.2*q1);d=(br-.42)*1.7-abs(z)*(4.2+2.*rh)+(b-.42)*1.0+.55*ss(.35,.05,r)-ss(.95,1.38,rh+.2*q2)*1.6+.25;oco=1.
                d=min(d,1.4)*oco
                D[i,j,k]=max(0.,d)*ss(1.43,1.28,r)
                C[i,j,k]=min(1.,max(0.,.5+1.45*fbm(X*.95+s*2,Y*.95+5,Z*.95,2)+.32*pn(X*2.9,Y*2.9+s,Z*2.9)+.10*(r-.6)))
    return D,C
@njit(parallel=True,fastmath=True,cache=True)
def acende(D,ESC):
    """luz do miolo e luz de fora, com sombra propria"""
    N=len(D);A=np.zeros((N,N,N),np.float32);B=np.zeros((N,N,N),np.float32);h=2*ESC/N;c=(N-1)/2
    l=np.array([-.55,-.45,.70]);l/=np.sqrt((l*l).sum())
    for i in prange(N):
        for j in range(N):
            for k in range(N):
                if D[i,j,k]<=0 and (i+j+k)%1==0:pass
                x=i-c;y=j-c;z=k-c;r=np.sqrt(x*x+y*y+z*z)+1e-6;n=max(1,int(r/3.));t=0.
                for m in range(n):
                    q=m/n;t+=min(1.,D[int(c+x*q+.5),int(c+y*q+.5),int(c+z*q+.5)]*1.5)
                A[i,j,k]=np.exp(-t*r/n*h*6.5)
                t=0.
                for m in range(1,26):
                    a=int(i+l[0]*m*2.6);b=int(j+l[1]*m*2.6);d=int(k+l[2]*m*2.6)
                    if a<0 or b<0 or d<0 or a>=N or b>=N or d>=N:break
                    t+=min(1.,D[a,b,d]*1.5)
                B[i,j,k]=np.exp(-t*2.6*h*6.)
    return A,B
def molde(sd,ach=1.,fo=0):
    f=f'vol{sd}.npy'
    if not os.path.exists(f):
        D,C=assa(N,ESC,float(sd),ach,fo);A,B=acende(D,ESC);np.save(f,(np.stack([D/1.4,C,A,B],-1).clip(0,1)*255+.5).astype('u1'))
    return np.load(f,mmap_mode=None)
@njit(fastmath=True,cache=True,inline='always')
def dens(V,N,X,Y,K):
    if X<0 or Y<0 or K<0 or X>=N-1.01 or Y>=N-1.01 or K>=N-1.01:return 0.
    x0=int(X);y0=int(Y);z0=int(K);fx=X-x0;fy=Y-y0;fz=K-z0
    a=(V[x0,y0,z0,0]*(1-fz)+V[x0,y0,z0+1,0]*fz)*(1-fy)+(V[x0,y0+1,z0,0]*(1-fz)+V[x0,y0+1,z0+1,0]*fz)*fy
    b=(V[x0+1,y0,z0,0]*(1-fz)+V[x0+1,y0,z0+1,0]*fz)*(1-fy)+(V[x0+1,y0+1,z0,0]*(1-fz)+V[x0+1,y0+1,z0+1,0]*fz)*fy
    return (a*(1-fx)+b*fx)*1.4/255.
@njit(parallel=True,fastmath=True,cache=True)
def marcha(V,ESC,o,M,f,c,R,g,PT,Z,im,Tr,par,ruid,usa,fino):
    """im (h,w,3) e Tr (h,w) em meia tela; frente para tras. par: limiar, opac, nucleo, fora, brilho_borda, detalhe, passos, tempo, quente rgb"""
    h,w=Tr.shape;N=V.shape[0];th,op,nu,fo,bo,de,ns,tp,q0,q1,q2=par;nc=len(PT)-1;R2=(R*ESC)**2;S=.5*N/ESC;NP=int(ns);rel=2.1+1.1*fino
    for j in prange(h):
        for i in range(w):
            if usa[j,i]==0:continue
            a=(i*2+1-w)/f;b=(j*2+1-h)/f;dx=M[0,0]*a+M[1,0]*b+M[2,0];dy=M[0,1]*a+M[1,1]*b+M[2,1];dz=M[0,2]*a+M[1,2]*b+M[2,2];l=np.sqrt(dx*dx+dy*dy+dz*dz);dx/=l;dy/=l;dz/=l
            ox=o[0]-c[0];oy=o[1]-c[1];oz=o[2]-c[2];B=ox*dx+oy*dy+oz*dz;C=ox*ox+oy*oy+oz*oz-R2;q=B*B-C
            if q<=0:continue
            q=np.sqrt(q);t0=max(.4,-B-q);t1=min(-B+q,Z[j,i]*l)
            if t1<=t0:continue
            dt=2*R*ESC/NP;t=t0+dt*ruid[j&63,i&63];T=1.;r_=g_=b_=0.
            while t<t1 and T>.012:
                x=(ox+dx*t)/R;y=(oy+dy*t)/R;z=(oz+dz*t)/R
                if g!=0:
                    rr=np.sqrt(x*x+y*y);an=g*max(0.,1.35-rr);ca=np.cos(an);sa=np.sin(an);x,y=x*ca-y*sa,x*sa+y*ca
                X=x*S+N*.5-.5;Y=y*S+N*.5-.5;K=z*S+N*.5-.5
                if X<0 or Y<0 or K<0 or X>=N-1.01 or Y>=N-1.01 or K>=N-1.01:t+=dt;continue
                x0=int(X);y0=int(Y);z0=int(K);fx=X-x0;fy=Y-y0;fz=K-z0
                D=0.;Cc=0.;A=0.;E=0.
                for u in range(2):
                    wu=fx if u else 1-fx
                    for v in range(2):
                        wv=wu*(fy if v else 1-fy)
                        for s in range(2):
                            ww=wv*(fz if s else 1-fz)/255.;p=V[x0+u,y0+v,z0+s];D+=ww*p[0];Cc+=ww*p[1];A+=ww*p[2];E+=ww*p[3]
                D*=1.4;Do=D
                if D>th*.6:
                    if de>0:n_=pn(x*17,y*17+tp,z*17)+.5*pn(x*37,y*37,z*37-tp);D+=de*n_
                    hi=0.
                    if fino>0:hi=pn(x*71+n_,y*71,z*71)+.6*pn(x*150,y*150+n_,z*150);D+=.07*hi
                    d=ss(th,th+.42,D)
                    if d>0:
                        nr=min(1.,(t-.4)/max(3.,.34*R));nr=nr*nr;al=1-np.exp(-d*op*(1+1.8*fino)*dt/R*nr);k=min(.9999,max(0.,Cc+.05*(D-.6)))*nc;k=min(nc-.0001,max(0.,k+fino*(.10*hi+.10*n_)));ki=int(k);fk=k-ki;c0=PT[ki,0]*(1-fk)+PT[ki+1,0]*fk;c1=PT[ki,1]*(1-fk)+PT[ki+1,1]*fk;c2=PT[ki,2]*(1-fk)+PT[ki+1,2]*fk
                        lum=(fo*(.10+1.05*E)+nu*A*1.6)*max(.30,1+.35*hi+.45*n_*fino)*max(.38,min(1.75,1.06+rel*(Do-dens(V,N,X-.55*3.4,Y-.45*3.4,K+.70*3.4)+.5*(Do-dens(V,N,X-.55*1.5,Y-.45*1.5,K+.70*1.5)))));br=bo*(1-d)**2;ho=nu*A*A*A
                        k_=T*al;r_+=k_*(c0*(lum+br)+q0*ho);g_+=k_*(c1*(lum+br)+q1*ho);b_+=k_*(c2*(lum+br)+q2*ho);T*=1-al
                t+=dt
            im[j,i,0]=im[j,i,0]*T+r_;im[j,i,1]=im[j,i,1]*T+g_;im[j,i,2]=im[j,i,2]*T+b_;Tr[j,i]*=T
RU=np.random.default_rng(3).random((64,64)).astype('f4')
