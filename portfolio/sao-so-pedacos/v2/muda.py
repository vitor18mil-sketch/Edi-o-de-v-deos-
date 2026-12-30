# gera filme2.py: as mesmas cenas do filme.py, com o tempo tirado dos toques medidos em "Cedar Shed"
s=open('/home/user/Edi-o-de-v-deos-/portfolio/sao-so-pedacos/filme.py').read()
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
t("B=60/112*4;U=B/16;NF=int(round((B*12+.6)*FPS));K=.9","U=.13;NF=567;K=.9;VIRA=13.815")
t("T=lambda b,u=0:(b-1)*B+u*U","""# cada cena: passo do roteiro -> instante do toque na musica (s)
EV={1:{0:0,1:.137,2:.245,3:.352,4:.458,5:.556,6:.662,7:.767,8:.875,14:1.42,15:1.84,16:2.264},
 2:{0:2.264,4:2.485,6:2.708,10:3.126,15:3.47,16:3.556},
 3:{0:3.556,3:3.976,6:4.194,8:4.42,10:4.838,15:5.14,16:5.265},
 4:{0:5.265,2:5.474,3:5.689,4:5.80,6:5.912,8:6.121,15:6.87,16:6.995},
 5:{0:6.995,1:7.097,2:7.204,3:7.308,4:7.404,5:7.520,6:7.634,7:7.735,10:7.848,15:8.58,16:8.699},
 6:{0:8.699,1:8.806,2:8.914,3:9.021,4:9.120,5:9.236,6:9.343,7:9.451,10:9.564,15:10.31,16:10.403},
 7:{0:10.403,1:10.51,2:10.626,3:10.73,4:10.832,5:10.94,6:11.053,16:11.697},
 8:{0:11.697,2:11.80,4:11.903,6:12.124,8:12.333,10:12.547,16:12.974},
 9:{0:12.974,1:13.03,2:13.073,3:13.12,4:13.21,5:13.30,6:13.407,7:13.47,8:13.56,9:13.65,10:13.74,16:VIRA},
 10:{0:VIRA,6:15.097,16:15.098},11:{0:15.098,6:15.518,10:15.518,16:17.234},12:{0:17.234,16:20}}
def T(b,u=0):k=EV[b];return float(np.interp(u,list(k),list(k.values())))
INI=[T(b) for b in range(1,13)]
# toques em que nenhuma peca entra: a imagem inteira pulsa de leve
PUL=[(.662,.5),(.767,.6),(.875,.7),(.985,.5),(1.84,.9),(6.548,1),(8.266,1),(9.982,1),(11.262,1),(12.771,.9),(13.923,.25),(14.03,.28),(14.136,.3),(14.234,.32),(14.34,.34),(14.445,.36),(14.553,.4),(14.663,.4),(15.942,.4),(16.163,.55),(16.386,.45),(16.804,.55),(17.234,1),(17.648,.4),(17.872,.45),(18.1,.35)]""")
# abertura: 1 peca por nota da subida, e depois cada uma pisca de novo na sua nota
t("SOL=[('bal',735,470,690,.0,0,-1),('est',215,430,760,.0,4,-1),('xic',235,1500,580,-.12,0,1),('jan',850,1345,430,.0,6,1),('prato',700,1750,640,.25,10,1)]",
  "SOL=[('bal',735,470,690,.0,0,-1),('est',215,430,760,.0,2,-1),('xic',235,1500,580,-.12,1,1),('jan',850,1345,430,.0,3,1),('prato',700,1750,640,.25,4,1)]\nREP=dict(prato=.662,xic=.767,jan=.875,bal=1.84,est=1.84)")
