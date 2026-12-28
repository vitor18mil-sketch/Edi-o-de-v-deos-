# o mundo do livro em pontos: casa, campo, ciclone, estrada, papoulas e cidade.  Cores em BGR.
from pontos import *
CZ=lambda v:np.array([v*1.10,v*1.0,v*.94])                       # cinza frio
def casa(N,M=None,passo=.050,cor=0.,luzj=1.6,t=.058,bri=1.):
    # casa de fazenda: frente em -y. M=(3x3,desloc). cor 0 = cinza, 1 = madeira pintada
    r=np.random.default_rng(7);L,F,A,C=1.0,.8,1.15,.75;ps=[];mix=lambda a,b:np.array(a)*(1-cor)+np.array(b)*cor
    def add(P,c,T=t,k=None,b=.95):ps.append((P,c,T,k,b))
    par=mix(CZ(.98),(.86,.98,1.04));tel=mix(CZ(.50),(.16,.20,.62))
    def parede(o,u,v,n):
        P,a,b=placa(o,u,v,passo,r);z=P[:,2];rip=.80+.20*(np.floor(z/.10)%2);c=(luz(n)*rip*(.88+.24*r.random(len(P))))[:,None]*par;return P,c
    for o,u,v,n in(((-L,-F,0),(2*L,0,0),(0,0,A),(0,-1,0)),((L,-F,0),(0,2*F,0),(0,0,A),(1,0,0)),((-L,F,0),(0,-2*F,0),(0,0,A),(-1,0,0)),((L,F,0),(-2*L,0,0),(0,0,A),(0,1,0))):
        P,c=parede(o,u,v,n)
        if n[1]==-1:c=c[(k:=~((np.abs(P[:,0])<.17)&(P[:,2]<.72)|(np.abs(np.abs(P[:,0])-.58)<.17)&(np.abs(P[:,2]-.62)<.21)))];P=P[k]
        if n[0]!=0:c=c[(k:=~((np.abs(np.abs(P[:,1])-.38)<.14)&(np.abs(P[:,2]-.62)<.21)))];P=P[k]
        add(P,c)
    for s in(-1,1):                                                   # empenas
        P,a,b=placa((s*L,-F,A),(0,2*F,0),(0,0,C),passo,r);k=b*C<C*(1-np.abs(2*a-1));P=P[k];add(P,(luz((s,0,0))*(.80+.20*(np.floor(P[:,2]/.10)%2)))[:,None]*par);
    for s in(-1,1):                                                   # telhado
        e=.14;P,a,b=placa((-L-e,s*(F+e),A-e*C/F),(2*L+2*e,0,0),(0,-s*(F+e),C+e*C/F),passo,r);n=np.array([0,s*C,F]);n=n/np.linalg.norm(n);c=(luz(n,amb=.30)*(.72+.42*((np.floor(b*13)+np.floor(a*24+.5*(np.floor(b*13)%2)))%2))*(.85+.3*r.random(len(P))))[:,None]*tel*1.5;add(P,c)
        P,a,b=placa((-L-e,s*(F+e),A-e*C/F),(2*L+2*e,0,0),(0,0,.05),passo*.7,r);add(P,CZ(.75)*(1-cor)+cor*np.array([.80,.88,.92]))
    for x,z,l,h in((-.58,.62,.15,.19),(.58,.62,.15,.19)):              # janelas acesas da frente
        P,a,b=placa((x-l,-F-.01,z-h),(2*l,0,0),(0,0,2*h),passo*.62,r);g=(np.abs(a-.5)<.07)|(np.abs(b-.5)<.06);c=np.where(g[:,None],par*.35,luzj*mix((.86,.95,1.05),(.30,.72,1.15)));add(P,c,t*.72,None)
        for q in((x-l-.03,z-h-.03,2*l+.06,0),(x-l-.03,z+h+.03,2*l+.06,0),(x-l-.03,z-h,0,2*h),(x+l+.03,z-h,0,2*h)):P,_,_=placa((q[0],-F-.03,q[1]),(q[2]+.001,0,0),(0,0,q[3]+.001),passo*.6,r);add(P,CZ(.95)*(1-cor)+cor*np.array([.9,.95,1.]),t*.8)
    for s in(-1,1):
        for y in(-.38,.38):P,a,b=placa((s*(L+.01),y-.12,.43),(0,.24,0),(0,0,.38),passo*.62,r);g=(np.abs(a-.5)<.08)|(np.abs(b-.5)<.06);add(P,np.where(g[:,None],par*.35,luzj*.8*mix((.86,.95,1.05),(.30,.72,1.15))),t*.72)
    P,a,b=placa((-.15,-F-.01,0),(.30,0,0),(0,0,.70),passo*.7,r);add(P,np.where(((np.abs(a-.84)<.06)&(np.abs(b-.48)<.04))[:,None],1.5,mix(CZ(.22),(.10,.16,.34))),t*.8)
    P,a,b=placa((-L,-F-.55,.02),(2*L,0,0),(0,.55,0),passo,r);add(P,CZ(.36)*(1-cor)+cor*np.array([.24,.34,.44]))      # varanda
    for x in(-.96,-.33,.33,.96):
        for q in(0,1):P,_,_=placa((x-.03,-F-.52+q*.05,0),(.06,0,0),(0,0,.86),passo*.6,r);add(P,CZ(.85)*(1-cor)+cor*np.array([.85,.92,.96]))
    P,a,b=placa((-L-.08,-F-.62,.84),(2*L+.16,0,0),(0,.64,.20),passo,r);add(P,(.9*(.72+.42*((np.floor(b*5)+np.floor(a*24))%2)))[:,None]*tel*1.5)
    P,_,_=placa((-L-.08,-F-.62,.80),(2*L+.16,0,0),(0,0,.05),passo*.6,r);add(P,CZ(.9)*(1-cor)+cor*np.array([.85,.92,.96]))
    for o,u,n in(((.45,.10,1.35),(.22,0,0),(0,-1,0)),((.67,.10,1.35),(0,.22,0),(1,0,0)),((.45,.32,1.35),(0,-.22,0),(-1,0,0))):P,a,b=placa(o,u,(0,0,.85),passo*.8,r);add(P,(luz(n,amb=.35)*(.75+.4*(np.floor(P[:,2]/.07)%2)))[:,None]*mix(CZ(.6),(.30,.36,.62)))
    for P,c,T,k,b in ps:
        c=np.broadcast_to(c,(len(P),3))*(bri if k is not None or b<2 else 1)
        if M is not None:P=P@M[0].T+M[1]
        N.poe(P,c,T*(M[2] if M is not None and len(M)>2 else 1),k,None,1,b)
def gira(rx,ry,rz):
    c,s=math.cos,math.sin;X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]);return Z@Y@X
def rel(x,y):return .16*np.sin(x*.55+1)*np.sin(y*.42)+.07*np.sin(x*1.7+y*.8)
