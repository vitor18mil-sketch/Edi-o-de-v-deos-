# tempo.py: tudo o que se mexe, em funcao de t (s). Usado pelo render e pela montagem (neve, letra, som)
import math,numpy as np
FPS=30;DUR=22.0;NF=660;T0=11.471          # T0: ponto da musica que vira o zero
D=[5.380,7.485,9.590,11.695,13.800,15.905,18.010,20.116]   # graves
S=[.10,2.205,4.313,6.418,8.525,10.63,12.735,14.84,16.945,19.05]  # caixas
def cl(x,a=0.,b=1.):return max(a,min(b,x))
def ss(x):x=cl(x);return x*x*x*(x*(6*x-15)+10)
def eo(x,p=3):return 1-(1-cl(x))**p
def ei(x,p=3):return cl(x)**p
def eio(x):x=cl(x);return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def rp(t,a,b):return cl((t-a)/(b-a))
def mola(x,w=9.,d=5.):return 0. if x<0 else math.exp(-d*x)*math.sin(w*x)
def pchip(X,Y):
    X=np.array(X,float);Y=np.array(Y,float);h=np.diff(X);dl=np.diff(Y)/h;m=np.zeros(len(X))
    for i in range(1,len(X)-1):
        if dl[i-1]*dl[i]>0:w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/dl[i-1]+w2/dl[i])
    def f(t):
        t=cl(t,X[0],X[-1]);i=min(int(np.searchsorted(X,t,'right'))-1,len(h)-1);u=(t-X[i])/h[i];return float((1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*h[i]*m[i+1])
    return f
# camera: t, volta(graus), distancia, altura, altura do alvo, lente
K=np.array([
(0.00,-19,8.7, .60,1.98,46),(2.205,-8,9.1, .90,2.02,46),(3.10,-3,8.5,1.0,1.93,46),(4.20,4,5.7,1.08,1.40,46),(5.30,8,5.0,1.10,1.32,46),
(5.62,16,7.9, .95,1.60,44),(7.00,88,7.3,1.15,1.55,44),(7.485,104,6.3,1.35,1.52,46),(8.55,122,8.0,2.05,2.12,46),(9.38,130,7.7,2.15,2.08,46),
(9.98,146,4.0,2.75,2.02,46),(11.25,157,3.8,2.55,1.98,46),(11.70,166,7.6,1.35,1.70,44),(12.40,181,9.8,1.25,1.50,44),(12.85,187,9.3,1.15,1.44,44),(13.36,194,8.6,.95,1.46,44),
(13.80,206,7.5, .42,1.46,42),(14.70,232,9.2,1.95,1.86,42),(15.70,262,6.6,3.35,1.80,44),(16.40,280,5.2,3.45,2.12,44),(17.20,308,5.6,2.70,2.00,44),
(18.01,340,7.6, .95,1.70,46),(19.00,354,8.6, .76,1.96,46),(22.0,360,8.2, .70,1.93,46)])
_c=[pchip(K[:,0],K[:,i]) for i in range(1,6)]
IMP=[(D[0],.085),(D[1],.020),(D[3],.030),(D[4],.075),(D[5],.022),(D[6],.018),(S[1],.008),(S[2],.022)]
def tremor(t,k):
    r=0
    for a,f in IMP:
        x=t-a
        if x>=0:r+=f*math.exp(-6.5*x)*math.sin(x*(47+k*9)+k*1.7+a)
    return r
def camera(t):
    az,di,z,tz,le=[f(t) for f in _c];a=math.radians(az)+tremor(t,0)*.10;p=np.array([di*math.sin(a),-di*math.cos(a),z+tremor(t,1)*.5]);al=np.array([tremor(t,2)*.35,0,tz+tremor(t,3)*.5])
    if 9.4<t<11.75:k=ss(rp(t,9.45,9.95))*(1-ss(rp(t,11.25,11.68)));r=math.radians(az);al=al+k*np.array([math.cos(r)*.26,math.sin(r)*.26,0])   # olha para o vao
    return p,al,le,az
# garrafa: altura do centro, inclinacao, volta propria
CZ=1.34
_of=pchip([0,2.2,4.3,5.3,7.0,9.4,11.7,13.8,15.9,17.2,18.5,22],[-10,-5,2,3,-4,0,0,-8,-22,-16,-3,3])
def garrafa(t):
    az=_c[0](t);h=CZ;tilt=0.;yaw=az+_of(t)
    if t>=D[0]:yaw+=360*eo((t-D[0])/2.0,4)-360
    if t>=D[0] and t<9.:pass
    h+=.24*eio(rp(t,6.55,7.40))
    if t>=D[3]:
        h+=.60*eo(rp(t,D[3],12.55),3);x=rp(t,D[3]+.02,12.62);tilt=180*(1-(1-x)**3.2)+(9*mola(t-12.62,13,5) if t>12.62 else 0)
        sac=t-S[6]
        if sac>0:h-=.10*mola(sac,30,7)
        q=rp(t,13.22,D[4]);tilt+=180*ei(q,1.7);h=h*(1-ei(q,2.2))+CZ*ei(q,2.2)
        if t>=D[4]:
            x=t-D[4];h=CZ+(.10*math.sin(math.pi*x/.26) if x<.26 else .022*math.sin(math.pi*(x-.26)/.15) if x<.41 else 0);tilt=360+3.2*math.exp(-6*x)*math.sin(21*x)*(x<.9)
            yaw+=0
    return h,tilt,yaw
def portas(t):
    if t<7.18 or t>D[3]:return 0.
    a=.9*ss(rp(t,7.18,7.40));a+=30*eo(rp(t,D[1]-.05,D[1]+.40),3)+34*eio(rp(t,D[1]+.25,S[4]+.10))
    a-=26*ss(rp(t,9.45,9.95));a*=1-ei(rp(t,11.28,D[3]),2.4);return max(a,0)
def tampa(t):   # sobe, gira, lado
    if t<15.42:return 0.,0.,0.,0.
    v=ss(rp(t,15.42,D[5]));z=.09*v;g=-300*v;x=t-D[5]
    if x>0:
        vol=ei(rp(t,17.35,D[6]),1.0);e=eo(rp(t,D[5],16.75),3);z+=1.25*e+.10*math.sin((t-D[5])*1.7)*e;g-=140*e
        lat=.95*eio(rp(t,D[5]+.10,16.9));f=1-eio(rp(t,17.20,17.80));lat*=f
        q=ei(rp(t,17.45,D[6]),2.);z=z*(1-q);g=g*(1-q);inc=24*e*f;return z,g,lat,inc
    return z,g,0.,0.
def frente(t):   # ate que linha esta acesa (0..1.05); uma por toque do chimbal
    if t<S[1]:return -.2
    k=(t-S[1])/.2636;i=int(k);u=eo((k-i)/.55);return -.04+min(i+u,8.6)*.135
def forca(t):
    f=1.
    for a in D[:8]:
        if t>=a:f+=.9*math.exp(-4.5*(t-a))
    for a in S[1:]:
        if t>=a:f+=.35*math.exp(-6*(t-a))
    if t>=D[0]:f+=1.6*math.exp(-3*(t-D[0]))
    return f
def pulso(t):return sum(.55*math.exp(-((t-a)/.16)**2) for a in(.62,1.12,1.68))   # brasa fraca debaixo do gelo, antes de acender
def tempest(t):   # 1 = nevasca, 0 = neve calma
    return 1-.80*ss(rp(t,D[0],7.2))
def termometro(t):return -4-34*eio(rp(t,.25,2.1))
