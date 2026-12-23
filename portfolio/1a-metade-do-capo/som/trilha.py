# trilha própria 128,57 BPM (14 quadros por batida) + efeitos CC0 no quadro
import sys;sys.path.insert(0,'.')
src=open('../pf/som/trilha.py').read();ini=src[:src.index("bat,bx,mel,pd_=Z()")].replace("DUR=22.0","DUR=21.0").replace("BT=.5","BT=14/30")
exec(ini)
from tempo import C,B
Q=lambda f:f/30.;I={c[0]:Q(c[2]*B) for c in C}
def hoover(m,d,br=1.):                                   # baixo rasgado, estilo automotivo
    t=T(d);f=nota(m);x=serra(f,d,(-.22,-.08,.0,.09,.21))+.5*np.sign(np.sin(2*np.pi*f/2*t));lf=.5+.5*np.sin(2*np.pi*t/(BT/2)-1.2);a=fil(x,380);b=fil(x,1700*br);y=a*(1-lf*.7)+b*lf*.7;return np.tanh(1.7*y)*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.03)
def sino(m,d=.6):
    t=T(d);f=nota(m);return (np.sin(2*np.pi*f*t+2.2*np.sin(2*np.pi*f*1.41*t)*np.exp(-t*9)))*np.exp(-t*6.5)*np.minimum(1,t/.002)
def caixa():
    t=T(.24);return np.tanh((np.sin(2*np.pi*(185*t+30*np.exp(-t*30)))*np.exp(-t*20)*.8+fil(rng.standard_normal(len(t)),1500,'high')*np.exp(-t*16)*.55)*1.5)
