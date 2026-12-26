# A travessia (3 s). Roda dentro do quarto.py. Ela nada por um caminho; tudo que vem atras passa pelo mesmo ponto do vidro.
import cv2
R=JS[0].R;EC=1.15;J0=JS[0];J0.f=.65;J0.eixo=lambda t:np.zeros(np.shape(t)+(3,));JO={o.name for o in(J0.sino,J0.gon,J0.tent,J0.bra)};some('vidro')
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def kf(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return u+(v-u)*float(sm((t-a)/(b-a)))
    return K[-1][1]
# ---------- caminho com comprimento medido e eixos sem torcao
PT=np.array([(.75,.50,.15),(.25,.47,.15),(.02,.43,.26),(-.03,.41,.50),(-.03,.33,.68),(-.02,.16,.80),(-.01,0,.82),(0,-.25,.825),(.03,-.55,.87),(.05,-.90,.98),(.05,-1.4,1.2)]);DS=.004
u=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]);q=np.arange(0,u[-1],DS);CM=np.stack([np.interp(q,u,PT[:,i]) for i in range(3)],-1);g=np.exp(-.5*(np.arange(-60,61)/19)**2);g/=g.sum();CM=np.stack([np.convolve(np.pad(CM[:,i],60,mode='reflect',reflect_type='odd'),g,'valid') for i in range(3)],-1)
TG=np.gradient(CM,axis=0);TG/=np.linalg.norm(TG,axis=1,keepdims=True);I0=int(np.argmin(np.abs(CM[:,1])));EX=np.zeros_like(CM);EX[I0]=(1,0,0)
for rr in(range(I0+1,len(q)),range(I0-1,-1,-1)):
    e=EX[I0].copy()
    for i in rr:e=e-TG[i]*(e@TG[i]);e/=np.linalg.norm(e);EX[i]=e
EY=np.cross(TG,EX);CX0,CZ0=CM[I0,0],CM[I0,2]
def anda(t):
    # respira, recua um tico, e o pulso empurra: sai rapido e desliza
    x=max(t-.62,0)/.54;return -.262+.028*t-.018*math.exp(-((t-.60)/.16)**2)+.90*(1-(1+x)*math.exp(-x))
AGORA=0.
def mapa(V):
    i=np.clip(I0+(anda(AGORA)+V[:,2]*EC)/DS,0,len(q)-1.001);k=i.astype(int);w=(i-k)[:,None];m=lambda A:A[k]*(1-w)+A[k+1]*w;return m(CM)+EC*(V[:,:1]*m(EX)+V[:,1:2]*m(EY))
# move passa a guardar a posicao seguinte, para o borrao de movimento
GUARDA=False;POS={}
def move(o,V):
    V=np.asarray(V,float).reshape(-1,3)
    if o.name in JO:V=mapa(V)
    if GUARDA:POS[o.name]=V;return
    o.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
    if o.name in POS and len(POS[o.name])==len(V):
        v=(POS[o.name]-V)/.01;v[np.linalg.norm(v,axis=1)>3]=0
        if 'velocity' not in o.data.attributes:o.data.attributes.new('velocity','FLOAT_VECTOR','POINT')
        o.data.attributes['velocity'].data.foreach_set('vector',v.astype(np.float32).ravel())
    o.data.update()
