from mesa import *
F=lambda f:f/30;DUR=22;N=DUR*SR;m=le('m/sal0.mp3');ph,q=.04,60/120.05;c=int(.01*SR)
e=[round(rm(m[:,int(i*.25*SR):int((i+1)*.25*SR)])) for i in range(60,84)];print('fim da música, a cada 0,25 s desde 15 s',e)
def tr(b0,b1,pre=0):   # trecho em batidas, encaixado em 0,5 s por batida
    L=int((b1-b0)*.5*SR);i=(ph+b0*q)*SR+(np.arange(-pre,L+pre))*(q/.5);return np.stack([np.interp(i,np.arange(m.shape[1]),x,left=0) for x in m])
out=np.zeros((2,N+SR))
def cola(b0,b1,d):
    x=tr(b0,b1,c);x[:,:2*c]*=np.linspace(0,1,2*c);x[:,-2*c:]*=np.linspace(1,0,2*c);i=int(d*.5*SR)-c;j=max(0,-i);x=x[:,j:];i=max(i,0);x=x[:,:out.shape[1]-i];out[:,i:i+x.shape[1]]+=x
cola(0,24,0);out[:,:c]=tr(0,1)[:,:c];cola(16,37,24)
mus=EQ(out[:,:N],-1,2);hp=sosfiltfilt(butter(2,170,'high',output='sos',fs=SR),mus);w=np.zeros(N);w[int(F(408)*SR):int(F(433)*SR)]=1;w=uniform_filter1d(w,int(.05*SR));print('antes',[round(rm(mus[:,int(t*SR):int((t+.5)*SR)])) for t in(13,13.5,14,14.5)],'sem grave',[round(rm(hp[:,int(t*SR):int((t+.5)*SR)])) for t in(13,13.5,14,14.5)])
mus=mus*(1-w)+hp*w*1.5      # só o grave some quando a luz começa a passar no cabelo
M=Mesa(DUR,mus,-16.5);p=M.p
p('fs_torneira',F(240),acima=-6,al='x',ini=4,dur=2.05,ent=.10,sai=.18,hp=140)
p('fs_secador',F(298),acima=-9,al='x',ini=4,dur=4.1,ent=.20,sai=.25,hp=140)
M.fecha('../sb/final.wav',fim=.4,duck=.15)