bat,bx,mel,pd_=Z(),Z(),Z(),Z();K,CL,SN=kick(),clap(),caixa();kicks=[]
raiz=[41,41,44,39,41,41,36,39,41,44,41,41]               # Fá menor, 1 por compasso
ac={41:(53,56,60,63),44:(51,56,60,63),39:(51,55,58,63),36:(51,55,60,63)}
for bt in range(45):
    tb=bt*BT;r=raiz[bt//4];s0=bt%4
    silencio=24<=bt<26;pausa=bt in(24,25);intro=bt<3;antes=3<=bt<9;proc=9<=bt<24;rev=28<=bt<39;puxando=26<=bt<28;fim=bt>=39
    if pausa:
        poe(pd_,pad(ac[41],BT*1.02,420),tb,.16);continue
    if puxando:
        for k in range(4):poe(bat,hat(),tb+k*BT/4,.05+.02*k);continue_=0
        if bt==27:
            for k in range(8):poe(bat,SN,tb+k*BT/8,.10+.045*k)
        continue
    forte=1. if (proc or rev or fim or intro) else .8
    if antes:                                            # meia velocidade: tensão
        if s0 in(3,):poe(bat,SN,tb,.55)
        if s0 in(1,):poe(bat,K,tb,.95);kicks.append(tb)
        for k in range(2):poe(bat,hat(),tb+k*BT/2,.08)
        poe(bx,sub808(r-12,BT*.95),tb,.55);poe(mel,sino((60,63,68,67,63,60)[bt-3]+0,.9),tb,.17,.3*(-1)**bt);continue
    poe(bat,K,tb,1.*forte);kicks.append(tb)
    if s0%2==1:poe(bat,CL,tb,.45);poe(bat,SN,tb,.30)
    poe(bat,hat(ab=1),tb+BT/2,.17,.2)
    for k in range(4):
        if rng.random()<.9:poe(bat,hat(),tb+k*BT/4+(.010 if k%2 else 0),.06+.05*rng.random(),-.25)
    if not(fim and bt==44):
        for k,g in((.0,.0),(.25,.9),(.5,1.),(.75,.75)):
            if g:poe(bx,hoover(r-12+(12 if (k==.75 and s0==3) else 0),BT*.23,1.6 if rev else 1.),tb+k*BT,.36*g)
        poe(bx,sub808(r-12,BT*.9),tb,.46)
        arp=ac[r]
        for k in range(4):
            if (bt*4+k)%16 in(0,3,6,10,12,14):poe(mel,sino(arp[(bt*3+k)%4]+12,.5),tb+k*BT/4,.15 if rev or fim else .10,.5*np.sin(bt*4+k))
    if s0==0 or bt in(28,39):poe(pd_,pad(ac[r],BT*4.02 if bt+4<=45 else BT*(45-bt),2100 if rev else 1100),tb,.17 if rev or fim else .11)
poe(bat,K,44*BT,1.);poe(bat,CL,44*BT,.6);poe(mel,pad(ac[41],BT,2400),44*BT,.22)
for a in(20.,):
    for k in range(4):poe(bat,SN,(a+k*.25)*BT,.12+.09*k)
side=np.ones(N)
for k in kicks:
    i=int(k*SR);n=int(.20*SR);e=1-.78*(1-np.linspace(0,1,n))**1.5;m=min(n,N-i);side[i:i+m]=np.minimum(side[i:i+m],e[:m])
mel=Pedalboard([Delay(BT*.75,.32,.25),Reverb(room_size=.6,wet_level=.24,dry_level=.82)])(mel.astype(np.float32),SR);pd_=Pedalboard([Chorus(mix=.35),HighpassFilter(170),Reverb(room_size=.75,wet_level=.35,dry_level=.7)])(pd_.astype(np.float32),SR)
bat=Pedalboard([Compressor(-16,3,6,90),Reverb(room_size=.2,wet_level=.06,dry_level=.96)])(bat.astype(np.float32),SR);bx=Pedalboard([Distortion(6),LowpassFilter(2600),Gain(-6)])(bx.astype(np.float32),SR)
mus=bat*.85+bx*.72*side+(mel*1.6+pd_*1.5)*side
exec(src[src.index("def carrega(n)"):src.index("ef('impacto',.27")])
R=26*14/30
ef('impacto',0.,.7,-21,0);ef('cola',Q(9),.35,-16,s=.05);ef('desenrola',Q(8),.42,-17,a=.02,s=.05);ef('boom',Q(17),1.2,-19,0);ef('woosh2',Q(37),.45,-23)
ef('boom',Q(42),1.3,-20,0,vel=.8);ef('rasga',Q(43),.35,-24);ef('woosh2',Q(83),.4,-25);ef('escova',Q(88),.62,-30,a=.03)
ef('desenrola',Q(119),.45,-18,a=.02,s=.08);ef('escova2',I['espuma']+.12,1.25,-23,a=.05);ef('bolhas',I['espuma']+.1,1.2,-29)
ef('escova',I['pincel'],1.35,-24,a=.03);ef('bolhas',I['pincel'],1.2,-31);ef('pano',I['pano'],.92,-22,a=.03)
ef('politriz',I['poli']+.02,1.84,-20,a=.10,s=.10);ef('woosh2',I['poli']-.12,.5,-24)
ef('desenrola',I['dentro1']-.22,.45,-19,a=.02,s=.08);ef('escova',I['dentro1']+.15,1.25,-24,1.0,a=.03,vel=1.12)
ef('sub',I['puxa'],.9,-22,0);ef('riser',I['puxa']+.1,R-I['puxa']+.80,-24,None,a=.5,s=.04)
ef('cola',Q(364-3),.30,-22);ef('fita',Q(364+6),1.12,-15,a=.05,s=.05);ef('rasga',Q(364+39),.45,-16,a=.004)
ef('boom',R+2*BT,1.6,-15,0);ef('impacto',R+2*BT,.9,-19,0,vel=.8)
ef('brilho',Q(364+86),1.5,-21,s=.5);ef('woosh',Q(364+84),.8,-22);ef('boom',I['carro'],1.2,-19,0);ef('woosh2',I['farol']-.08,.45,-24);ef('luzes',I['farol']+.35,.75,-21,a=.25,s=.05)
ef('chave',Q(546+4),.35,-15);ef('boom',Q(546+5),1.6,-16,0);ef('cola',Q(546+8),.3,-20);ef('brilho',Q(546+12),1.3,-26,s=.5)
ini2=src[src.index("duck=np.ones(N)"):].replace("som/final.wav","som/final.wav").replace("mix[:,-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))**1.3","mix[:,-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))**1.2")
ini2=ini2.replace('-3.0/20','-4.3/20').replace('range(6)','range(9)');exec(ini2)