# ---------- pele de agua no lugar do vidro
n1,n2=330,440;GX,GZ=np.meshgrid(np.linspace(-LX,LX,n1),np.linspace(.03,AG+.035,n2),indexing='ij');AN=np.arctan2(GZ-CZ0,GX-CX0);RO=np.hypot(GX-CX0,GZ-CZ0);BD=np.clip((LX-np.abs(GX))/.05,0,1)*np.clip((AG+.035-GZ)/.06,0,1)*np.clip((GZ-.03)/.05,0,1);BD=BD*BD*(3-2*BD)
m,N,Lk,out=novo('pele');rf=N.new('ShaderNodeBsdfRefraction');rf.inputs['Roughness'].default_value=0;rf.inputs['IOR'].default_value=1.035;rf.inputs[0].default_value=(.90,.98,1,1);gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.05;fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.33;mx=N.new('ShaderNodeMixShader');Lk.new(conta(N,'MINIMUM',conta(N,'MULTIPLY',fr.outputs[0],.22),.10),mx.inputs[0]);Lk.new(rf.outputs[0],mx.inputs[1]);Lk.new(gl.outputs[0],mx.inputs[2]);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;at=N.new('ShaderNodeAttribute');at.attribute_name='cor';e=N.new('ShaderNodeEmission');Lk.new(at.outputs[0],e.inputs[0]);Lk.new(conta(N,'ADD',conta(N,'MULTIPLY',conta(N,'POWER',lw.outputs['Facing'],2.5),1.0),.10),e.inputs[1]);a=N.new('ShaderNodeAddShader');Lk.new(mx.outputs[0],a.inputs[0]);Lk.new(e.outputs[0],a.inputs[1])
fu=N.new('ShaderNodeAttribute');fu.attribute_name='furo';tr=N.new('ShaderNodeBsdfTransparent');mf_=N.new('ShaderNodeMixShader');Lk.new(conta(N,'LESS_THAN',fu.outputs['Fac'],0),mf_.inputs[0]);Lk.new(a.outputs[0],mf_.inputs[1]);Lk.new(tr.outputs[0],mf_.inputs[2]);Lk.new(mf_.outputs[0],out)
PV_=malha('pele',np.stack([GX,0*GX,GZ],-1),gf(n1,n2),m,np.zeros((n1*n2,3)));PV_.visible_shadow=False;PV_.data.attributes.new('furo','FLOAT','POINT')
HB,RM=.175,.160                                     # altura e raio do sino ja contraido
ponta=lambda t:anda(t)+.19
TT=np.arange(0,3,.005);PO_=np.array([ponta(t) for t in TT]);T0=TT[np.argmax(PO_>0)];TR=TT[np.argmax(PO_>.105)];TS=TT[np.argmax(PO_>.27)];print('toca',T0,'abre',TR,'sai',TS,flush=True)
def boca(t):
    p=ponta(t);q=np.clip(p/HB,0,1);Rc=RM*math.sqrt(max(1-(1-q)**2,0));Rc=Rc if t<TS else kf(t,[(TS,RM),(TS+.55,.092),(TS+1.3,.060)])
    return p,Rc,Rc*.97*float(sm((t-TR)/.26)),kf(t,[(0,0),(T0-.1,.002),(TR,.035),(TS,.130),(TS+.28,.225),(TS+.85,.060),(TS+1.2,.080),(TS+1.6,.045)])
def lobos(an,t):return 1+.17*np.sin(3*an+.6+.5*t)+.12*np.sin(7*an+2-.4*t)+.05*np.sin(12*an+.7*t)
def altura(d,r,an,t,Rc,M):
    lo=1+(lobos(an,t)-1)*float(sm((t-TR-.10)/.5))*sm((r/max(Rc,.02)-.35)/.65);f=.036+.020*float(sm((t-TS)/.4));return M*lo*np.exp(-np.clip(d,0,1)/f)
def pele(t):
    p,Rc,rh,M=boca(t);an=AN;ond=.016*np.sin(3*an+1+t)+.010*np.sin(7*an-t);rc=Rc*(1+ond*3);d=RO-rc;h=altura(d,RO,an,t,Rc,M)
    if p>0:p_=min(p,.118);fi=np.maximum(p_-HB*(1-np.sqrt(np.clip(1-(RO/RM)**2,0,1))),0);r_=RM*math.sqrt(1-(1-p_/HB)**2);h=h+fi*(RO<r_)*(1-float(sm((t-TR)/.24)))
    tq=max(t-T0,0);fre=float(sm(tq/.3));env=np.exp(-np.clip(d,0,1)/.24)*sm((tq*.80-d)/.10)*np.clip(d/.045,0,1)*fre*(.35+.65*math.exp(-max(t-TS-.5,0)/.9));on=np.cos(d*58-tq*13);h=h+.0105*env*on+.0016*np.sin(GX*23+GZ*17-3*t)+.0010*np.sin(GZ*41-GX*13+4*t);h=cv2.GaussianBlur((h*BD).astype(np.float32),(0,0),1.3)
    move(PV_,np.stack([GX,-.002-h,GZ],-1))
    if GUARDA:return
    act=float(sm((t-T0+.25)/.5));g1=np.exp(-np.clip(d,0,1)/.045);c=(g1*(.25+.75*np.clip(M/.1,0,1)))[...,None]*np.array([.03,.50,.85])*.62+np.exp(-np.clip(d,0,1)/.22)[...,None]*np.array([.02,.13,.26])+(np.clip(on,0,1)**5*env*BD)[...,None]*np.array([.10,.62,.85])*1.5
    bo=np.exp(-((RO-rh)/.006)**2)*(rh>.004)*(t<TS+.2);c=c*act+bo[...,None]*np.array([.12,.75,1.])*.9;pinta(PV_.data,c.reshape(-1,3));PV_.data.attributes['furo'].data.foreach_set('value',(RO-rh*(1+ond*3)).astype(np.float32).ravel())
