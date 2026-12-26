# tempo do video inteiro (musica 3-sonho: abre em 6,0 s; o cartao entra em 12,0 s)
PT_FILME=np.array([(.75,.50,.15),(.25,.47,.15),(.02,.43,.26),(-.03,.40,.44),(-.03,.36,.62),(-.02,.20,.78),(-.01,0,.82),(0,-.25,.825),(.06,-.55,.84),(.12,-.90,.76),(.14,-1.22,.52),(.06,-1.52,.26),(-.08,-1.80,.20),(-.18,-2.00,.38),(-.18,-2.12,.70),(-.12,-2.42,.86),(.00,-2.92,.66),(.11,-3.50,.40),(.16,-4.3,.24),(.17,-5.2,.08)])
def PCH_FILME(P):
    # distancia medida no caminho ja suavizado, a partir do vidro
    arc=lambda p:(int(np.argmin(np.linalg.norm(CM-np.array(p),axis=1)))-I0)*DS
    a=[arc(p) for p in((.12,-.90,.76),(.06,-1.52,.26),(-.18,-2.00,.38),(-.18,-2.12,.70),(.00,-2.92,.66),(.11,-3.50,.40),(.16,-4.5,.21))]
    return P([-3,0,1.75,2.4,3.75,4.4,4.82,5.15,5.50,5.95,6.25,6.55,6.95,7.45,8.05,9.05,9.85,10.75,11.55,11.95,12.35,14],[-.41,-.395,-.375,-.335,-.315,-.268,-.250,-.185,-.128,-.082,.010,.125,.290,.445,a[0]*.80,a[1],a[2],a[3],a[4],a[5],a[6],a[6]+.6])
TAM=lambda t:1.15+.95*float(sm((t-7.1)/3.0))              # ela cresce fora do vidro
def mapa_filme(V):
    # o sino vai inteirico; o que vem atras segue o caminho
    E_=TAM(AGORA);z=V[:,2]*E_;z=np.where(z<0,V[:,2]*(1.15+.25*(E_-1.15))*(1-.36*float(sm((AGORA-8.4)/1.6))),z) if CURTO[0] else z;s0=anda(AGORA);zb=np.minimum(z,.02);i=np.clip(I0+(s0+zb)/DS,0,len(q)-1.001);k=i.astype(int);w=(i-k)[:,None];m=lambda A:A[k]*(1-w)+A[k+1]*w;return m(CM)+m(TG)*np.maximum(z-.02,0)[:,None]+E_*(V[:,:1]*m(EX)+V[:,1:2]*m(EY))
