from scipy.ndimage import gaussian_filter1d as gf1
# A travessia (4 s). Roda dentro do quarto.py. Ela nada por um caminho; tudo que vem atras passa pelo mesmo ponto do vidro.
import cv2
R=JS[0].R;EC=1.15;J0=JS[0];J0.f=.13 if FILME else .23;J0.eixo=lambda t:np.zeros(np.shape(t)+(3,));JO={o.name for o in(J0.sino,J0.gon,J0.tent,J0.bra)};some('vidro')
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def kf(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return u+(v-u)*float(sm((t-a)/(b-a)))
    return K[-1][1]
# ---------- caminho com comprimento medido e eixos sem torcao
if FILME:exec(compile(open(AQ+'/roteiro.py').read(),'roteiro','exec'))
PT=PT_FILME if FILME else np.array([(.75,.50,.15),(.25,.47,.15),(.02,.43,.26),(-.03,.41,.50),(-.03,.33,.68),(-.02,.16,.80),(-.01,0,.82),(0,-.25,.825),(.03,-.55,.87),(.05,-.90,.98),(.05,-1.4,1.2)]);DS=.004
u=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]);q=np.arange(0,u[-1],DS);CM=np.stack([np.interp(q,u,PT[:,i]) for i in range(3)],-1);g=np.exp(-.5*(np.arange(-60,61)/19)**2);g/=g.sum();CM=np.stack([np.convolve(np.pad(CM[:,i],60,mode='reflect',reflect_type='odd'),g,'valid') for i in range(3)],-1)
TG=np.gradient(CM,axis=0);TG/=np.linalg.norm(TG,axis=1,keepdims=True);I0=int(np.argmin(np.abs(CM[:,1])));EX=np.zeros_like(CM);EX[I0]=(1,0,0)
for rr in(range(I0+1,len(q)),range(I0-1,-1,-1)):
    e=EX[I0].copy()
    for i in rr:e=e-TG[i]*(e@TG[i]);e/=np.linalg.norm(e);EX[i]=e
EY=np.cross(TG,EX);CX0,CZ0=CM[I0,0],CM[I0,2]
# posicao no tempo: chega, encosta, o vidro resiste e estica, rompe e ela desliza
from scipy.interpolate import PchipInterpolator as Pch
_A=PCH_FILME(Pch) if FILME else Pch([-1,0,.45,.62,.95,1.30,1.75,2.05,2.35,2.75,3.25,4.2,6],[-.290,-.262,-.246,-.250,-.185,-.128,-.082,.010,.125,.290,.445,.610,.70])
anda=lambda t:float(sum(_A(t+k*.03)*w for k,w in((-2,.1),(-1,.2),(0,.4),(1,.2),(2,.1))))
AGORA=0.;CURTO=[False];CEN_=[None]
def mapa(V):
    if FILME:return mapa_filme(V)
    i=np.clip(I0+(anda(AGORA)+V[:,2]*EC)/DS,0,len(q)-1.001);k=i.astype(int);w=(i-k)[:,None];m=lambda A:A[k]*(1-w)+A[k+1]*w;return m(CM)+EC*(V[:,:1]*m(EX)+V[:,1:2]*m(EY))
