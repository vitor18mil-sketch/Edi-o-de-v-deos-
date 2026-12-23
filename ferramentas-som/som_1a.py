from mesa import *
B=14/30;Q=lambda f:f/30.;R=26*B;m=le('m/r2.mp3');k=(60/B)/128.;f0=.040-.004
idx=(np.arange(21*SR)/SR*k+f0-60/128)*SR                               # batida 1 do vídeo = batida 0 da música: a explosão cai na lavagem e o fim é o fim dela
mus=np.stack([np.interp(idx,np.arange(m.shape[1]),c,left=0,right=0) for c in m]);mus=EQ(mus,-2,2);mus*=1+.55*np.clip((9*B-np.arange(mus.shape[1])/SR)/.05,0,1);mus=respiro(mus,24*B,28*B,.75)
M=Mesa(21,mus)
M.p('fitarolo_3',Q(17),db=-13,al='fim');M.p('grave_3',Q(17),db=-9);M.p('ar2_0',Q(42),db=-18)
M.p('fitarolo_0',Q(126),db=-16,al='fim');M.p('esponja_1',4.26,acima=-5,dur=1.3,al='ini',ent=.05);M.p('pincelar_3',5.64,acima=-6,dur=1.3,al='ini',ent=.05)
M.p('secagem_2',7.02,acima=-6,dur=.88,al='ini',ent=.05);M.p('politriz_2',7.95,acima=-5,dur=1.8,al='ini',ent=.12,sai=.2);M.p('fitarolo_2',Q(294),db=-16,al='fim');M.p('pincelar_1',9.95,acima=-6,dur=1.15,al='ini',ent=.05)
M.p('fitapuxa_3',Q(392),db=-8,al='fim',ini=.35,ent=.05);M.p('grave_0',Q(392),db=-5);M.p('ar_3',35*B,db=-15);M.p('farol_1',37*B+.35,db=-14);M.p('farol_1',Q(550),db=-10,semi=-2);M.p('grave_1',Q(551),db=-9);M.p('fitacola_0',Q(554),db=-15)
M.fecha('../pa/som/final_novo.wav',fim=.15)