# ---------- agua que sai junto: gotas que nascem na borda, esticam e se soltam
mg=D.materials.new('gota');mg.use_nodes=True;N=mg.node_tree.nodes;Lk=mg.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(.80,.96,1,1);b.inputs['Roughness'].default_value=.02;b.inputs['Transmission Weight'].default_value=1;b.inputs['IOR'].default_value=1.33;b.inputs['Specular IOR Level'].default_value=.9
mb=D.metaballs.new('agua');mb.resolution=mb.render_resolution=.0050;mb.threshold=.35;OA=D.objects.new('agua',mb);C.objects.link(OA);mb.materials.append(mg);OA.visible_shadow=False
# brilho pontual so nas gotas
LG=D.collections.new('so_gotas');LG.objects.link(OA)
for p,en,ta in(((-1.3,-1.0,1.75),55,.16),((.9,-1.5,1.6),36,.12)):ar(p,(0,-.3,.8),ta,en,(.80,.95,1));o=C.objects[-1];o.visible_glossy=True;o.light_linking.receiver_collection=LG
rg=np.random.default_rng(11);NG=70;GT=TR-.04+1.05*rg.random(NG)**1.5;GA=rg.uniform(0,TAU,NG);GV=np.stack([rg.uniform(.02,.26,NG),rg.uniform(.22,.78,NG)],1);GR=.0028+.0092*rg.random(NG)**2.6;GF=rg.uniform(0,TAU,(NG,3))
def agua(t):
    mb.elements.clear();_,Rc,rh,M=boca(t);k=0
    def bola(p,r):
        e=mb.elements.new();e.co=p;e.radius=r*1.75
    for i in range(NG):
        ag=t-GT[i]
        if ag<=0:continue
        _,rc,_,m0=boca(GT[i]);a=GA[i];ex=.55*(1-math.exp(-ag/.55));dr=np.array([math.cos(a),0,math.sin(a)]);p0=np.array([CX0,0,CZ0])+dr*rc+np.array([0,-m0*.8,0]);p=p0+dr*GV[i,0]*ex+np.array([0,-GV[i,1]*ex,.10*ag-.55*ag*ag]);r=GR[i]*float(sm(ag/.12));ve=math.exp(-ag/.55);v=dr*GV[i,0]*ve-np.array([0,GV[i,1]*ve,0])+np.array([0,0,.10-1.1*ag]);vm=float(np.linalg.norm(v));v/=vm+1e-6;es=1.0+1.9*min(vm,1)
        for w in(-1,-.75,-.5,-.25,0,.2):bola(p+v*r*es*w,r*(1-.62*abs(w)))   # pingo: cabeca cheia, cauda fina
        if ag<.42 and GR[i]>.0045:       # fio de agua ainda preso na borda
            l=1-ag/.42;ba=np.array([CX0,0,CZ0])+dr*Rc+np.array([0,-M*.9,0])
            for w in np.linspace(.08,.92,11):bola(ba*(1-w)+p*w,r*(.42+.45*l)*(.75+.5*abs(w-.5)))
    if not len(mb.elements):bola((0,.9,-3),.01)
# poeira de luz no rastro dela
NR=150;RR=rg.random((NR,5));RA=malha('rastro',np.zeros((NR*len(PV),3)),(PF[None]+np.arange(NR)[:,None,None]*len(PV)).reshape(-1,3),mp_);RA.visible_shadow=RA.visible_diffuse=False
def rastro(t):
    s0=RR[:,0]*.62;q=np.array([anda(t)-.02-s for s in s0]);viva=sm(q/.08)*sm((t-T0)/.3);k=np.clip(I0+s0/DS,0,len(CM)-1).astype(int);a=RR[:,1]*TAU+t*.6;ra=(.04+.13*RR[:,2])*(1+.5*np.clip(q,0,1));c=CM[k]+(EX[k]*np.cos(a)[:,None]+EY[k]*np.sin(a)[:,None])*ra[:,None]+np.array([0,0,.02])*t;move(RA,(PV[None]*((.0008+.0022*RR[:,3]**3)*viva)[:,None,None]+c[:,None]).reshape(-1,3))
def tudo(t):
    global AGORA
    AGORA=t
    for j in JS:j.poe(t)
    K1.poe(t);K2.poe(t);PL.poe(t);superficie(t);solta(t);balanca(t);pele(t);rastro(t)
EN=[l for l in D.objects if l.type=='LIGHT' and l.data.type=='AREA'];
def quadro(t):
    global GUARDA
    GUARDA=True;POS.clear();tudo(t+.01);GUARDA=False;tudo(t);agua(t)
    c=np.array(mapa(np.array([[0,0,.03]]))[0]);J0.luz.location=c;J0.luz.data.energy*=kf(t,[(0,1.5),(.8,1.5),(1.7,34),(3,62)])
    o=TAU*t/T;SPZ[0].inputs[0].default_value=.075*math.cos(o*2);SPZ[1].inputs[0].default_value=.075*math.sin(o*2)
    w=float(sm((t+.15)/3.4));w=w*w*(3-2*w)*.5+w*.5;L=lambda a,b:Vector(a).lerp(Vector(b),w);cam.location=L((-1.16,-1.52,.84),(-1.46,-2.02,.90));al=L((-.03,-.08,.70),(-.04,-.56,.80));cam.rotation_euler=(al-cam.location).to_track_quat('-Z','Y').to_euler();cd.dof.focus_distance=(Vector(c)-cam.location).length