# move passa a guardar a posicao seguinte, para o borrao de movimento
GUARDA=False;POS={}
def move(o,V):
    V=np.asarray(V,float).reshape(-1,3)
    if o.name in JO:
        if o.name.split('.')[0]=='braco' and FILME:                    # bracos macios: tira as pontas de papel dobrado
            W=V.reshape(-1,220,15,3);k=float(sm((AGORA-8.5)/1.3));W=gf1(gf1(W,2.6+9.4*k,axis=1,mode='nearest'),1.5+1.2*k,axis=2,mode='nearest');me_=W.mean(2,keepdims=True);CEN_[0]=(me_+(W-me_)*(1+.35*k))[:,::2].copy();V=(me_+(W-me_)*(1-k)).reshape(-1,3)      # a fita se desfia: de frente nao parece papel
        if o.name.split('.')[0]=='gon' and FILME:W=V.reshape(4,40,8,3);me_=W.mean(2,keepdims=True);V=(me_+(W-me_)*(1-float(sm((AGORA-8.4)/1.2)))).reshape(-1,3)      # os arcos afinam ate sumir: nao parecem letras
        CURTO[0]=o.name.split('.')[0] in('braco','tent','fios');V=mapa(V);CURTO[0]=False
    elif FILME and o.name.startswith('planta'):V=V.copy();V[:,0]=np.where(np.abs(V[:,0])>LX-.05,np.sign(V[:,0])*(LX-.05+.035*np.tanh((np.abs(V[:,0])-LX+.05)/.035)),V[:,0])      # alga nao sai do vidro
    if GUARDA:POS[o.name]=V;return
    o.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
    if o.name in POS and len(POS[o.name])==len(V):
        v=(POS[o.name]-V)/.01;v[np.linalg.norm(v,axis=1)>3]=0
        if 'velocity' not in o.data.attributes:o.data.attributes.new('velocity','FLOAT_VECTOR','POINT')
        o.data.attributes['velocity'].data.foreach_set('vector',v.astype(np.float32).ravel())
    o.data.update()
# ---------- pele de agua no lugar do vidro
n1,n2=330,440;GX,GZ=np.meshgrid(np.linspace(-LX,LX,n1),np.linspace(.03,AG+.035,n2),indexing='ij');AN=np.arctan2(GZ-CZ0,GX-CX0);RO=np.hypot(GX-CX0,GZ-CZ0);BD=np.clip((LX-np.abs(GX))/.05,0,1)*np.clip((AG+.035-GZ)/.06,0,1)*np.clip((GZ-.03)/.05,0,1);BD=BD*BD*(3-2*BD)
m,N,Lk,out=novo('pele');rf=N.new('ShaderNodeBsdfRefraction');rf.inputs['Roughness'].default_value=0;rf.inputs['IOR'].default_value=1.035;rf.inputs[0].default_value=(.90,.98,1,1);gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.05;fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;mx=N.new('ShaderNodeMixShader');Lk.new(conta(N,'MINIMUM',conta(N,'MULTIPLY',fr.outputs[0],0),0),mx.inputs[0]);Lk.new(rf.outputs[0],mx.inputs[1]);Lk.new(gl.outputs[0],mx.inputs[2]);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;at=N.new('ShaderNodeAttribute');at.attribute_name='cor';e=N.new('ShaderNodeEmission');Lk.new(at.outputs[0],e.inputs[0]);Lk.new(conta(N,'ADD',conta(N,'MULTIPLY',conta(N,'POWER',lw.outputs['Facing'],2.5),1.0),.10),e.inputs[1]);a=N.new('ShaderNodeAddShader');Lk.new(mx.outputs[0],a.inputs[0]);Lk.new(e.outputs[0],a.inputs[1])
fu=N.new('ShaderNodeAttribute');fu.attribute_name='furo';tr=N.new('ShaderNodeBsdfTransparent');mf_=N.new('ShaderNodeMixShader');Lk.new(conta(N,'LESS_THAN',fu.outputs['Fac'],0),mf_.inputs[0]);Lk.new(a.outputs[0],mf_.inputs[1]);Lk.new(tr.outputs[0],mf_.inputs[2]);Lk.new(mf_.outputs[0],out)
PV_=malha('pele',np.stack([GX,0*GX,GZ],-1),gf(n1,n2),m,np.zeros((n1*n2,3)));PV_.visible_shadow=False;PV_.data.attributes.new('furo','FLOAT','POINT')
HB,RM=.175,.160                                     # altura e raio do sino ja contraido
raio=lambda t:kf(t-AT,[(1.5,.182),(2.15,RM)])
ponta=lambda t:anda(t)+.19
TT=np.arange(AT,4+AT,.005);PO_=np.array([ponta(t) for t in TT]);T0=TT[np.argmax(PO_>0)];TR=TT[np.argmax(PO_>.105)];TS=TT[np.argmax(PO_>.27)];print('toca',T0,'abre',TR,'sai',TS,flush=True)
def boca(t):
    p=ponta(t);q=np.clip(p/HB,0,1);Rc=raio(t)*math.sqrt(max(1-(1-q)**2,0));Rc=Rc if t<TS else kf(t,[(TS,RM),(TS+.55,.092),(TS+1.3,.060)])
    return p,Rc,Rc*.97*float(sm((t-TR)/.50)),kf(t,[(0,0),(T0-.1,.002),(TR,.045),(TS,.140),(TS+.34,.240),(TS+1.0,.070),(TS+1.35,.090),(TS+1.8,.050),(TS+3.4,.006)])
