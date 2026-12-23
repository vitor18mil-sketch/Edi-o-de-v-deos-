# cabelo 3D de costas: mechas -> fios, cor por melanina (mecha iluminada = menos melanina)
import numpy as np
def sm(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
import os
AC=float(os.environ.get('AC',1));JA=float(os.environ.get('JA',.16));JT=.05*AC;JQ=np.random.default_rng(79).normal(0,1,900)
def fios(NM=300,NF=130,P=56,seed=4,t=0.,bal=0.,comp=.60):
    """NM mechas, NF fios por mecha, P pontos. Devolve pos[N,P,3], s[P], mecha[N], luz por mecha"""
    r=np.random.default_rng(seed);s=np.linspace(0,1,P)
    # --- mechas: azimute (0 = costas), camada (0 dentro, 1 fora)
    phi=np.linspace(-1.,1.,NM)+r.normal(0,.02,NM);phi=np.sign(phi)*np.abs(phi)**1.05*2.05
    cam=r.random(NM)**.55;L=comp*(1-.10*np.abs(phi)/2.05)*(.90+.12*r.random(NM))*(.86+.14*cam)
    fase=r.uniform(-1.5,1.5,NM)+np.abs(phi)*1.4;amp=.007+.007*r.random(NM);freq=1.7+.22*r.normal(0,1,NM)
    luz=np.clip(r.random(NM)*1.5-.45,0,1)*(.45+.55*cam)
    M=np.repeat(np.arange(NM),NF);N=len(M);S=s[None]
    # espalhamento do fio na mecha (seção elíptica), afina na ponta
    u=r.normal(0,1,(N,2));u/=np.maximum(1,np.linalg.norm(u,axis=1,keepdims=True)/1.9)
    ph=(phi[M]+u[:,0]*.030)[:,None];cm=(cam[M]+u[:,1]*.16)[:,None]
    Lf=(L[M]*(1+.035*r.normal(0,1,N)-.10*r.random(N)**5))[:,None]
    d=S*(Lf+.17)                                   # distância percorrida a partir da risca
    # --- parte 1: arco sobre a cabeça; parte 2: caimento
    A,B,C=.083,.100,.115;arc=(.178*(1+JA*np.random.default_rng(77).normal(0,1,NM)[M]+.03*np.random.default_rng(78).normal(0,1,N)))[:,None];kk=.034;q=kk*np.logaddexp(0,(d-arc)/kk);a=(d-q)/arc*np.pi/2;a=np.clip(a,0,np.pi/2)
    R=1+.10+.13*cm
    ex=A*R;ey=B*R;ez=C*(1+.05+.09*cm)
    sa=np.sin(a);ca=np.cos(a)
    vol=1+.34*sm(q,0,.17)-.16*sm(q,.24,.50)
    x=ex*np.sin(ph)*sa*vol+np.sign(ph)*.003;y=-ey*np.cos(ph)*sa*(1+.05*sm(q,0,.05)+.05*sm(q,0,.05)*(1-AC)-.22*(1-.55*AC)*sm(q,.02-.03*AC,.13+.11*AC+JT*JQ[M][:,None])+(.16-.10*AC)*sm(q,.13+.10*AC,.32));z=ez*ca-q
    # --- ondas da mecha (em conjunto) + torção
    w=sm(d,.12,.34);k=2*np.pi*freq[M][:,None]*(d-.12)/.42+fase[M][:,None]
    A_=amp[M][:,None]*w*(1+.35*S)*1.25
    nx,ny=np.cos(ph),np.sin(ph)
    x+=np.sign(ph)*A_*np.sin(k)*nx+A_*.55*np.cos(k)*np.sin(ph);y+=A_*np.sin(k)*ny*.8-A_*.55*np.cos(k)*np.cos(ph)
    # torção do fio em volta da mecha
    af=.0056*(1-.80*sm(S,.62,1.))*(.35+.65*sm(d,.03,.2));tw=k*.55
    o1=u[:,:1]*np.cos(tw)-u[:,1:]*np.sin(tw);o2=u[:,:1]*np.sin(tw)+u[:,1:]*np.cos(tw);g=sm(d,.06,.2)
    x+=af*o1*nx*g;y+=af*o2*.8*g
    rz=(.0022*sm(d,.0,.05)*(1-.5*sm(d,.1,.25)))*r.normal(0,1,(N,1));x+=rz*nx*np.sin(d*17+u[:,:1]*3);z+=rz*1.2*np.cos(d*13+u[:,1:]*4)
    # rebeldia fina: ondinha própria e fios soltos
    f1=r.uniform(0,6.28,(N,3));e=(.0007+.0045*(r.random(N)**9))[:,None]*sm(d,.03,.25)
    x+=e*np.sin(d*34+f1[:,:1]);y+=e*np.sin(d*29+f1[:,1:2]);z+=e*.5*np.sin(d*41+f1[:,2:])
    # balanço: atraso cresce até a ponta
    if bal:
        at=q*7.5;x+=bal*sm(q,0,.42)**1.2*np.sin(t-at+.25*cam[M][:,None])*.055;y+=bal*sm(q,0,.42)*np.cos(t*.9-at)*.012
    return np.stack([x,y,z],-1).astype('f4'),d.astype('f4'),M,luz,cam,phi