t("        on,br,z=golpe(t,T(1,u) if u else -.045)\n","        on,br,z=golpe(t,T(1,u) if u else -.045)\n        if t>=REP[k]:_,br,z=golpe(t,REP[k],.7)\n")
# fim da serra e do cafe
t("dy=min(20,(1919.7*z0-1920)/2-1.5)","dy=max(-2,min(20,(1919.7*z0-1920)/2-1.5))",2)
t("z0=1.1-.085*out(d/1.9)","z0=1.1-.080*out(d/1.7)")
# baloes: continua a estrada de onde parou e sobe um grupo por nota, de baixo para cima
t("quadro('road',64+d*30,84),al('road_a'),mat(1.064+.03*d)","quadro('road',(t-T(4))*30,84),al('road_a'),mat(1.0+.03*(t-T(4)))")
t("    for k,u in enumerate((2,3,4,6,8)):\n","    for k in range(7):\n        u=k+1\n")
t("al('baloes_a')*((g>0)&((g-1)%5==k))","al('baloes_a')*lz(f'grupo({k})')")
t("def c5(t,cheio=0):","""def grupo(k):
    g=I('baloes_id',0);o=sorted(range(1,g.max()+1),key=lambda i:-np.where(g==i)[0].mean());n=[o[i] for i in range(len(o)) if i*7//len(o)==k];return np.isin(g,n).astype('f4')
def c5(t,cheio=0):""")
t("p=inn((t-T(6,2))/(6*U))","p=inn((t-T(6,1))/.62)")
# mar: 8 ondas, uma por nota do repique
i=s.index("    ys=((545,1),(985,2),(1290,3))");j=s.index("            P=M.copy();P[1,2]+=(1-out((t-T(6,u))/.2))*46")
s=s[:i]+"""    ys=[300,545,790,985,1140,1290,1560];L=[]
    for k in range(8):
        a=1 if k==0 else onda(ys[k-1],k);b=0 if k==7 else onda(ys[k]+6,k+1);L.append((a-a*b if k else 1-b)*UM)
    for k in range(8):
        u,m=7-k,L[k];on,br,z=golpe(t,T(6,u),.38)
        if on and t<T(6,15)+.012*(7-u):
"""+s[j:]
t("    if T(6,10)<=t<T(6,15):return poe(F,q,UM,M)","    if T(6,10)<=t<T(6,15):return poe(F,q,UM,M,golpe(t,T(6,10),.3)[1])")
t("d*30,175)","d*30,175)")
t("mat(1.1-.07*sm(d/2.4),cy=LH/2+26)","mat(1.1-.07*sm(d/1.294),cy=LH/2+26)")
t("p=(t-T(8))/(4*U)","p=(t-T(8))/.42")
t("mat(1.09-.06*sm(d/2.3))","mat(1.09-.06*sm(d/1.277))")
t("u=(t-T(9))/U;F=fundo()","u=float(np.interp(t,list(EV[9].values()),list(EV[9])));F=fundo()")
t("e=(1-out((t-t0)/.2))*(1 if k%2 else -1)*220","e=(1-out((t-t0)/.13))*(1 if k%2 else -1)*220")
t("b=min(10,int(t/B)+1)","b=min(10,int(np.searchsorted(INI,t,'right')))")
t("k=(t-T(1,14))/.09","k=(t-T(1,14))/.07")
t("T(1,4),T(2)-.01,resto=-rs","T(1,5),T(2)-.01,resto=-rs")
t("t,T(2,1),T(2,15),ini=T(2))","t,T(2,4),T(2,15),ini=T(2))")
t("t,T(4,8),T(4,15.8))","t,T(4,8),T(4,15.6))")
t("t,T(5,6),T(5,15.8))","t,T(5,10),T(5,15.6))")
t("R=[(T(2)-.03,T(2)+.2),(T(4)-.01,T(4,3)),(T(6,4),T(6,8))]","R=[(T(2)-.03,T(2)+.2),(T(4)-.01,T(4)+.36),(T(6,3),T(6,10)+.02)]")
t("    r=np.random.RandomState(n);g=cv2","""    p=sum(f*np.exp(-(t-a)/.075) for a,f in PUL if 0<=t-a<.6)
    if p>.01:F=cv2.warpAffine(np.clip(F,0,255).astype('f4'),np.float32([[1+.016*p,0,-540*.016*p],[0,1+.016*p,-960*.016*p]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*(1+.10*p)
    r=np.random.RandomState(n);g=cv2""")
# correcoes do inspetor
t("(6,'meio-serra_frente',1.1),(10,'frente',1.7)):\n        on,br,z=golpe(t,T(2,u))","(6,'meio-serra_frente',1.1),(10,'frente',1.7)):\n        on,br,z=golpe(t,T(2,u),.5)")
t("golpe(t,T(5,10),.4)","golpe(t,T(5,10),.22)")
t("golpe(t,T(10),.62)","golpe(t,T(10),.5)")
t("((0,'xic'),(3,'prato'),(6,'pano-cafe_prato'),(8,'flor'))","((0,'xic'),(3,'prato'),(6,'flor'),(8,'pano-cafe_prato'))")
t("E1=[4,1,7,2,6,0,3,5]","E1=[6,0,2]")
t("8+E1.index(k)","8+E1.index(k) if k in E1 else 99")
t("sm((u-11)/4.6)","sm((t-13.5)/.28)")
t("(C1[k],T(9,b))","(C1.get(k),T(9,min(b,16)))")
t("q=C[c][y0:y1]\n","q=C[c][y0:y1]*br+(br-1)*26\n")
t("F[y0:y1]=q*br+(br-1)*26","F[y0:y1]=q")
open('filme2.py','w').write(s)
# guardanapo: fecha os furos da mascara (sombra e contorno das flores)
import cv2,numpy as np
m=cv2.imread('l/cafe_pano.png',0);k=m.shape[1]/400
for x0,y0,x1,y1 in((34,520,76,598),(326,452,400,626)):m[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]=255
b=cv2.morphologyEx(m[int(600*k):],cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(91,91)));m[int(600*k):]=b
cv2.imwrite('l/cafe_panoc.png',m)
s=open('filme2.py').read();assert s.count("'pano-cafe_prato'")==1;open('filme2.py','w').write(s.replace("'pano-cafe_prato'","'panoc-cafe_prato'"))