def lobos(an,t):return 1+.17*np.sin(3*an+.6+.5*t)+.12*np.sin(7*an+2-.4*t)+.05*np.sin(12*an+.7*t)
def altura(d,r,an,t,Rc,M):
    lo=1+(lobos(an,t)-1)*float(sm((t-TR-.10)/.5))*sm((r/max(Rc,.02)-.35)/.65);f=.036+.020*float(sm((t-TS)/.4));return M*lo*np.exp(-np.clip(d,0,1)/f)
def pele(t):
    p,Rc,rh,M=boca(t);an=AN;ond=.016*np.sin(3*an+1+t)+.010*np.sin(7*an-t);rc=Rc*(1+ond*3);d=RO-rc;h=altura(d,RO,an,t,Rc,M)
    if p>0:p_=min(p,.118);fi=np.maximum(p_-HB*(1-np.sqrt(np.clip(1-(RO/raio(t))**2,0,1))),0);r_=raio(t)*math.sqrt(1-(1-p_/HB)**2);h=h+fi*(RO<r_)*(1-float(sm((t-TR)/.46)))
    tq=max(t-T0,0);fre=float(sm(tq/.3));env=np.exp(-np.clip(d,0,1)/.24)*sm((tq*.80-d)/.10)*np.clip(d/.045,0,1)*fre*(.35+.65*math.exp(-max(t-TS-.5,0)/.9));on=np.cos(d*58-tq*13);h=h+.0105*env*on+.0016*np.sin(GX*23+GZ*17-3*t)+.0010*np.sin(GZ*41-GX*13+4*t);h=cv2.GaussianBlur((h*BD).astype(np.float32),(0,0),1.3)
    move(PV_,np.stack([GX,-.002-h,GZ],-1))
    if GUARDA:return
    act=float(sm((t-T0+.25)/.5));g1=np.exp(-np.clip(d,0,1)/.045);c=(g1*(.25+.75*np.clip(M/.1,0,1)))[...,None]*np.array([.03,.50,.85])*.62+np.exp(-np.clip(d,0,1)/.22)[...,None]*np.array([.02,.13,.26])+(np.clip(on,0,1)**5*env*BD)[...,None]*np.array([.10,.62,.85])*1.5
    bo=np.exp(-((RO-rh)/.006)**2)*(rh>.004)*(t<TS+.2);c=c*act+bo[...,None]*np.array([.12,.75,1.])*.9;pinta(PV_.data,c.reshape(-1,3));PV_.data.attributes['furo'].data.foreach_set('value',(RO-rh*(1+ond*3)).astype(np.float32).ravel())
