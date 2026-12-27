# tempo e fisica do teste (24 qps, 120 bpm = 12 quadros por batida). Tudo aqui: cena, letra e som leem daqui
import math
FPS=24;Q=48;L=60;FR=99;PA=108;TB=116;CO=132;FIM=216;R=.35;BD=46.   # queda, largada, freio, para, tomba, toca a agua, fim, raio, beirada
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def lp(f,a,b):return cl((f-a)/(b-a))
io=lambda t:t*t*(3-2*t);ou=lambda t:1-(1-t)**3;en=lambda t:t**3
def run():                                           # posicao y integrada: recua, dispara, freia cravado na beirada
    v={};y=0.;Y={}
    alvo=BD+.10
    vm=1.
    def vel(f):
        if f<Q+3:return 0
        if f<L-2:return -.085*math.sin(math.pi*(f-Q-3)/(L-2-Q-3))
        if f<FR:return vm*(1-math.exp(-(f-L+2)/4.2))
        if f<PA:return vm*(1-(f-FR)/(PA-FR))**1.5
        return 0
    s=sum(vel(f) for f in range(L-2,PA));r=sum(vel(f) for f in range(0,L-2));vm=(alvo-r)/s
    for f in range(-2,FIM+3):y+=vel(f);Y[f]=y
    return Y
Y=run()
def yb(f):
    i=math.floor(f);i=max(-2,min(FIM+1,i));return Y[i]+(Y[i+1]-Y[i])*(f-i)
def bola(f):                                         # -> (y,z,esticao ao longo do movimento, giro)
    y=yb(f);z=R;sq=1.
    if f<Q:                                              # flutua: sobe e desce devagar; cai nos ultimos 5 quadros
        z=1.55+.16*math.sin(f/24*2.1);
        if f>Q-6:z=max(R,z-(z-R)*((f-Q+6)/6)**2)
        sq=1+.05*math.sin(f/24*4.2+1) if f<Q-6 else 1.08
    elif f<Q+4:sq=1-.34*math.exp(-(f-Q)/2.2)*math.cos((f-Q)*.7)
    elif f<L-2:sq=1-.16*io(lp(f,Q+4,L-3))
    elif f<L+10:sq=1-.16*(1-lp(f,L-2,L))+.26*math.sin(math.pi*lp(f,L-1,L+10))
    elif FR<=f<PA+5:sq=1-.20*math.sin(math.pi*lp(f,FR,PA+5))
    if f>=PA:                                            # balanca na beirada e tomba
        a=.10*math.sin(math.pi*2*lp(f,PA,TB))*(1-lp(f,PA,TB)*.4);y+=a
    if f>=TB:
        t=(f-TB)/(CO-TB);y+=1.15*t**1.2;z=R-(9.35)*t**2.1
    return y,z,sq,-(y)/R if f>=Q else .25*math.sin(f/40)
def fundo(f):                                          # debaixo d'agua: (x,z,esticao)
    t=(f-CO)/24;z=2.75-2.75*(1-math.exp(-t*2.3))+.30*io(cl((t-1.3)/2.0))+.05*math.sin(t*1.9);return .10*math.sin(t*1.3),z,1-.22*math.exp(-t*7)*math.cos(t*22)+.018*math.sin(t*3)
if __name__=='__main__':
    for f in range(0,FIM,6):print(f,[round(q,2) for q in(bola(f) if f<CO else fundo(f))])
