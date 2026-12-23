from mesa import *
m=le('m/e2.mp3');u=.5;f0=.036-.004;S=lambda b:int((f0+b*u)*SR);N=22*SR
mus=np.zeros((2,N));c=int(.012*SR);x=int(15.5*SR)                      # emenda de 8 batidas escondida no impacto do "fica assim"
a=m[:,S(6):S(6)+x+c].copy();b=m[:,S(29)-c:][:,:N-x+c].copy();a[:,-c:]*=np.linspace(1,0,c);b[:,:c]*=np.linspace(0,1,c)
mus[:,:x+c]+=a;mus[:,x-c:x-c+b.shape[1]]+=b;mus=EQ(mus,-4,4);mus=respiro(mus,0.,2.,1.0);mus=respiro(mus,14.5,15.5)
q=int(21.5*SR);w=np.zeros((2,2*SR));w[:,:SR]=mus[:,q-SR:q]*np.linspace(0,1,SR)**2;w=Pedalboard([Reverb(room_size=.7,damping=.4,wet_level=.9,dry_level=0.)])(w.astype('f4'),SR)[:,SR:SR+N-q];d=int(.03*SR);mus[:,q-d:q]*=np.linspace(1,0,d);mus[:,q:]=w*1.4*np.exp(-np.arange(N-q)/SR*4)
M=Mesa(22,mus)
M.p('grave_3',.28,db=-7);M.p('ar2_0',1.98,db=-20)
M.p('rodaesc_1',2.04,acima=-5,dur=1.4,al='ini',ent=.05);M.p('espuma_3',3.50,acima=-4,dur=1.0,al='ini',ent=.06,sai=.15);M.p('enxague_2',4.50,acima=-4,dur=1.42,al='ini',ent=.05,sai=.2)
M.p('luva_2',6.08,acima=-6,dur=1.35,al='ini',ent=.05);M.p('secagem_2',7.52,acima=-6,dur=1.4,al='ini',ent=.05)
M.p('aspira_3',9.0,acima=-5,dur=1.45,al='ini',ent=.08,sai=.18);M.p('pincelar_1',10.52,acima=-6,dur=1.35,al='ini',ent=.05);M.p('pincelar_3',12.05,acima=-7,dur=1.1,al='ini',ent=.05,semi=-3,lp=7000);M.p('pano_3',13.27,acima=-6,dur=1.1,al='ini',ent=.05)
M.p('ar_2',15.40,db=-15);M.p('grave_0',15.5,db=-5);M.p('ar_3',17.15,db=-15);M.p('grave_1',19.0,db=-9);M.p('toque_2',19.27,db=-18,lp=8000)
M.p('grave_1',21.5,db=-8);M.fecha('../pf/som/final_novo.wav',fim=.2)