# ---------- agua que sai junto: gotas que nascem na borda, esticam e se soltam
mg=D.materials.new('gota');mg.use_nodes=True;N=mg.node_tree.nodes;Lk=mg.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(.80,.96,1,1);b.inputs['Roughness'].default_value=.02;b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.33;b.inputs['Specular IOR Level'].default_value=.9;b.inputs['Emission Color'].default_value=(.10,.55,.90,1);b.inputs['Emission Strength'].default_value=.012
mb=D.metaballs.new('agua');mb.resolution=mb.render_resolution=.0050;mb.threshold=.35;OA=D.objects.new('agua',mb);C.objects.link(OA);mb.materials.append(mg);OA.visible_shadow=False
# brilho pontual so nas gotas
LG=D.collections.new('so_gotas');LG.objects.link(OA)
for p,en,ta in(((-1.3,-1.0,1.75),55,.16),((.9,-1.5,1.6),36,.12)):ar(p,(0,-.3,.8),ta,en,(.80,.95,1));o=C.objects[-1];o.visible_glossy=True;o.light_linking.receiver_collection=LG
rg=np.random.default_rng(11);U=rg.uniform
class Gota:
    # nasce na borda da boca; cada uma tem forca, peso, desvio e hora proprios
    def __init__(s,t0,a,fr,ra,la,su,r,pe,fio=False):s.t0,s.a,s.fr,s.ra,s.la,s.su,s.r,s.pe,s.fio=t0,a,fr,ra,la,su,r,pe,fio;s.d=np.array([math.cos(a),0,math.sin(a)]);s.l=np.array([-math.sin(a),0,math.cos(a)]);_,rc,_,m=boca(t0);s.p0=np.array([CX0,0,CZ0])+s.d*rc*.97+np.array([0,-m*.8,0]);s.tau=.40+16*r*(1 if fio else 1.3);s.f=U(0,TAU)
    def pos(s,ag):e=s.tau*(1-math.exp(-ag/s.tau));return s.p0+(s.d*s.ra+s.l*s.la+np.array([0,-s.fr,s.su]))*e+np.array([0,0,-.5*s.pe*ag*ag])+s.l*.012*math.sin(5*ag+s.f)*min(ag*2,1)
GO=[];NIVEL=-.9
for a in np.arange(9)*TAU/9+U(-.25,.25,9):              # jatos: linguas de agua que afinam e se partem
    fr,ra,la,su,pe,t0,g=U(.55,1.15),U(.06,.34),U(-.22,.22),U(-.02,.34),U(.55,.95),TR+U(.02,.22),U(.0062,.0100)
    for k in range(0 if FILME else 74):x=k/73;GO.append(Gota(t0+.15*x,a+.16*math.sin(3*x+a),fr*(1-.50*x),ra,la+.10*math.sin(6*x+a),su,g*(1-.55*x),pe,True));GO[-1].on=math.sin(k*.62+a*3)+.6*math.sin(k*.37+a*5)
for _ in range(190 if FILME else 120):GO.append(Gota(TR+.05+1.15*rg.random()**1.7,U(0,TAU),U(.20,1.25),U(.0,.55),U(-.38,.38),U(-.08,.62),.0026+.0085*rg.random()**2.8,U(.40,1.15)))
def agua(t):
    mb.elements.clear()
    def bola(p,r):e=mb.elements.new();e.co=p;e.radius=r*1.75
    for g in GO:
        ag=t-g.t0
        if ag<=0:continue
        p=g.pos(ag);r=g.r*float(sm(ag/.10))
        if p[2]<NIVEL:continue
        v=p-g.pos(max(ag-.02,0));vm=float(np.linalg.norm(v))/.02;v/=vm*.02+1e-6
        if g.fio:
            bola(p,r*(1+.22*g.on*float(sm((ag-.12)/.75))))      # fio liso que so depois engrossa aqui, afina ali e parte
            continue
        es=.7+1.3*min(vm,1.1)
        for w in(-1,-.6,-.25,.1):bola(p+v*r*es*w,r*(1-.55*abs(w)))
    if FILME:cortina(t,bola)
    if not len(mb.elements):bola((0,.9,-3),.01)
