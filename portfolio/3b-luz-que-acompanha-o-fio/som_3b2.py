from mesa import *
F=lambda f:f/30;N=int(450/30*SR);m=le('m/s1.mp3')
y=m.mean(0);o=librosa.onset.onset_strength(y=y,sr=SR,hop_length=256);t=np.arange(len(o))*256/SR;b=60/106.09
best=max(((np.interp(np.arange(p,11,60/q),t,o).mean(),q,p) for q in np.arange(105.8,106.4,.05) for p in np.arange(0,.57,.006)));_,bpm,ph=best;print('grade',best)
alvo=30*60/17;k=bpm/alvo                          # k: segundos de música por segundo de vídeo
B=17/30                                            # batida no vídeo; batida 0 no quadro 4
def tr(b0,n):                                      # trecho da música em batidas
    a=ph+b0*60/bpm;L=int(n*B*SR);i=(a+np.arange(L)/SR/k)*SR
    return np.stack([np.interp(i,np.arange(m.shape[1]),c,left=0,right=0) for c in m])
out=np.zeros((2,N+SR));c=int(.012*SR)
def cola(b0,n,d):
    x=tr(b0-c/SR/B,n+2*c/SR/B);x[:,:2*c]*=np.linspace(0,1,2*c);x[:,-2*c:]*=np.linspace(1,0,2*c);i=int((4/30+d*B)*SR)-c;j=max(0,-i);x=x[:,j:];i=max(i,0);x=x[:,:out.shape[1]-i];out[:,i:i+x.shape[1]]+=x
cola(-.2353,16.2353,-.2353);cola(12,4,16);cola(16,12,20)
r=[int(round(rm(out[:,int((4/30+i*B)*SR):int((4/30+(i+1)*B)*SR)]))) for i in range(26)];print('nível por batida',r)
# começo íntimo mas audível no celular
g=np.interp(np.arange(out.shape[1])/SR,[0,F(4),F(38),F(72)],[11,10,4,0]);out*=10**(g/20)
M=Mesa(15,EQ(out[:,:N],-2,2),-17.);p=M.p
p('respirar_1',F(17),acima=-3)                                              # a luz vai embora
p('pincelada_3',F(74),acima=-4,dur=1.1,al='ini',ent=.10,sai=.2)            # close do pincel
p('pincelcurta_1',F(110),acima=-8,ent=.03,sai=.15);p('pincelcurta_3',F(127),acima=-4,ent=.03,sai=.15)   # pincel na mecha
p('brilho_3',F(150),db=-20);p('brilho_1',F(174),db=-17)                    # a luz desce
for n,f,g_,pn in(('cabelo_3',236,-11,-.25),('cabelo_0',262,-12,.25),('cabelo_2',294,-16,-.2)):p(n,F(f),db=g_,pan=pn)
p('respirar_2',F(309),db=-14);p('brilho_3',F(331),db=-22);p('pote_3',F(367),db=-15)
M.fecha('../sa/final_v2.wav',fim=.35)
