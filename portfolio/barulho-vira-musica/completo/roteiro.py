# roteiro do filme: tempo, faixas da tela (qual ambiente aparece onde) e curvas. Usado pela cena e pela montagem
import math
L=lambda f,a,b:min(1,max(0,(f-a)/(b-a)));ease=lambda t:t*t*(3-2*t);eo=lambda t:1-(1-t)**3;ei=lambda t:t**3;mx=lambda a,b,k:a+(b-a)*k
def back(t,k=1.6):t-=1;return t*t*((k+1)*t+k)+1
FIM=676
# remix: em cada batida, a ordem dos ambientes e a largura de cada faixa (quem puxa a musica fica mais largo)
RX_=[('HRSE',(.27,.19,.275,.265)),('ERSH',(.42,.18,.20,.20)),('SHRE',(.18,.19,.44,.19)),('HESR',(.18,.20,.18,.44)),
('ESHR',(.44,.19,.18,.19)),('RHES',(.18,.18,.45,.19)),('ESRH',(.19,.44,.18,.19)),('RHSE',(.18,.18,.44,.20))]
def faixas(f,mi=.014):
    """faixas sem fiapos: o que for mais fino que 1,4% da tela some e o vizinho ocupa"""
    q=[x for x in _faixas(f) if x[1]-x[0]>mi];r=[]
    for i,(a,b,e) in enumerate(q):
        a=r[-1][1] if r else 0.;b=1. if i==len(q)-1 else (b+q[i+1][0])/2
        if r and r[-1][2]==e:r[-1]=(r[-1][0],b,e)
        else:r.append((a,b,e))
    return r
def _faixas(f):
    """[(x0,x1,ambiente)] de 0 a 1"""
    def varre(a,b,q,lado,ini=-5,fim=2):          # b cobre a, vindo de um lado, chegando na batida
        k=ease(L(f,q+ini,q+fim))
        if k<=0:return [(0,1,a)]
        if k>=1:return [(0,1,b)]
        return [(0,k,b),(k,1,a)] if lado<0 else [(0,1-k,a),(1-k,1,b)]
    if f<84:return [(0,1,'B')]
    if f<170:return [(0,1,'H')]
    if f<200:return varre('H','R',180,-1)
    if f<270:return varre('R','S',228,1)
    if f<324:                                     # conversa: a tela inclina para quem esta tocando
        if f<276-0:return [(0,1,'S')]
        al=[.80,.20,.80,.20];i=(f-276)//12;v0=al[i-1] if i else 0.;k=eo(L(f-276-12*i,-1,5));x=mx(v0,al[i],k)
        if f>=318:x=mx(x,.5,ease(L(f,318,322)))
        return [(0,x,'R'),(x,1,'S')]
    if f<420:
        k=eo(L(f,323,329))                         # a eletronica abre do meio
        if k<1:return [(0,.5-.5*k,'R'),(.5-.5*k,.5+.5*k,'E'),(.5+.5*k,1,'S')]
        return [(0,1,'E')]
    if f<468:
        o='EHRSE';i=(f-420)//12;k=eo(L(f-420-12*i,-1,5));a,b=o[i],o[i+1]
        return ([(0,1,b)] if k>=1 else [(0,k,b),(k,1,a)] if i%2==0 else [(0,1-k,a),(1-k,1,b)])
    if f<564:
        i=(f-468)//12;od,w1=RX_[i];w0=RX_[i-1][1] if i else (0,0,0,1);k=min(1.04,back(L(f-468-12*i,-1,6),1.1));w=[max(0,mx(p,q,k)) for p,q in zip(w0,w1)];s=sum(w);x=0;r=[]
        for e,z in zip(od,w):
            if z/s>1e-4:r.append((x,x+z/s,e));x+=z/s
        return r
    k=eo(L(f,563,571))                             # o final fecha as faixas no preto
    if k>=1:return [(0,1,'N')]
    od,w=RX_[7];x=0;r=[]
    for e,z in zip(od,w):r.append((x,x+z*k,'N'));r.append((x+z*k,x+z,e));x+=z
    return r
def janela(f,e):
    q=[(a,b) for a,b,x in faixas(f) if x==e and b-a>1e-4];return (min(a for a,_ in q),max(b for _,b in q)) if q else None
if __name__=='__main__':
    T={}
    for f in range(FIM):
        for e in 'BHRSEN':
            j=janela(f,e)
            if j:T.setdefault(e,[]).append((f,j[1]-j[0]))
    print({e:(len(v),round(sum(x for _,x in v),1),v[0][0],v[-1][0]) for e,v in T.items()},'total',round(sum(x for v in T.values() for _,x in v)))