# poeira de luz no rastro dela
NR=150;RR=rg.random((NR,5));RA=malha('rastro',np.zeros((NR*len(PV),3)),(PF[None]+np.arange(NR)[:,None,None]*len(PV)).reshape(-1,3),mp_);RA.visible_shadow=RA.visible_diffuse=False
def rastro(t):
    s0=RR[:,0]*.62;q=np.array([anda(t)-.02-s for s in s0]);viva=sm(q/.08)*sm((t-T0)/.3);k=np.clip(I0+s0/DS,0,len(CM)-1).astype(int);a=RR[:,1]*TAU+t*.6;ra=(.04+.13*RR[:,2])*(1+.5*np.clip(q,0,1));c=CM[k]+(EX[k]*np.cos(a)[:,None]+EY[k]*np.sin(a)[:,None])*ra[:,None]+np.array([0,0,.02])*(t-AT);move(RA,(PV[None]*((.0008+.0022*RR[:,3]**3)*viva)[:,None,None]+c[:,None]).reshape(-1,3))
# braco desfiado: 8 fios macios por fita, nascem enquanto ela some
NF=8;fi_w=np.linspace(0,1,110);fi_A,fi_B,fi_E=[np.array(k) for k in (CI,VI,RS)];fi_c=(fi_B*.62+fi_E*.22+fi_A*.30)[None]*(1-.55*fi_w)[:,None]+fi_A[None]*(.30*fi_w)[:,None]
FIOS=malha('fios',np.zeros((6*NF*110*5,3)),np.concatenate([gf(110,5,True)+i*550 for i in range(6*NF)]),D.materials['tent'],np.tile(np.repeat(fi_c,5,0),(6*NF,1)));FIOS.visible_shadow=FIOS.visible_diffuse=False;JO.add('fios');fi_f=np.random.default_rng(8).uniform(0,TAU,(6*NF,3))
def fios(t):
    k=float(sm((t-8.5)/1.0));FIOS.hide_render=bool(k<=0);W=CEN_[0];P=np.concatenate([W[:,:,round(c)] for c in np.linspace(0,14,NF)],0);w=fi_w[None]
    P=gf1(P,17,axis=1,mode='nearest');am=J0.R*.26*w;P=P+np.stack([am*np.sin(2.6*w+fi_f[:,:1]-1.4*t),am*np.sin(2.2*w+fi_f[:,1:2]-1.1*t),0*w*fi_f[:,:1]],-1);P[...,2]=P[0:1,:1,2]+(P[...,2]-P[0:1,:1,2])*(.55+.45*np.sin(fi_f[:,2:])**2)
    r=J0.R*(.0105*(1-w)**.7+.003)*k;move(FIOS,tubo(P,np.broadcast_to(r,(6*NF,110)),5).reshape(-1,3))
def tudo(t):
    global AGORA
    AGORA=t
    for j in JS:j.poe(t)
    if FILME:fios(t)
    K1.poe(t);K2.poe(t);PL.poe(t);superficie(t);solta(t);balanca(t);pele(t);rastro(t)
EN=[l for l in D.objects if l.type=='LIGHT' and l.data.type=='AREA'];
def quadro(t):
    global GUARDA
    GUARDA=True;POS.clear();tudo(t+.01);GUARDA=False;tudo(t);agua(t)
    c=np.array(mapa(np.array([[0,0,.03]]))[0]);J0.luz.location=c;J0.luz.data.energy*=kf(t,[(0,1.5),(1.55,1.5),(2.5,34),(4,62)])
    o=TAU*t/T;SPZ[0].inputs[0].default_value=.075*math.cos(o*2);SPZ[1].inputs[0].default_value=.075*math.sin(o*2)
    w=float(sm((t+.15)/4.5));w=w*w*(3-2*w)*.5+w*.5;L=lambda a,b:Vector(a).lerp(Vector(b),w);cam.location=L((-1.16,-1.52,.84),(-1.46,-2.02,.90));al=L((-.03,-.08,.70),(-.04,-.56,.80));cam.rotation_euler=(al-cam.location).to_track_quat('-Z','Y').to_euler();cd.dof.focus_distance=(Vector(c)-cam.location).length
